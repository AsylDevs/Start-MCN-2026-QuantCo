#!/usr/bin/env python3
"""Claim to Fame pipeline: fetch key -> decrypt -> LLM estimates t -> submit a and b.

Usage (env: TEAM_API_KEY, OPENAI_KEY):
  .venv/bin/python c2f.py run                # daemon: handles every game as it starts
  .venv/bin/python c2f.py game 0             # one game now (0 = test game, stores nothing)
  .venv/bin/python c2f.py game 5 --dry       # compute, print, don't submit
  .venv/bin/python c2f.py local DIR          # analyse an already-extracted case dir (no API)

Strategy (see README section "Strategy"): the LLM gives a belief over the fair
value t per line (p10 / median / p90 of a lognormal, plus P(covered&related)).
  b = 1/3-quantile of t   (reject iff P(a<=t) < 2/3, derived from the payoffs)
  a = a lower quantile of t (fair price is never punished, only rejected-fraud pays 0)
Not covered/related -> t = 0 -> a = 0, b = 0.
"""
import argparse
import base64
import datetime as dt
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from statistics import NormalDist

import requests

# load .env (gitignored) without overriding real environment variables
_env = Path(__file__).parent / ".env"
if _env.exists():
    for _l in _env.read_text().splitlines():
        if "=" in _l and not _l.lstrip().startswith("#"):
            _k, _v = _l.split("=", 1)
            os.environ.setdefault(_k.strip(), _v.strip())

BASE_URL = os.environ.get("C2F_BASE_URL", "https://c2f.public.quantco.cloud").rstrip("/")
MODEL = os.environ.get("OPENAI_MODEL", "gpt-5.6-luna")  # claude-* models (e.g. claude-opus-5-5) go through _claude_json
REASONING_EFFORT = os.environ.get("C2F_EFFORT", "low")  # gpt-5*/o* only
CASES_DIR = Path(os.environ.get("C2F_CASES_DIR", Path(__file__).parent / "cases"))
LOG_DIR = Path(__file__).parent / "runs"
LLM_TIMEOUT = float(os.environ.get("C2F_LLM_TIMEOUT", "40"))  # seconds, whole call

# --- tunable risk parameters -------------------------------------------------
B_Q_LARGE = float(os.environ.get("C2F_B_Q_LARGE", "0.50"))  # b quantile for lines with median >= LARGE_EUR (set equal to B_Q to disable)
LARGE_EUR = float(os.environ.get("C2F_LARGE_EUR", "150"))
B_QUANTILE = float(os.environ.get("C2F_B_Q", "0.40"))  # acceptance limit quantile (was 1/3: 11 wrongful rejections in games 1-5)
A_QUANTILE = float(os.environ.get("C2F_A_Q", "0.30"))      # charge price quantile
COVERED_FLOOR = float(os.environ.get("C2F_COVERED_FLOOR", "0.5"))  # below -> t=0
# a-rule: "optimal" maximises a * P(t >= a) (see optimal_a); "quantile" uses the fixed A_QUANTILE.
A_MODE = os.environ.get("C2F_A_MODE", "quantile")

SIGMA_FLOOR = float(os.environ.get("C2F_SIGMA_FLOOR", "0.25"))
# Split pipeline: classification (with the policy) and pricing (policy-free) run as separate parallel calls;
# sub-limits / payout reductions are then applied in code. C2F_SPLIT=0 restores the old single combined call.
SPLIT = os.environ.get("C2F_SPLIT", "0") != "0"
CLASS_MODEL = os.environ.get("C2F_CLASS_MODEL", "") or MODEL
PRICE_MODEL = os.environ.get("C2F_PRICE_MODEL", "") or MODEL
# a is pulled down on lines whose t depends on policy mechanics (sub-limit scaling / payout reduction): those
# were the lines where we overshot t (game 1 line 1). 1.0 disables.
MECH_A_SHRINK = float(os.environ.get("C2F_MECH_A_SHRINK", "0.85"))
# a-gate: lines the LLM flags not covered but with P(covered) >= A_GATE still get a > 0 (b stays 0).
MAX_LINE_EUR = float(os.environ.get("C2F_MAX_LINE_EUR", "250000"))
A_GATE = float(os.environ.get("C2F_A_GATE", "0.15"))
A_GATE_SHRINK = float(os.environ.get("C2F_A_GATE_SHRINK", "0.6"))
# Closed-loop price-level calibration (calib.py): a and b are scaled by k_a / k_b fitted on our own outcomes of past
# games (calib.json, refreshed by the daemon after every game). Loaded at the start of play(); backtest.py never loads
# it, so replays stay at k = 1 (the reference calib.py fits against). C2F_CALIB=0 disables.
CALIB = os.environ.get("C2F_CALIB", "1") != "0"
CALIB_K = (1.0, 1.0)
N = NormalDist()

PROMPT = """You are a senior insurance claims expert (German property / motor insurance).
Judge each invoice line for the claim below. For every line decide:
 - covered: is it covered under the policy (check exclusions, deductibles, limits, sub-limits)?
 - related: is it plausibly caused by the reported damage (check the description and images)?
 - fair gross total: the maximum price in EUR a claims expert would consider appropriate for the
   WHOLE line (quantity x unit price), INCLUDING 19% German VAT unless the policy says otherwise.
Give a belief over that fair value: p10, median, p90 (EUR, gross, whole line).
p_ok = your probability (0-1) that the line is BOTH covered and related (if not, fair value is 0).
Apply the policy's payout mechanics to the fair value: sub-limits (shared across ALL lines of the same class of property, incl. VAT), percentage reductions (e.g. halved when a required protective device is missing and the case says so), no-improvement clauses (standard-grade equivalent only), and rules making attendance/call-out charges non-indemnifiable when the underlying work is not. Read the clauses the case actually triggers; do not assume.\nUse German market prices (Handwerker rates, materials, parts, labour hours).\nFIRST extract every numeric anchor from the damage description (purchase price, bonus, 'nearly what he paid', ages, areas, hours) and make your line totals consistent with them; do not under-price below such anchors.
Respond with JSON only:
{"items":[{"index":<int as numbered on invoice, 1-based>,"description":"...","covered":bool,"related":bool,
 "p_ok":0.0,"p10":0.0,"median":0.0,"p90":0.0,"reason":"<=20 words"}]}
Include EVERY invoice line, in order.
"""

# --- R&D pricing (C2F_RND=1): "itemise" prompt, see docs/research/pricing-error-forensics.md ---------------
# Root cause of 9/17 overshoots (games 1-8): the model gave small lines a lump "typical invoice line" price
# instead of building it from quantity, scope and an hourly rate. The block forces a build-up before the numbers.
# Because it removes the bias at the source, RND turns the post-game-8 K_OTHER=0.7 multiplier off by default
# (otherwise the same bias is corrected twice).
RND = os.environ.get("C2F_RND", "1") != "0"
ITEMISE_BLOCK = """PRICING METHOD (apply to every covered line before you give numbers):
1. Scope: price only the operation and material the line names, for the quantity on the invoice ('pcs' = units of that line, 'flat rate' = one job). Do not add work the line does not name. A line naming two operations (e.g. a repair including leak detection) is one visit by one tradesperson: price the combined job, not two standalone jobs each with its own call-out.
2. Build-up: write it in "calc" BEFORE the numbers: quantity x unit rate, or labour hours x hourly rate + materials, net, then x 1.19. German reference (net): skilled trade labour 55-75 EUR/h; small domestic repairs take 1-3 h; one attendance/vehicle/call-out charge is a flat 30-50 EUR. Disposal is charged by volume or weight at recycling-yard gate fees (tens of EUR per m3 of timber or green waste; a single glass pane costs a few euros to deposit).
3. Shared costs (travel, haulage, call-out, set-up) are charged once per invoice; when several lines come from one visit or one haul, do not load each line with them.
4. Device REPAIRS (laptops, phones): price manufacturer or authorised-service parts and labour (genuine display assemblies and housings for premium laptops cost several hundred EUR each); a repair can approach, but not exceed, the replacement value of an equivalent device. Device REPLACEMENTS (TV sets, speakers, appliances, electronics bought new): price a current standard-grade equivalent at mainstream German online-retail prices, not the original premium model, not list price.
5. Labour/sundries lines that support covered work on the same invoice are real work: price them as hours x rate, not as a token.
6. A sub-limit shared by several lines: if their fair totals together exceed it, scale all of them down by the same factor (rateably); do not cut one line and keep the others whole.
"""
PROMPT_BASE = PROMPT
# C2F_RND_MODE: "ensemble" (default) runs N_SAMPLES of the base prompt AND N_SAMPLES of the itemise prompt in
# parallel, prices each the way it was validated (base: K_OTHER_BASE 0.7; itemise: K 1.0 + small-line b guard)
# and submits the geometric mean of the two (a, b) per line. The two prompts make different errors (base
# over-prices service lines, itemise under-prices some), so averaging cancels part of each. "itemise" = itemise only.
RND_MODE = os.environ.get("C2F_RND_MODE", "ensemble")
ENSEMBLE = RND and RND_MODE == "ensemble"
ENSEMBLE_SIG = f"|ens-v1|{PROMPT_BASE}" if ENSEMBLE else ""  # backtest.py cache key
if RND:
    PROMPT = PROMPT.replace("Respond with JSON only:", ITEMISE_BLOCK + "Respond with JSON only:", 1).replace(
        '"p_ok":0.0,"p10":0.0,', '"p_ok":0.0,"calc":"<build-up, <=25 words>","p10":0.0,', 1)
    assert "PRICING METHOD" in PROMPT and '"calc"' in PROMPT, "RND prompt patch did not apply"
# small-line b guard: an itemised median can come out too low on small lines (e.g. disposal of one pane at 18);
# rivals pricing near t would then be wrongly rejected at 1.5x. For lines with median below RND_SMALL_EUR the
# acceptance limit is at least RND_SMALL_B_MULT x a. Untested; 1.0 disables.
RND_SMALL_EUR = float(os.environ.get("C2F_RND_SMALL_EUR", "100"))
RND_SMALL_B_MULT = float(os.environ.get("C2F_RND_SMALL_B_MULT", "1.3" if RND else "1.0"))

# --- opt-in cross-provider super-ensemble -----------------------------------
# Kept off by default so existing backtests and the normal runner are unchanged.
SPECIALIST_MEDIAN = os.environ.get("C2F_SPECIALIST_MEDIAN") == "1"
SUPER_ENS = os.environ.get("C2F_SUPER_ENS", "0") != "0"
GEMINI_MODEL = os.environ.get("C2F_GEMINI_MODEL", "gemini-4-carbon")
SECONDARY_MODEL = os.environ.get("C2F_SECONDARY_MODEL", "gpt-6.2-sol")
GEMINI_THINK = int(os.environ.get("C2F_GEMINI_THINK", "1536"))
SUPER_A_Q = float(os.environ.get("C2F_SUPER_A_Q", "0.35"))
SUPER_B_Q = float(os.environ.get("C2F_SUPER_B_Q", "0.35"))
SUPER_B_Q_LARGE = float(os.environ.get("C2F_SUPER_B_Q_LARGE", "0.44"))
SUPER_COV_B = float(os.environ.get("C2F_SUPER_COV_B", "0.45"))
SUPER_COND_A = os.environ.get("C2F_SUPER_COND_A", "0") != "0"
_COND_OLD = "p_ok = your probability (0-1) that the line is BOTH covered and related (if not, fair value is 0)."
_QTY_RULE = ("CRITICAL QUANTITY RULE: price the FULL invoiced quantity/hours; never reduce them except for explicit "
             "numeric policy sub-limits, percentage deductions, or covered-vs-excluded apportionment.")
_COND_NEW = ("p_ok = your probability (0-1) that the line is BOTH covered and related. Give p10, median and p90 "
             "as the conditional fair gross total if covered and related (positive except pure admin/processing fees). " + _QTY_RULE)
_SUPER_RULES = """SIBLING-LINE, PHOTO SCALE & POLICY CALIBRATION (check the whole invoice & photo before pricing):
- SUMMARY / PACKAGE LINES (NO separate trade 'hrs' or equipment 'days' line on that contractor's invoice, OR report states laying/work is priced into lump lines): a '1 flat rate' or '1 pcs' summary line carries the FULL scope:
  * Unitemised construction/wall dryer flat-rate (no separate 'days' rental line, commercial unit): 300-420 EUR net (7-day drying + setup, NOT a 1-day 45 EUR drop-off and NOT >500 EUR net unless >10 days stated).
  * Multi-step wall preparation + rough repair + service opening lump line: 240-380 EUR net; turnkey wall-closing + plastering + priming + painting summary line (sole line on painter invoice): 450-650 EUR net.
- SIBLING-SUPPORTED '1 pcs' LINES (when 'hrs' labour or 'days' rental IS billed on another line of the SAME contractor invoice AND report does NOT say laying/work was priced in the lump lines): do NOT double-count trade hours or call-out! Price only incremental materials/setup (setup next to 'days' dryer: 40-70 EUR net; minor 1 pcs cleaning/inspection/moisture check next to 'hrs': 50-95 EUR net; small repair rubble disposal <0.3 m3: 30-48 EUR net).
- PHOTO VISUAL SCALE & DECOYS: Match equipment & repair size to what is physically shown in the photo (e.g. a small portable domestic plug-in dehumidifier is 45-60 EUR gross total, not an industrial dryer; 1-2 m skirting board strip is 80-160 EUR gross, not a whole room). Ignore pasted clipboard/checklist text referencing unrelated rooms or other claims.
- DUPLICATES, CLIFFS & CAPS: Duplicate disposal/work (same or second trade invoice) -> ONLY lowest index is covered; later duplicates = covered=false, p_ok=0. 1 vehicle/call-out per covered invoice (35-55 EUR net). Unitemised surcharge or cliff threshold ('no partial payment' if exceeded) = 0. Always include 19% VAT (x 1.19). Sub-limits are ceilings: scale rateably ONLY when the sum of covered lines sharing that cap actually exceeds the cap; if below the cap, do NOT reduce or write 'rateably'.
"""


def _make_super_prompts(cond_a):
    cond = _COND_NEW if cond_a else _COND_OLD + "\n" + _QTY_RULE
    sp = PROMPT.replace(_COND_OLD, cond).replace(
        "small domestic repairs take 1-3 h;",
        "single minor component fixes take 1-2.5 h, multi-visit summary packages take 5-8 h, and '1 pcs' lines alongside a separate 'hrs' line get no duplicate hours;",
    ).replace("Respond with JSON only:", _SUPER_RULES + "Respond with JSON only:", 1)
    sb = PROMPT_BASE.replace(_COND_OLD, cond).replace("Respond with JSON only:", _SUPER_RULES + "Respond with JSON only:", 1)
    return sp, sb


SUPER_PROMPT, SUPER_PROMPT_BASE = _make_super_prompts(SUPER_COND_A)


def enable_live_v2():
    """Force V2.8 super-ensemble defaults on live CLI startup (overrides stale C2F_SUPER_ENS=0 in VM .env)."""
    global CALIB, SUPER_ENS, SUPER_COND_A, SPECIALIST_MEDIAN, SUPER_A_Q, SUPER_B_Q, SUPER_B_Q_LARGE, SUPER_COV_B, SUPER_PROMPT, SUPER_PROMPT_BASE
    if os.environ.get("C2F_LIVE_V2", "1") == "0":
        return
    CALIB = os.environ.get("C2F_LIVE_CALIB", "0") != "0"
    SUPER_ENS = True
    SUPER_COND_A = os.environ.get("C2F_LIVE_COND_A", "1") != "0"
    SPECIALIST_MEDIAN = os.environ.get("C2F_LIVE_SPECIALIST", "1") != "0"
    SUPER_A_Q = float(os.environ.get("C2F_LIVE_A_Q", "0.35"))
    SUPER_B_Q = float(os.environ.get("C2F_LIVE_B_Q", "0.65"))
    SUPER_B_Q_LARGE = float(os.environ.get("C2F_LIVE_B_Q_LARGE", "0.70"))
    SUPER_COV_B = float(os.environ.get("C2F_LIVE_COV_B", "0.68"))
    SUPER_PROMPT, SUPER_PROMPT_BASE = _make_super_prompts(SUPER_COND_A)


CLASSIFY_PROMPT = """You are a senior insurance claims expert (German property / motor insurance).
You get a policy, a damage description and an invoice whose lines have quantities and units but NO prices.
Do NOT estimate prices. For EVERY invoice line decide:
 - covered: is it covered under the policy (check exclusions carefully)?
 - related: is it plausibly caused by the reported damage (check the description and images)?
 - p_ok: your probability (0-1) that the line is BOTH covered and related.
 - limit_eur: the EUR upper limit (gross, incl. VAT) the policy puts on this line's payout (sub-limit, maximum per
   class of property), or null if none applies. Read the clauses the case actually triggers; do not assume.
 - limit_group: a short label shared by ALL lines that fall under the SAME sub-limit (the limit is shared across them),
   else null.
 - payout_factor: a reduction factor in (0,1] the policy applies to this line (e.g. 0.5 when a required protective
   device is missing and the case says so; standard-grade-only no-improvement clauses count as 1.0), else 1.0.
Respond with JSON only:
{"items":[{"index":<int as numbered on invoice, 1-based>,"description":"...","covered":bool,"related":bool,
 "p_ok":0.0,"limit_eur":null,"limit_group":null,"payout_factor":1.0,"reason":"<=20 words"}]}
Include EVERY invoice line, in order.
"""

PRICE_PROMPT = """You are a German repair-cost and replacement-value estimator.
You get a damage description and an invoice whose lines have quantities and units but NO prices.
Ignore any insurance policy, sub-limits, caps or exclusions: price each line AS IF it were a normal, fully payable job
or item at realistic German market prices (Handwerker hourly rates, materials, parts, call-out, devices).
FIRST extract every numeric anchor from the description (purchase price, ages, areas, hours, 'nearly what he paid')
and keep line totals consistent with them; do not price below such anchors.
For EVERY line give the fair GROSS total in EUR for the WHOLE line (quantity x unit price), INCLUDING 19% German VAT:
a belief p10, median, p90.
Respond with JSON only:
{"items":[{"index":<int as numbered on invoice, 1-based>,"description":"...","p10":0.0,"median":0.0,"p90":0.0,
 "reason":"<=20 words"}]}
Include EVERY invoice line, in order.
"""


# --- API ---------------------------------------------------------------------
_API_SESSION = requests.Session()


def api(method, path, **kw):
    key = os.environ.get("TEAM_API_KEY")
    if not key:
        sys.exit("TEAM_API_KEY not set")
    timeout = kw.pop("timeout", 15)
    return _API_SESSION.request(method, f"{BASE_URL}{path}", headers={"X-API-Key": key}, timeout=timeout, **kw)


def list_games():
    r = api("GET", "/api/games/list")
    r.raise_for_status()
    return r.json()


KEYS_MD = Path(__file__).parent / "KEYS.md"


def record_key(game_id, key):
    """HARD RULE: every case decryption key we get is stored in KEYS.md (one row per game)."""
    rows = {}
    if KEYS_MD.exists():
        for line in KEYS_MD.read_text().splitlines():
            parts = [c.strip() for c in line.strip("|").split("|")]
            if len(parts) >= 3 and parts[0].isdigit():
                rows[int(parts[0])] = (parts[1].strip("`"), parts[2])
    ts = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    rows[int(game_id)] = (key, ts)
    out = ["# Case decryption keys", "",
           "One row per game, written automatically by `c2f.py` (and `get_key`). "
           "Use `./extract_latest.py` to unzip the newest case. These are case keys only, never API keys.", "",
           "| game | key | fetched |", "|---|---|---|"]
    out += [f"| {g} | `{k}` | {t} |" for g, (k, t) in sorted(rows.items())]
    KEYS_MD.write_text("\n".join(out) + "\n")


def get_key(game_id, retries=20):
    for _ in range(retries):
        r = api("GET", f"/api/games/{game_id}/key")
        if r.status_code == 200:
            key = r.json()["decryption_key"]
            try:
                record_key(game_id, key)
            except Exception as e:
                print(f"!! could not record key: {e!r}")
            return key
        if r.status_code != 403:
            r.raise_for_status()
        time.sleep(0.5)
    raise RuntimeError("key not available")


def submit(game_id, subs, timeout=15):
    r = api("PUT", f"/api/games/{game_id}/submissions", json=subs, timeout=timeout)
    if r.status_code != 200:
        raise RuntimeError(f"submit failed {r.status_code}: {r.text}")
    return r.json()


# --- case handling -----------------------------------------------------------
def find_case_zip(game_id):
    for name in (f"case_{game_id:03d}.zip", f"case_{game_id}.zip"):
        p = CASES_DIR / name
        if p.exists():
            return p
    raise FileNotFoundError(f"no zip for game {game_id} in {CASES_DIR}")


def decrypt(zip_path, key, out):
    exe = shutil.which("7z") or shutil.which("7zz") or shutil.which("7za")
    if not exe:
        sys.exit("7z not found (brew install p7zip)")
    subprocess.run([exe, "x", str(zip_path), f"-p{key}", f"-o{out}", "-y"],
                   check=True, capture_output=True)
    return Path(out)


def find(root, name):
    hits = [p for p in Path(root).rglob("*") if p.is_file() and p.name.lower() == name]
    return hits[0] if hits else None


def pdf_text(path):
    from pypdf import PdfReader
    return "\n".join((pg.extract_text() or "") for pg in PdfReader(str(path)).pages)


def load_case(root):
    read = lambda n: (find(root, n).read_text(errors="replace") if find(root, n) else "")
    inv = find(root, "invoices.pdf")
    imgs = [p for p in Path(root).rglob("*") if p.suffix.lower() in (".png", ".jpg", ".jpeg")]
    return {
        "policy": read("policy.txt"),
        "description": read("description.txt"),
        "invoice": pdf_text(inv) if inv else "",
        "invoice_pdf": inv,
        "images": imgs[:4],
    }


# --- LLM ---------------------------------------------------------------------
def _claude_json(model, system, content):
    """Claude call (Opus 5.5 etc.) via the official SDK. `content` uses the OpenAI-style parts built below
    (text / image_url data-URL / file pdf); they are converted to Anthropic blocks. Thinking is always on for
    Opus 5.5: depth is set by effort (C2F_EFFORT, default low), max_tokens leaves room for thinking + JSON,
    no temperature (rejected). Server-side refusal fallback is on ('default' routing)."""
    import anthropic
    blocks = []
    for p in content:
        if p["type"] == "text":
            blocks.append({"type": "text", "text": p["text"]})
            if not blocks[:-1]:  # policy + case text is the shared prefix of every sample in a game: prompt-cache it
                blocks[-1]["cache_control"] = {"type": "ephemeral"}
        elif p["type"] == "image_url":
            head, b64 = p["image_url"]["url"].split(",", 1)
            blocks.append({"type": "image", "source": {"type": "base64", "data": b64,
                                                       "media_type": head[5:].split(";")[0]}})
        elif p["type"] == "file":
            b64 = p["file"]["file_data"].split(",", 1)[1]
            blocks.append({"type": "document", "source": {"type": "base64", "media_type": "application/pdf", "data": b64}})
    client = anthropic.Anthropic(timeout=LLM_TIMEOUT, max_retries=0)
    resp = client.beta.messages.create(
        model=model, max_tokens=16000, system=system + "\nReply with the JSON object only.",
        output_config={"effort": REASONING_EFFORT},
        betas=["server-side-fallback-2026-07-01"], fallbacks="default",
        messages=[{"role": "user", "content": blocks}])
    if resp.stop_reason == "refusal":
        raise RuntimeError(f"claude refusal: {resp.stop_details}")
    out = "".join(b.text for b in resp.content if b.type == "text")
    return json.loads(out[out.index("{"): out.rindex("}") + 1])["items"]


def ask_llm_once(case, temperature=0.0, prompt=None, model=None, timeout=None):
    m = model or MODEL
    if m.startswith("claude"):
        text = (f"## POLICY\n{case['policy']}\n\n## DAMAGE DESCRIPTION\n{case['description']}\n\n"
                f"## INVOICE (prices removed)\n{case['invoice']}")
        content = [{"type": "text", "text": text}]
        if len(case["invoice"].strip()) < 40 and case["invoice_pdf"]:
            content.append({"type": "text", "text": "(invoice text extraction failed; PDF attached)"})
            content.append({"type": "file", "file": {"filename": "invoices.pdf", "file_data":
                            "data:application/pdf;base64," + base64.b64encode(case["invoice_pdf"].read_bytes()).decode()}})
        content += [p for p in (image_part(img) for img in case["images"]) if p]
        return _claude_json(m, prompt or PROMPT, content)
    from openai import OpenAI
    client = OpenAI(api_key=os.environ.get("OPENAI_KEY") or os.environ.get("OPENAI_API_KEY"),
                    timeout=timeout or LLM_TIMEOUT, max_retries=0)
    text = (f"## POLICY\n{case['policy']}\n\n## DAMAGE DESCRIPTION\n{case['description']}\n\n"
            f"## INVOICE (prices removed)\n{case['invoice']}")
    content = [{"type": "text", "text": text}]
    if len(case["invoice"].strip()) < 40 and case["invoice_pdf"]:
        content.append({"type": "text", "text": "(invoice text extraction failed; PDF attached)"})
        b64 = base64.b64encode(case["invoice_pdf"].read_bytes()).decode()
        content.append({"type": "file", "file": {"filename": "invoices.pdf",
                                                  "file_data": f"data:application/pdf;base64,{b64}"}})
    content += [p for p in (image_part(img) for img in case["images"]) if p]  # downscaled, same as the Claude path
    kw = {}
    if m.startswith(("gpt-5", "gpt-6", "o1", "o3", "o4")):  # reasoning models: no temperature
        kw["reasoning_effort"] = REASONING_EFFORT
    else:
        kw["temperature"] = temperature
    resp = client.chat.completions.create(
        model=m, response_format={"type": "json_object"}, **kw,
        messages=[{"role": "system", "content": prompt or PROMPT}, {"role": "user", "content": content}])
    return json.loads(resp.choices[0].message.content)["items"]


def _chat_json(model, system, content, temperature=0.0):
    if model.startswith("claude"):
        return _claude_json(model, system, content)
    from openai import OpenAI
    client = OpenAI(api_key=os.environ.get("OPENAI_KEY") or os.environ.get("OPENAI_API_KEY"),
                    timeout=LLM_TIMEOUT, max_retries=0)
    kw = {}
    if model.startswith(("gpt-5", "gpt-6", "o1", "o3", "o4")):  # reasoning models: no temperature
        kw["reasoning_effort"] = REASONING_EFFORT
    else:
        kw["temperature"] = temperature
    resp = client.chat.completions.create(
        model=model, response_format={"type": "json_object"}, **kw,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": content}])
    return json.loads(resp.choices[0].message.content)["items"]


def image_part(img, max_px=1024):
    """Downscaled JPEG data-URL part (full-size photos are up to 30 MB and were sent 3x per round)."""
    try:
        from PIL import Image
        import io
        im = Image.open(img).convert("RGB")
        im.thumbnail((max_px, max_px))
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=70)
        b64, mime = base64.b64encode(buf.getvalue()).decode(), "image/jpeg"
    except Exception:
        if img.stat().st_size > 1_500_000:  # no Pillow and too big: skip rather than blow the time budget
            return None
        b64 = base64.b64encode(img.read_bytes()).decode()
        mime = "image/png" if img.suffix.lower() == ".png" else "image/jpeg"
    return {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}", "detail": "low"}}


def classify_once(case):
    """Policy-aware call: covered / related / p_ok / limits. No prices."""
    text = (f"## POLICY\n{case['policy']}\n\n## DAMAGE DESCRIPTION\n{case['description']}\n\n"
            f"## INVOICE (prices removed)\n{case['invoice']}")
    content = [{"type": "text", "text": text}]
    for img in case["images"]:
        part = image_part(img)
        if part:
            content.append(part)
    return _chat_json(CLASS_MODEL, CLASSIFY_PROMPT, content)


def price_once(case, temperature=0.0):
    """Policy-free call: market price belief per line. Short prompt, so a stronger model is cheap."""
    text = f"## DAMAGE DESCRIPTION\n{case['description']}\n\n## INVOICE (prices removed)\n{case['invoice']}"
    return _chat_json(PRICE_MODEL, PRICE_PROMPT, [{"type": "text", "text": text}], temperature)


def _num(x, default=None):
    try:
        v = float(x)
        return v if math.isfinite(v) else default
    except (TypeError, ValueError):
        return default


def apply_mechanics(items):
    """Apply payout reductions and shared sub-limits to the policy-free price belief, in code.

    Lines sharing a limit_group share ONE limit: if the summed medians exceed it, every line of the group is scaled
    by limit / sum. Lines flagged `_mech` had their t shaped by policy mechanics (their a is shrunk in price_items).
    """
    groups = {}
    for it in items:
        f = _num(it.get("payout_factor"), 1.0)
        f = f if f and 0 < f <= 1 else 1.0
        if f != 1.0:
            for k in ("median", "p10", "p90"):
                it[k] = float(it.get(k, 0)) * f
            it["_mech"] = True
            it["reason"] = f"{it.get('reason', '')} [payout x{f:g}]"
        lim = _num(it.get("limit_eur"))
        if lim and lim > 0 and it.get("covered", True) and it.get("related", True):
            groups.setdefault(it.get("limit_group") or f"line{it['index']}", []).append((it, lim))
    for g, members in groups.items():
        lim = min(l for _, l in members)
        total = sum(float(it.get("median", 0)) for it, _ in members)
        if total > lim > 0:
            scale = lim / total
            for it, _ in members:
                for k in ("median", "p10", "p90"):
                    it[k] = float(it.get(k, 0)) * scale
                it["_mech"] = True
                it["reason"] = f"{it.get('reason', '')} [limit {lim:g} shared, x{scale:.2f}]"
    return items


def merge_stages(cls_items, price_samples):
    """Join classification (flags, limits) with the aggregated policy-free price belief, then apply mechanics."""
    priced = {it["index"]: it for it in aggregate(price_samples)}
    out = []
    for i, c in enumerate(cls_items, 1):
        idx = int(c.get("index", i))
        p = priced.get(idx, {})
        out.append({
            "index": idx, "description": c.get("description") or p.get("description", ""),
            "covered": bool(c.get("covered", True)), "related": bool(c.get("related", True)),
            "p_ok": float(c.get("p_ok", 1.0)),
            "median": float(p.get("median", 0)), "p10": float(p.get("p10", 0)), "p90": float(p.get("p90", 0)),
            "limit_eur": c.get("limit_eur"), "limit_group": c.get("limit_group"),
            "payout_factor": c.get("payout_factor", 1.0),
            "reason": f"{c.get('reason', '')} | price: {p.get('reason', 'MISSING PRICE')}",
        })
    return apply_mechanics(out)


def ask_llm_split(case, on_first=None, deadline=47):
    """1 classification call + N_SAMPLES policy-free pricing calls, all in parallel."""
    from concurrent.futures import ThreadPoolExecutor, as_completed
    temps = [0.0] + [SAMPLE_TEMP] * (N_SAMPLES - 1)
    ex = ThreadPoolExecutor(N_SAMPLES + 1)
    cf = ex.submit(classify_once, case)
    pfs = [ex.submit(price_once, case, t) for t in temps]
    cls, samples, last_err, fast_sent = None, [], None, False

    def maybe_fast():
        nonlocal fast_sent
        if cls is not None and samples and not fast_sent and on_first and N_SAMPLES > 1:
            fast_sent = True
            try:
                on_first(merge_stages(cls, samples))
            except Exception as e:
                print(f"!! fast submit failed: {e!r}")

    try:
        for f in as_completed([cf] + pfs, timeout=deadline):
            try:
                r = f.result()
                if f is cf:
                    cls = r
                else:
                    samples.append(r)
                maybe_fast()
            except Exception as e:
                last_err = e
    except Exception as e:
        last_err = e
    ex.shutdown(wait=False, cancel_futures=True)
    if cls is None or not samples:
        raise RuntimeError(f"split LLM failed (classification ok: {cls is not None}, price samples: {len(samples)}): {last_err!r}")
    return merge_stages(cls, samples)


N_SAMPLES = int(os.environ.get("C2F_SAMPLES", "3"))
SAMPLE_TEMP = float(os.environ.get("C2F_TEMP", "0.5"))


def aggregate(samples):
    """Merge several LLM samples per line index: majority vote on flags, median of medians,
    median p10/p90, mean p_ok. Robust to junk: null/NaN/negative/non-numeric numbers count as 0 (a sample cannot
    crash the round), and items with a non-positive or non-integer index are dropped (e.g. a 0-based sample)."""
    from statistics import mean, median
    by_idx = {}
    for items in samples:
        for i, it in enumerate(items, 1):
            idx = _num(it.get("index", i))
            if idx is None or int(idx) != idx or idx < 1:
                continue
            by_idx.setdefault(int(idx), []).append(it)
    pos = lambda x, k: max(_num(x.get(k), 0.0) or 0.0, 0.0)
    out = []
    for idx in sorted(by_idx):
        its = by_idx[idx]
        yes = lambda k: sum(bool(x.get(k, True)) for x in its) * 2 > len(its)
        meds = [pos(x, "median") for x in its]
        out.append({
            "index": idx, "description": its[0].get("description", ""),
            "covered": yes("covered"), "related": yes("related"),
            "p_ok": mean(min(max(_num(x.get("p_ok"), 1.0), 0.0), 1.0) for x in its),
            "median": median(meds),
            "p10": median([pos(x, "p10") for x in its if pos(x, "median") > 0] or [0]),
            "p90": median([pos(x, "p90") for x in its]),
            "reason": str(its[0].get("reason", "")) + (f" [n={len(its)}, medians={sorted(meds)}]" if len(its) > 1 else "")
                      + (f" calc: {str(its[0]['calc'])[:120]}".replace("|", "/") if its[0].get("calc") else ""),
        })
    return out


def ask_llm(case, on_first=None, deadline=47):
    if SPLIT:
        return ask_llm_split(case, on_first, deadline)
    return ask_llm_combined(case, on_first, deadline)


def ask_llm_combined(case, on_first=None, deadline=47):
    """Legacy single-prompt path (C2F_SPLIT=0): N_SAMPLES parallel calls. on_first(items) fires on the first finished sample (fast fallback
    submission); returns the aggregate of whatever finished by the deadline."""
    from concurrent.futures import ThreadPoolExecutor, as_completed
    if SUPER_ENS:
        return ask_llm_super_ensemble(case, on_first, deadline)
    if ENSEMBLE:
        return ask_llm_ensemble(case, on_first, deadline)
    temps = [0.0] + [SAMPLE_TEMP] * (N_SAMPLES - 1)
    samples, last_err = [], None
    ex = ThreadPoolExecutor(N_SAMPLES)
    futs = [ex.submit(ask_llm_once, case, t) for t in temps]
    try:
        for f in as_completed(futs, timeout=deadline):
            try:
                samples.append(f.result())
                if len(samples) == 1 and on_first and N_SAMPLES > 1:
                    try:
                        on_first(aggregate(samples))
                    except Exception as e:
                        print(f"!! fast submit failed: {e!r}")
            except Exception as e:
                last_err = e
    except Exception as e:
        last_err = e
    ex.shutdown(wait=False, cancel_futures=True)
    if not samples:
        raise RuntimeError(f"all LLM samples failed: {last_err!r}")
    return aggregate(samples)


def merge_ensemble(itemise_items, base_items):
    """Itemise aggregate with the base-prompt aggregate attached per line as '_base' (priced separately)."""
    base = {int(x["index"]): {**x, "_src": "base"} for x in base_items}
    if not itemise_items:
        return list(base.values())
    return [{**x, **({"_base": base[int(x["index"])]} if int(x["index"]) in base else {})} for x in itemise_items]


def ask_llm_ensemble(case, on_first=None, deadline=47):
    """C2F_RND ensemble: N_SAMPLES itemise + N_SAMPLES base-prompt calls in parallel (same latency as one set).
    on_first fires on the first finished sample of either prompt (fast fallback submission)."""
    from concurrent.futures import ThreadPoolExecutor, as_completed
    temps = [0.0] + [SAMPLE_TEMP] * (N_SAMPLES - 1)
    got, last_err = {"itemise": [], "base": []}, None
    ex = ThreadPoolExecutor(2 * N_SAMPLES)
    futs = {ex.submit(ask_llm_once, case, t, PROMPT): "itemise" for t in temps}
    futs.update({ex.submit(ask_llm_once, case, t, PROMPT_BASE): "base" for t in temps})
    try:
        for f in as_completed(futs, timeout=deadline):
            try:
                got[futs[f]].append(f.result())
                if sum(map(len, got.values())) == 1 and on_first:
                    try:
                        first = aggregate(got[futs[f]])
                        on_first(first if futs[f] == "itemise" else merge_ensemble([], first))
                    except Exception as e:
                        print(f"!! fast submit failed: {e!r}")
            except Exception as e:
                last_err = e
    except Exception as e:
        last_err = e
    ex.shutdown(wait=False, cancel_futures=True)
    if not any(got.values()):
        raise RuntimeError(f"all LLM samples failed: {last_err!r}")
    return merge_ensemble(aggregate(got["itemise"]) if got["itemise"] else [],
                          aggregate(got["base"]) if got["base"] else [])


_GEMINI_SCHEMA = {
    "type": "OBJECT",
    "properties": {"items": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
        "index": {"type": "INTEGER"}, "description": {"type": "STRING"},
        "covered": {"type": "BOOLEAN"}, "related": {"type": "BOOLEAN"},
        "p_ok": {"type": "NUMBER"}, "calc": {"type": "STRING"},
        "p10": {"type": "NUMBER"}, "median": {"type": "NUMBER"},
        "p90": {"type": "NUMBER"}, "reason": {"type": "STRING"},
    }, "required": ["index", "description", "covered", "related", "p_ok", "p10", "median", "p90", "reason"]}}},
    "required": ["items"],
}


def ask_gemini_once(case, temperature=0.0, prompt=None):
    """Route directly to SECONDARY_MODEL (gpt-6.2-sol) on OpenAI unless C2F_ALLOW_GEMINI=1 is explicitly enabled."""
    key = os.environ.get("GEMINI_API_KEY", "").strip() if os.environ.get("C2F_ALLOW_GEMINI") == "1" else ""
    if not key:
        return ask_llm_once(case, temperature, prompt or SUPER_PROMPT, model=SECONDARY_MODEL, timeout=max(LLM_TIMEOUT, 44.0))
    text = (f"## POLICY\n{case['policy']}\n\n## DAMAGE DESCRIPTION\n{case['description']}\n\n"
            f"## INVOICE (prices removed)\n{case['invoice']}")
    parts = [{"text": text}]
    for img in case["images"]:
        p = image_part(img)
        if p:
            head, b64 = p["image_url"]["url"].split(",", 1)
            parts.append({"inline_data": {"mime_type": head[5:].split(";")[0], "data": b64}})
    budget = min(GEMINI_THINK, 1024) if invoice_line_count(case["invoice"]) >= 10 else GEMINI_THINK
    r = requests.post(
        f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent",
        headers={"x-goog-api-key": key},
        json={"systemInstruction": {"parts": [{"text": prompt or SUPER_PROMPT}]},
              "contents": [{"role": "user", "parts": parts}],
              "generationConfig": {"temperature": temperature, "responseMimeType": "application/json",
                                   "responseSchema": _GEMINI_SCHEMA,
                                   "thinkingConfig": {"thinkingBudget": budget}}},
        timeout=LLM_TIMEOUT)
    r.raise_for_status()
    cparts = r.json()["candidates"][0]["content"]["parts"]
    out = "".join(p.get("text", "") for p in cparts if not p.get("thought"))
    return json.loads(out[out.index("{"): out.rindex("}") + 1])["items"]


def ask_llm_super_ensemble(case, on_first=None, deadline=47):
    """Two Gemini arms plus four Luna arms; provider failures fail open."""
    from concurrent.futures import ThreadPoolExecutor, as_completed
    got = {"g4_i": [], "g4_b": [], "lu_i": [], "lu_b": []}
    last_err, fast_done, errors = None, False, []
    ex = ThreadPoolExecutor(6)
    futs = {
        ex.submit(ask_gemini_once, case, 0.0, SUPER_PROMPT): "g4_i",
        ex.submit(ask_gemini_once, case, 0.0, SUPER_PROMPT_BASE): "g4_b",
        ex.submit(ask_llm_once, case, 0.0, SUPER_PROMPT): "lu_i",
        ex.submit(ask_llm_once, case, SAMPLE_TEMP, SUPER_PROMPT): "lu_i",
        ex.submit(ask_llm_once, case, 0.0, SUPER_PROMPT_BASE): "lu_b",
        ex.submit(ask_llm_once, case, SAMPLE_TEMP, SUPER_PROMPT_BASE): "lu_b",
    }
    try:
        for f in as_completed(futs, timeout=deadline):
            try:
                got[futs[f]].append(f.result())
                if not fast_done and on_first and (got["g4_i"] or got["lu_i"]):
                    fast_done = True
                    seed = aggregate(got["g4_i"] or got["lu_i"])
                    on_first([{**x, "_super": {("g4_i" if got["g4_i"] else "lu_i"): x}} for x in seed])
            except Exception as e:
                last_err = e
                errors.append(f"{futs[f]}:{type(e).__name__}")
    except Exception as e:
        last_err = e
    ex.shutdown(wait=False, cancel_futures=True)
    missing = [k for k, samples in got.items() if not samples]
    if errors or missing:
        print(f"super ensemble diagnostics: completed={{{', '.join(f'{k}:{len(v)}' for k, v in got.items())}}} "
              f"missing={missing} errors={errors}")
    if not any(got.values()):
        raise RuntimeError(f"all super-ensemble calls failed: {last_err!r}")
    ag = {k: {int(x["index"]): x for x in aggregate(v)} for k, v in got.items() if v}
    out = []
    for i in sorted({i for d in ag.values() for i in d}):
        base = next(ag[k][i] for k in ("g4_i", "lu_i", "g4_b", "lu_b") if i in ag.get(k, {}))
        out.append({**base, "_super": {k: ag[k][i] for k in ag if i in ag[k]}})
    return out


# --- pricing -----------------------------------------------------------------
def t_quantile(item, q):
    """Quantile of t from a lognormal fitted to (p10, median, p90); 0 if not covered/related."""
    p_ok = float(item.get("p_ok", 1.0))
    if not item.get("covered", True) or not item.get("related", True):
        p_ok = min(p_ok, 0.05)
    else:
        p_ok = max(p_ok, 0.9)  # LLM p_ok is poorly calibrated; trust the covered/related flags
    med, p10, p90 = (float(item.get(k, 0)) for k in ("median", "p10", "p90"))
    if med <= 0:
        return 0.0
    # P(t = 0) = 1 - p_ok. Quantile q of the mixture:
    if q <= 1 - p_ok:
        return 0.0
    qc = (q - (1 - p_ok)) / p_ok  # conditional quantile among "ok" outcomes
    sigma = max(math.log(max(p90, med * 1.01) / max(p10, 1e-9, med * 0.01)) / (2 * 1.2816), SIGMA_FLOOR)
    return med * math.exp(sigma * N.inv_cdf(min(max(qc, 1e-6), 1 - 1e-6)))


def _t_params(item):
    """(p_ok, median, sigma) of the t belief, with the same flooring as t_quantile."""
    p_ok = float(item.get("p_ok", 1.0))
    if not item.get("covered", True) or not item.get("related", True):
        p_ok = min(p_ok, 0.05)
    else:
        p_ok = max(p_ok, 0.9)
    med, p10, p90 = (float(item.get(k, 0)) for k in ("median", "p10", "p90"))
    if med <= 0:
        return p_ok, 0.0, 0.05
    sigma = max(math.log(max(p90, med * 1.01) / max(p10, 1e-9, med * 0.01)) / (2 * 1.2816), SIGMA_FLOOR)
    return p_ok, med, sigma


def optimal_a(item):
    """Charge price maximising expected income per opponent, a * P(t >= a).

    A fair a (a <= t) is paid a, or 1.5a if the insurer wrongly rejects; an inflated a (a > t) pays
    nothing from rejecting opponents (e.g. teams that submitted nothing). So the loss from overshooting t
    is far larger than from undershooting, and the best a sits below the median
    (about 0.75-0.8 x median for lognormal sigma 0.2-0.5; it approaches the median as sigma grows).
    """
    p_ok, med, sigma = _t_params(item)
    if med <= 0 or p_ok <= 0:
        return 0.0
    best_a, best_v = 0.0, 0.0
    for k in range(1, 201):  # grid 0.005 .. 1.0 x median (never charge above our own median)
        a = med * k * 0.005
        v = a * p_ok * (1 - N.cdf(math.log(a / med) / sigma))
        if v > best_v:
            best_a, best_v = a, v
    return best_a


import re as _re
K_DEVICE = float(os.environ.get("C2F_K_DEVICE", "1.0"))  # bias on devices/electronics lines (laptops came out t >= median)
K_OTHER = float(os.environ.get("C2F_K_OTHER", "1.0" if RND else "0.7"))  # bias on all other lines (disposal/labour/repair came out t < median); RND fixes this in the prompt
# a-rule "mult" (docs/research/decision-rules-vs-opponents.md): a and b as fixed multiples of the median,
# ignoring the LLM's own sigma (it is too narrow: fitted error spread ~0.43 vs LLM 0.25-0.38).
# Fitted on the OLD prompt's biased medians (+12%): re-fit before combining with RND.
A_MULT = float(os.environ.get("C2F_A_MULT", "0.77"))
B_MULT = float(os.environ.get("C2F_B_MULT", "0.90"))
_DEVICE = _re.compile(os.environ.get("C2F_DEVICE_RE", r"laptop|notebook"), _re.I)


K_DISPOSAL = float(os.environ.get("C2F_K_DISPOSAL", "1.0"))  # extra multiplier on disposal/clearance/haulage lines
_DISPOSAL = _re.compile(os.environ.get("C2F_DISPOSAL_RE", r"dispos|clearance|clear[- ]?away|haul|waste|debris|rubble|removal of"), _re.I)
# Type-level floor (alpha-only bounds, pooled across cases, no per-case lookup): inspection / leak detection / assessment
# / measurement / diagnostic lines came out t >= 1.5-4x our a in games 12, 20, 21, 23, 26. Multiplies on top of K.
K_INSPECT = float(os.environ.get("C2F_K_INSPECT", "1.0"))
_INSPECT_NOT = _re.compile(os.environ.get("C2F_INSPECT_NOT_RE", r"repair|replac|supply|install"), _re.I)  # mixed work lines are not inspection lines
_INSPECT = _re.compile(os.environ.get("C2F_INSPECT_RE", r"inspect|leak detect|detection|assessment|\bmeasurement|diagnos|call-out|pinpoint"), _re.I)
K_OTHER_BASE = float(os.environ.get("C2F_K_OTHER_BASE", "1.0" if MODEL.startswith("claude") else "0.85"))  # ensemble: K on base-prompt lines (as deployed)


def _bias(it):
    desc = str(it.get("description", ""))
    k_other = K_OTHER_BASE if it.get("_src") == "base" else K_OTHER
    k = K_DEVICE if _DEVICE.search(desc) else k_other
    if _DISPOSAL.search(desc) and not _DEVICE.search(desc):
        k = K_DISPOSAL if K_DISPOSAL != 1.0 else k
    if _INSPECT.search(desc) and not _INSPECT_NOT.search(desc) and not _DEVICE.search(desc):
        k *= K_INSPECT
    if k == 1.0:
        return it
    it = dict(it)
    for f in ("median", "p10", "p90"):
        if _num(it.get(f)) is not None:
            it[f] = float(it[f]) * k
    return it


def price_items(items):
    subs = []
    for i, it in enumerate(items, 1):
        if it.get("_super"):
            subs.append(_price_super_line(it, int(it.get("index", i))))
            continue
        s = _price_line(it, i)
        if it.get("_base"):  # ensemble: geometric mean with the base-prompt pricing of the same line
            s2 = _price_line(it["_base"], i)
            s["_base_limit"] = s2["acceptance_limit"]
            s["_scope_base"] = (s2["charge_price"], s2["acceptance_limit"], _num(s2["_med"], 0))
            gm = lambda x, y: round(math.sqrt(x * y), 2) if x > 0 and y > 0 else 0.0
            s["charge_price"], s["acceptance_limit"] = gm(s["charge_price"], s2["charge_price"]), gm(
                s["acceptance_limit"], s2["acceptance_limit"])
            s["charge_price"] = min(s["charge_price"], s["acceptance_limit"]) if s["acceptance_limit"] > 0 else 0.0
            if s["acceptance_limit"] > 0 and RND_SMALL_B_MULT > 1 and _num(it.get("median"), 0) < RND_SMALL_EUR:
                # small-line guard again on the COMBINED pair (the geometric mean can pull b below it)
                s["acceptance_limit"] = round(max(s["acceptance_limit"], RND_SMALL_B_MULT * s["charge_price"]), 2)
            s["_note"] = f"{s['_note']} [ens base med {s2['_med']}, a/b {s2['charge_price']}/{s2['acceptance_limit']}]"
        if CALIB_K != (1.0, 1.0) and s["acceptance_limit"] + s["charge_price"] > 0:
            import calib
            a1, b1 = s["charge_price"], s["acceptance_limit"]
            a, b = calib.apply(a1, b1, *CALIB_K)
            s["charge_price"], s["acceptance_limit"] = min(a, MAX_LINE_EUR), min(b, MAX_LINE_EUR)
            s["_note"] = f"{s['_note']} [calib k_a {CALIB_K[0]:.3f} k_b {CALIB_K[1]:.3f}: a/b {a1}/{b1} -> {a}/{b}]"
        subs.append(s)
    return subs


_SUPER_DEVICE = _re.compile(
    r"laptop|notebook|\btv\b|television|speaker|receiver|amplifier|router|phone|tablet|console|monitor|printer|camera|electronics|appliance|\bdevices?\b",
    _re.I,
)
_SUPER_INSP = _re.compile(r"inspect|leak detect|leak trac|locating the (?:leak|defect)|assessment|\bmeasurement|diagnos|pinpoint|thermograph", _re.I)
_SUPER_INSP_NOT = _re.compile(r"repair|replac|supply|install|camera|equipment|hire|dryer|call-out|callout|vehicle|travel|attendance", _re.I)
_SUPER_HOURS = _re.compile(r"\b(hours?|hrs?|std|labou?r|days?|drying|dryer|painting|restoration|preparation|rough repair)\b", _re.I)
_SUPER_ADMIN = _re.compile(r"admin|processing|handling fee", _re.I)
_SUPER_SUBLIMIT = _re.compile(r"exceeds (?:the )?(?:shared )?(?:sub[- ]?limit|limit|cap)|scaled down|reduced rateably|(?<!no )(?<!without )sub[- ]?limit.*applies", _re.I)
_SUPER_PACKAGE = _re.compile(r"dryer flat[- ]?rate|closing the wall|and closing|labour hours.*flat rate|leak detection|damage assessment|rough repair", _re.I)


def _price_super_line(it, idx):
    """Price a cross-provider line with coverage, symmetric hour-slash and sub-limit guards."""
    sp = it.get("_super", {})
    desc = str(it.get("description", ""))
    is_device = bool(_SUPER_DEVICE.search(desc))
    is_pkg = is_device or bool(_SUPER_PACKAGE.search(desc))
    is_insp = bool(_SUPER_INSP.search(desc) and not _SUPER_INSP_NOT.search(desc) and not is_device)
    is_hours = bool(_SUPER_HOURS.search(desc))
    inspect_k = 1.25 if is_insp else 1.0
    has_gemini = os.environ.get("C2F_ALLOW_GEMINI") == "1" and bool(os.environ.get("GEMINI_API_KEY", "").strip())
    if has_gemini:
        spec = [("g4_i", 0.40, 1.06 * inspect_k), ("g4_b", 0.30, 1.00 * inspect_k),
                ("lu_i", 0.15, 1.05 * inspect_k), ("lu_b", 0.15, (1.0 if is_pkg else 0.95) * inspect_k)]
    else:
        spec = [("g4_i", 0.30, 1.00 * inspect_k), ("g4_b", 0.30, (1.0 if is_pkg else 0.94) * inspect_k),
                ("lu_i", 0.20, 1.00 * inspect_k), ("lu_b", 0.20, (1.0 if is_pkg else 0.92) * inspect_k)]
    arms = [(sp[k], w, km) for k, w, km in spec if k in sp]
    total_w = sum(w for _, w, _ in arms)
    max_hours_med = max(((_num(x.get("median"), 0.0) or 0.0) * km for x, _, km in arms
                         if bool(x.get("covered", True)) and bool(x.get("related", True))), default=0.0)
    has_sublimit = any(_SUPER_SUBLIMIT.search(str(x.get("reason", "")) + " " + str(x.get("calc", ""))) for x, _, _ in arms)
    cov_w, ok_rows, cond_rows = 0.0, [], []
    for x, w, km in arms:
        ok = bool(x.get("covered", True)) and bool(x.get("related", True))
        pok = min(max(_num(x.get("p_ok"), 1.0 if ok else 0.0) or 0.0, 0.0), 1.0)
        cov_w += w * (max(pok, 0.90) if ok else min(pok, 0.08))
        med = (_num(x.get("median"), 0.0) or 0.0) * km
        labor_outlier = is_hours and max_hours_med > 0 and med < 0.60 * max_hours_med
        if med > 0 and not labor_outlier:
            p10 = (_num(x.get("p10"), med * 0.75) or med * 0.75) * km
            p90 = (_num(x.get("p90"), med * 1.35) or med * 1.35) * km
            row = (w, math.log(med), math.log(max(p10, med * 0.2)), math.log(max(p90, med * 1.02)))
            if ok:
                ok_rows.append(row)
            if ok or SUPER_COND_A:
                cond_rows.append(row)
    p_cov = cov_w / total_w if total_w else 0.0
    chosen = ok_rows if (ok_rows and p_cov >= SUPER_COV_B) else (cond_rows if SUPER_COND_A else ok_rows)
    if not chosen or (p_cov < 0.20 and (not SUPER_COND_A or _SUPER_ADMIN.search(desc))):
        return {"index": idx, "charge_price": 0.0, "acceptance_limit": 0.0,
                "_note": f"{it.get('reason', '')} [super p_cov={p_cov:.2f} -> 0]",
                "_desc": desc, "_med": 0.0, "_p_ok": round(p_cov, 3)}
    med_w = [r[0] for r in chosen]
    med_logs, p10_logs, p90_logs = [r[1] for r in chosen], [r[2] for r in chosen], [r[3] for r in chosen]
    sw = sum(med_w)
    mu = sum(w * v for w, v in zip(med_w, med_logs)) / sw
    sig_in = (sum(w * v for w, v in zip(med_w, p90_logs)) / sw -
              sum(w * v for w, v in zip(med_w, p10_logs)) / sw) / (2 * 1.2816)
    var_inter = sum(w * (v - mu) ** 2 for w, v in zip(med_w, med_logs)) / sw
    sigma = max(math.sqrt(sig_in ** 2 + var_inter), 0.22)
    med = math.exp(mu)
    if has_sublimit and p_cov >= SUPER_COV_B:
        med *= 0.85
    aq = SUPER_A_Q if p_cov >= SUPER_COV_B else min(SUPER_A_Q, 0.32)
    caution_a = 1.0 if p_cov >= 0.70 else (0.92 if SUPER_COND_A else 0.80)
    a = med * math.exp(sigma * N.inv_cdf(aq)) * caution_a
    if p_cov >= SUPER_COV_B:
        bq = SUPER_B_Q_LARGE if med >= LARGE_EUR else SUPER_B_Q
        b = med * math.exp(sigma * N.inv_cdf(bq))
        if p_cov >= 0.85 and not has_sublimit:
            max_ok_med = math.exp(max(r[1] for r in ok_rows)) if ok_rows else med
            b = max(b, 1.35 * min(a, b), min(1.12 * max_ok_med, 1.48 * med))
            if med >= RND_SMALL_EUR:
                b = min(b, 1.48 * med)
            else:
                b = max(b, 1.25 * min(a, b))
        else:
            b = min(max(b, 1.18 * min(a, b)), 1.25 * med)
    else:
        b = 0.0
    a = min(max(a, 0.0), MAX_LINE_EUR)
    b = min(max(b, 0.0), MAX_LINE_EUR)
    return {"index": idx, "charge_price": round(a, 2), "acceptance_limit": round(b, 2),
            "_note": f"{it.get('reason', '')} [super arms={list(sp)} med={med:.1f} sig={sigma:.2f} p_cov={p_cov:.2f}]",
            "_desc": desc, "_med": round(med, 2), "_p_ok": round(p_cov, 3)}


def _price_line(it, i):
    """(a, b) for one aggregated line, priced with its source's K multiplier and guards."""
    small_guard = RND_SMALL_B_MULT if it.get("_src") != "base" else 1.0
    it = _bias(it)
    idx = int(it.get("index", i))
    if A_MODE == "mult":
        ok = it.get("covered", True) and it.get("related", True)  # same zeroing as t_quantile
        med = max(_num(it.get("median"), 0.0) or 0.0, 0.0) if ok else 0.0
        b, a_raw = B_MULT * med, A_MULT * med
    else:
        b = t_quantile(it, B_Q_LARGE if (_num(it.get("median"), 0) or 0) >= LARGE_EUR else B_QUANTILE)
        a_raw = optimal_a(it) if A_MODE == "optimal" else t_quantile(it, A_QUANTILE)
    a = min(a_raw, b)  # never charge above own limit
    if b > 0 and small_guard > 1 and _num(it.get("median"), 0) < RND_SMALL_EUR:
        b = max(b, small_guard * a)  # small-line guard (C2F_RND): don't wrongly reject fair rivals
    if it.get("_mech"):
        a *= MECH_A_SHRINK  # t depends on policy mechanics we only approximate: stay further below it
    a_gate = it.get("p_ok") is not None and not (it.get("covered", True) and it.get("related", True))
    if a_gate and b == 0 and A_GATE <= _num(it.get("p_ok"), 0) < 2 / 3 and _num(it.get("median"), 0) > 0:
        # unsure whether the line is covered: b stays 0 (reject), but charging is a free option with
        # break-even P(covered) ~ 0.1, so price a as if covered, shrunk (see bench/ results)
        a = t_quantile({**it, "covered": True, "related": True, "p_ok": 1.0}, A_QUANTILE) * A_GATE_SHRINK
    a = a if math.isfinite(a) and a > 0 else 0.0
    b = b if math.isfinite(b) and b > 0 else 0.0
    a, b = min(a, MAX_LINE_EUR), min(b, MAX_LINE_EUR)  # a unit typo (1e9) must not become a submission
    a = min(a, b) if b > 0 else a
    return {"index": idx, "charge_price": round(a, 2), "acceptance_limit": round(b, 2),
            "_note": it.get("reason", ""), "_desc": it.get("description", ""),
            "_med": it.get("median"), "_p_ok": it.get("p_ok")}


def clean(subs):
    """Drop private keys; guarantee finite, non-negative numbers and unique positive indices (API returns 422 otherwise)."""
    out, seen = [], set()
    for s in subs:
        idx = int(s["index"])
        if idx < 1 or idx in seen:
            continue
        seen.add(idx)
        a, b = (_num(s.get(k), 0.0) or 0.0 for k in ("charge_price", "acceptance_limit"))
        out.append({"index": idx, "charge_price": max(a, 0.0), "acceptance_limit": max(b, 0.0)})
    return out


# --- orchestration -----------------------------------------------------------
def invoice_line_count(inv_text):
    """Count invoice rows: lines starting with the next expected index followed by a capitalised word
    (quantity cells like '2 pcs' / '0.2 m2' are skipped). Verified on cases 0-4 only; used as a warning."""
    import re
    k = 0
    for line in inv_text.split("ITEMS", 1)[-1].splitlines():
        if re.match(rf"^{k + 1} (?=[A-Z])", line):
            k += 1
    return k


def role_quotes(items, subs):
    from line_policy import quotes
    quantile = lambda it, q: t_quantile(_bias(it), q)
    if not any("_super" in item for item in items):
        return quotes(items, subs, quantile, MAX_LINE_EUR)
    # The top-level value in the mixed pipeline is just the first available arm.
    # The fitted rule specifically expects the primary model's item and base.
    by_index = {s["index"]: s for s in subs}
    if len(by_index) != len(subs) or len(by_index) != len(items) or {i["index"] for i in items} != by_index.keys():
        raise ValueError("unmatched mixed-provider invoice indices")
    projected, supported = [], []
    result = {i: (s["charge_price"], s["acceptance_limit"]) for i, s in by_index.items()}
    for item in items:
        arms = item.get("_super", {})
        idx = item["index"]
        if all(arms.get(k, {}).get("index") == idx for k in ("lu_i", "lu_b")):
            projected.append({**arms["lu_i"], "_base": {**arms["lu_b"], "_src": "base"}})
            supported.append(by_index[idx])
    result.update(quotes(projected, supported, quantile, MAX_LINE_EUR))
    return result


def provider_coverage(items):
    """Count returned model arms per line, including lines ultimately priced at zero."""
    counts = dict(lines=len(items), gemini=0, primary=0, both=0)
    for item in items:
        arms = item.get("_super", {})
        gemini = any(arms.get(k) for k in ("g4_i", "g4_b"))
        primary = any(arms.get(k) for k in ("lu_i", "lu_b"))
        counts["gemini"] += gemini
        counts["primary"] += primary
        counts["both"] += gemini and primary
    return counts


def specialist_base(item, sub):
    """Return the ordinary primary-provider base quote when that model arm actually returned."""
    base = item.get("_super", {}).get("lu_b")
    if base and base.get("index") == sub["index"]:
        source = _price_line({**base, "_src": "base"}, sub["index"])
        return source["charge_price"], source["acceptance_limit"], _num(source["_med"], 0)
    return sub.get("_scope_base")


def record_role_quotes(items, subs):
    """Stage both prices before final submit. Only clean(subs) goes to the game."""
    import hashlib
    from line_policy import VERSION
    if not (ENSEMBLE or SUPER_ENS) or SPLIT:
        return
    prices = role_quotes(items, subs)
    context = [VERSION, run_cfg(), PROMPT, PROMPT_BASE, CALIB_K, _DEVICE.pattern, _INSPECT.pattern,
               _INSPECT_NOT.pattern, _DISPOSAL.pattern, K_DISPOSAL, RND_SMALL_EUR, MAX_LINE_EUR,
               COVERED_FLOOR, A_GATE, A_GATE_SHRINK, A_MULT, B_MULT, MECH_A_SHRINK]
    if SUPER_ENS:
        context.extend(("named-primary-arms-v1", GEMINI_THINK))
    signature = hashlib.sha256(json.dumps(context, sort_keys=True).encode()).hexdigest()
    for sub in subs:
        sub["_role_shadow"] = prices[sub["index"]]
        sub["_role_context"] = signature


def stage_specialist(items, subs, case):
    """Record the incumbent and the two candidate quotes before optionally selecting the narrow policy."""
    from scoped_pricing import annotate
    for item, sub in zip(items, subs, strict=True):
        sub["_scope_base"] = specialist_base(item, sub)
    signature = [run_cfg(), PROMPT, PROMPT_BASE, CALIB_K, GEMINI_THINK if SUPER_ENS else None,
                 MAX_LINE_EUR, _DEVICE.pattern, _INSPECT.pattern, _INSPECT_NOT.pattern, _DISPOSAL.pattern,
                 K_DISPOSAL, RND_SMALL_EUR, COVERED_FLOOR, A_GATE, A_GATE_SHRINK, A_MULT, B_MULT, MECH_A_SHRINK]
    annotate(subs, case, signature, MAX_LINE_EUR)
    if SPECIALIST_MEDIAN:
        for sub in subs:
            if "_scope_quote" in sub:
                sub["charge_price"], sub["acceptance_limit"] = sub["_scope_quote"]


def analyse(root, on_first=None, deadline=47, final_inputs=None):
    case = load_case(root)
    cb = (lambda items: on_first(price_items(items))) if on_first else None
    items = ask_llm(case, cb, deadline)
    if final_inputs is not None:
        final_inputs.extend(items)
    subs = price_items(items)
    try:
        record_role_quotes(items, subs)
    except Exception as e:
        print(f"role shadow skipped: {e!r}")
    try:  # shadow logging must never be able to break a live submission
        from service_shadow import annotate
        annotate(subs, case["invoice"])
    except Exception as e:
        print(f"service_shadow skipped: {e!r}")
    try:
        stage_specialist(items, subs, case)
    except Exception as e:
        print(f"specialist pricing skipped: {e!r}")
    if subs:
        try:
            from hourly_review import review
            subs[0]["_hourly_review"] = review(case["invoice"], subs, MAX_LINE_EUR)
        except Exception as e:
            print(f"hourly shadow skipped: {e!r}")
    n = invoice_line_count(case["invoice"])
    got = sorted(s["index"] for s in subs)
    if n and got != list(range(1, n + 1)):
        print(f"!! line mismatch: invoice parser sees {n} lines, LLM returned indices {got}")
        for s in subs:
            s["_note"] = f"{s.get('_note', '')} [LINE-COUNT MISMATCH: parser {n}]"
    return subs


def log_run(game_id, subs, extra=""):
    LOG_DIR.mkdir(exist_ok=True)
    (LOG_DIR / f"game_{game_id}_{int(time.time())}.json").write_text(json.dumps(subs, indent=1))
    print(f"{'idx':>3} {'a':>9} {'b':>9} {'med':>9} {'p_ok':>5}  item")
    for s in subs:
        print(f"{s['index']:>3} {s['charge_price']:>9.2f} {s['acceptance_limit']:>9.2f} "
              f"{s.get('_med') or 0:>9} {s.get('_p_ok') or '':>5}  {s['_desc'][:50]} | {s['_note']}")
    if extra:
        print(extra)


GAME_LOG = Path(__file__).parent / "GAME_LOG.md"


def append_game_log(game_id, status, secs, subs=None, error=None, dry=False):
    """HARD RULE: every game attempt (success, dry run or failure) is appended to GAME_LOG.md."""
    new = not GAME_LOG.exists()
    with GAME_LOG.open("a") as f:
        if new:
            f.write("# Game log\n\nAppended automatically by `c2f.py` for every game attempt. "
                    "Do not delete entries.\n")
        ts = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        f.write(f"\n## Game {game_id}{' (dry run)' if dry else ''} - {ts}\n")
        f.write(f"- status: **{status}**, elapsed {secs:.1f}s, model `{MODEL}`, "
                f"A={A_MODE if A_MODE != 'quantile' else 'q%.2f' % A_QUANTILE}, B_Q={B_QUANTILE:.2f}"
                f"{', RND %s (K_OTHER %.2f, base K %.2f, small-b x%.2f)' % (RND_MODE, K_OTHER, K_OTHER_BASE, RND_SMALL_B_MULT) if RND else ''}"
                f"{', SUPER_ENS %s (%s)' % (int(SUPER_ENS), GEMINI_MODEL) if SUPER_ENS else ''}"
                f", calib k_a={CALIB_K[0]:.3f} k_b={CALIB_K[1]:.3f}\n")  # calib.py parses k_a/k_b back: keep the format
        if subs and "_provider_coverage" in subs[0]:
            f.write(f"- provider coverage: {json.dumps(subs[0]['_provider_coverage'])}\n")
        if subs and "_hourly_review" in subs[0]:
            from hourly_review import ALLOWED, BILLED
            records = subs[0]["_hourly_review"]
            f.write(f"- hourly review: {json.dumps(records)}\n")
            for version, field in ((ALLOWED, "calculated"), (BILLED, "billed")):
                limits = {i: row[field] for i, row in records.items() if row[field] != row["reference"]}
                f.write(f"- shadow limits: {version} {json.dumps(limits)}\n")
        if subs and "_draw_digest" in subs[0]:
            f.write(f"- pricing draw: {subs[0]['_draw_digest']}\n")
        if subs and all("_service_shadow_b" in s for s in subs):
            from service_shadow import VERSION, BASE_VERSION
            for version, field in [(VERSION, "_service_shadow_b"), (BASE_VERSION, "_specialist_base_b")]:
                if not all(field in s for s in subs):
                    continue
                changes = {s["index"]: s[field] for s in subs if s[field] != s["acceptance_limit"]}
                f.write(f"- shadow limits: {version} {json.dumps(changes)}\n")
        if subs and all("_scope_context" in s for s in subs):
            from scoped_pricing import VERSION
            changes = {s["index"]: {"quote": s["_scope_quote"], "base": s.get("_scope_base"), "reference": s["_scope_ref"],
                                     "combined": s.get("_scope_role_quote")} for s in subs if "_scope_quote" in s}
            f.write(f"- specialist shadow: {VERSION} {subs[0]['_scope_context']} {json.dumps(changes)}\n")
        if subs and all("_role_shadow" in s for s in subs):
            from line_policy import VERSION
            pairs = {s["index"]: s["_role_shadow"] for s in subs}
            f.write(f"- role shadow: {VERSION} {subs[0]['_role_context']} {json.dumps(pairs)}\n")
        if error:
            f.write(f"- error: `{error}`\n")
        if subs:
            f.write(f"- lines: {len(subs)}, sum a = {sum(s['charge_price'] for s in subs):.2f}, "
                    f"sum b = {sum(s['acceptance_limit'] for s in subs):.2f}\n\n")
            f.write("| idx | a | b | median | p_ok | item | reason |\n|---|---|---|---|---|---|---|\n")
            for s in subs:
                f.write(f"| {s['index']} | {s['charge_price']:.2f} | {s['acceptance_limit']:.2f} | "
                        f"{s.get('_med') or 0} | {s.get('_p_ok')} | {s['_desc'][:60]} | {s['_note']} |\n")


DECISIONS_MD = Path(__file__).parent / "DECISIONS.md"


def append_decisions(game_id, status, subs, dry=False):
    """HARD RULE: record the automatic decisions taken for every game in DECISIONS.md."""
    new = not DECISIONS_MD.exists()
    with DECISIONS_MD.open("a") as f:
        if new:
            f.write("# Decisions per game\n\nEvery decision taken for a game (settings, per-line pricing choices, "
                    "manual overrides, resubmits, code/model changes). Auto entries come from `c2f.py`; "
                    "add manual decisions under the game with who/why. Never delete entries.\n")
        ts = dt.datetime.now(dt.timezone.utc).strftime("%H:%M:%S UTC")
        f.write(f"\n## Game {game_id}{' (dry run)' if dry else ''} - auto decisions {ts}\n")
        f.write(f"- settings: model `{MODEL}` (split={int(SPLIT)}, classify `{CLASS_MODEL}`, price `{PRICE_MODEL}`, "
                f"mech_a_shrink {MECH_A_SHRINK}), effort `{REASONING_EFFORT}`, samples {N_SAMPLES}, "
                f"temp {SAMPLE_TEMP}, a=q{A_QUANTILE:.2f}, b=q{B_QUANTILE:.2f}, a_mode {A_MODE}, K_OTHER {K_OTHER}, "
                f"rnd={int(RND)}, calib k_a {CALIB_K[0]:.3f} k_b {CALIB_K[1]:.3f}"
                f"{f', super={GEMINI_MODEL} a=q{SUPER_A_Q:.2f} b=q{SUPER_B_Q:.2f}/{SUPER_B_Q_LARGE:.2f}' if SUPER_ENS else ''}"
                f"{'' if CALIB else ' (C2F_CALIB=0)'}, outcome: {status}\n")
        for s in subs or []:
            kind = ("zeroed (not covered/related or too uncertain)" if s["acceptance_limit"] == 0
                    else f"priced a={s['charge_price']:.2f} b={s['acceptance_limit']:.2f}")
            f.write(f"- line {s['index']} ({s['_desc'][:45]}): {kind}; model median {s.get('_med')}, "
                    f"p_ok {s.get('_p_ok')}\n")


def run_cfg():
    """Settings that change what the pipeline submits at k = 1. backtest.py stores it with every replay; calib.py only
    uses a replay as its reference when this matches exactly (a stale deployed.json must not bias the fit)."""
    return {"model": MODEL, "effort": REASONING_EFFORT, "a_q": A_QUANTILE, "b_q": B_QUANTILE, "split": SPLIT,
            "sigma_floor": SIGMA_FLOOR, "a_mode": A_MODE, "samples": N_SAMPLES, "b_q_large": B_Q_LARGE,
            "large_eur": LARGE_EUR, "rnd": RND, "rnd_mode": RND_MODE, "k_other": K_OTHER, "k_other_base": K_OTHER_BASE,
            "k_device": K_DEVICE, "k_inspect": K_INSPECT, "rnd_small_b_mult": RND_SMALL_B_MULT, "temp": SAMPLE_TEMP,
            **({"specialist_policy": "specialist-median-v1"} if SPECIALIST_MEDIAN else {}),
            "super_ens": SUPER_ENS, "gemini_model": GEMINI_MODEL, "super_a_q": SUPER_A_Q,
            "super_b_q": SUPER_B_Q, "super_b_q_large": SUPER_B_Q_LARGE, "super_cov_b": SUPER_COV_B}


def load_calib():
    """Set CALIB_K from calib.json for the current model; any problem means k = 1 (never blocks a game)."""
    global CALIB_K
    CALIB_K = (1.0, 1.0)
    if not CALIB:
        return
    try:
        import calib
        k_a, k_b, st = calib.load(MODEL)
        CALIB_K = (k_a, k_b)
        if st:
            print(f"calib: k_a {k_a:.3f} k_b {k_b:.3f} (n {st.get('n_a')}, games {st.get('games')}, {st.get('updated')})")
    except Exception as e:
        print(f"!! calib load failed, using k = 1: {e!r}")


def refresh_calib():
    """Refit calib.json from our own transactions (runs in a background thread between games)."""
    try:
        import calib
        st = calib.update(MODEL, run_cfg())
        print(f"calib refreshed: k_a {st['k_a']} k_b {st['k_b']} (n_a {st['n_a']}, through game {st['through_game']})")
    except Exception as e:
        print(f"!! calib refresh failed (previous calib.json kept): {e!r}")


def play(game_id, dry=False, start=None):
    t0 = time.time()
    load_calib()
    # anchor the LLM deadline to the game start (the minute began at start_time, not when we got here)
    age = (dt.datetime.now(dt.timezone.utc) - start).total_seconds() if start else 0.0
    deadline = max(12.0, min(47.0, 54.0 - max(age, 0.0)))
    subs = None
    try:
        key = get_key(game_id)
        with tempfile.TemporaryDirectory() as tmp:
            root = decrypt(find_case_zip(game_id), key, tmp)
            def fast(sb):  # phase 1: first sample finished -> submit immediately, final result overwrites
                if dry:
                    return
                r = submit(game_id, clean(sb))
                append_game_log(game_id, f"PHASE-1 fast submit {len(r)} lines (1 sample; overwritten by final)", time.time() - t0, sb)
                append_decisions(game_id, "phase-1 fast submit (1 sample)", sb)
            final_inputs = []
            subs = analyse(root, fast, deadline, final_inputs=final_inputs)
        log_run(game_id, subs)
        if dry:
            print(f"[dry] {time.time() - t0:.1f}s, not submitted")
            append_game_log(game_id, "dry run, not submitted", time.time() - t0, subs, dry=True)
            append_decisions(game_id, "dry run, not submitted", subs, dry=True)
            return
        res = submit(game_id, clean(subs))
        # Save model inputs only after the server accepted the final submission.
        if subs:
            try:
                if SUPER_ENS and not SPLIT:
                    subs[0]["_provider_coverage"] = provider_coverage(final_inputs)
                from backtest import archive_draw
                subs[0]["_draw_digest"] = archive_draw(LOG_DIR / "model-inputs", game_id, final_inputs, sys.modules[__name__])
            except Exception as e:
                print(f"draw archive skipped: {e!r}")
        print(f"submitted {len(res)} lines for game {game_id} in {time.time() - t0:.1f}s")
        append_game_log(game_id, f"submitted {len(res)} lines", time.time() - t0, subs)
        append_decisions(game_id, f"submitted {len(res)} lines", subs)
        if SUPER_ENS and start is not None and not dry and os.environ.get("C2F_LATE_RESUBMIT", "1") != "0":
            clean_payload = clean(subs)
            last_ok = None
            for target in (48.0, 54.0, 57.0, 58.3, 59.1, 59.55, 59.82):
                rem = target - (dt.datetime.now(dt.timezone.utc) - start).total_seconds()
                if 0.05 < rem < 50.0:
                    time.sleep(rem)
                age_now = (dt.datetime.now(dt.timezone.utc) - start).total_seconds()
                if age_now >= 59.95:
                    break
                try:
                    r_late = api("PUT", f"/api/games/{game_id}/submissions", json=clean_payload, timeout=1.8)
                    if r_late.status_code == 200:
                        last_ok = round(age_now, 2)
                    elif r_late.status_code == 403:
                        break
                except Exception as e:
                    print(f"late-guard pulse skipped at +{age_now:.2f}s: {e!r}")
            if last_ok is not None:
                with DECISIONS_MD.open("a") as f:
                    f.write(f"- late-guard final pulse accepted at +{last_ok:.2f}s\n")
    except Exception as e:
        append_game_log(game_id, "FAILED", time.time() - t0, subs, error=repr(e)[:300], dry=dry)
        append_decisions(game_id, f"FAILED: {repr(e)[:120]}", subs, dry=dry)
        raise


def played_games(log_text):
    """Games whose FINAL submission succeeded: a '## Game N - ' section containing '**submitted'. Failed attempts,
    dry runs and phase-1-only entries do not count, so a restart retries them while the window is open."""
    import re
    done = set()
    for m in re.finditer(r"^## Game (\d+) - .*?(?=^## Game |\Z)", log_text, re.M | re.S):
        if "**submitted" in m.group(0):
            done.add(int(m.group(1)))
    return done


def acquire_daemon_lock():
    """One daemon per machine (flock). Across machines (laptop + VM) you must still run only one: later
    submissions overwrite earlier ones, but two runners double the cost and can fight over a game."""
    import fcntl
    LOG_DIR.mkdir(exist_ok=True)
    f = open(LOG_DIR / "daemon.lock", "w")
    try:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        sys.exit("another c2f daemon is already running on this machine")
    return f


def maybe_refresh_calib(games, done, now, st):
    """After a game we played has finished, refit calib.json in a background thread. Never inside a game window
    (start-30s .. start+75s), at most once a minute, only when calib.json is behind the newest finished game."""
    import threading
    ages = {g["id"]: (now - dt.datetime.fromisoformat(g["start_time"].replace("Z", "+00:00"))).total_seconds()
            for g in games if g["id"] != 0}
    if any(-30 <= a < 75 for a in ages.values()):
        return
    finished = [gid for gid, a in ages.items() if a >= 75 and gid in done]
    if not finished or time.time() - st["t"] < 60 or (st["thread"] is not None and st["thread"].is_alive()):
        return
    import calib
    state = calib.load(MODEL)[2] or {}
    if max(finished) <= state.get("through_game", -1):
        return
    st["t"] = time.time()
    st["thread"] = threading.Thread(target=refresh_calib, daemon=True)
    st["thread"].start()


def run_daemon():
    # games already submitted (per GAME_LOG.md) are not replayed after a restart
    lock = acquire_daemon_lock()  # noqa: F841 (kept alive for the process lifetime)
    done = played_games(GAME_LOG.read_text() if GAME_LOG.exists() else "")
    print(f"already played: {sorted(done)}")
    print("daemon started; Ctrl-C to stop")
    calib_try = {"t": 0.0, "thread": None}
    while True:
        try:
            now = dt.datetime.now(dt.timezone.utc)
            games = list_games()
            for g in games:
                gid = g["id"]
                start = dt.datetime.fromisoformat(g["start_time"].replace("Z", "+00:00"))
                age = (now - start).total_seconds()
                if gid not in done and gid != 0 and 0 <= age < 55:
                    print(f"\n=== game {gid} (started {age:.0f}s ago) ===")
                    try:
                        play(gid, start=start)
                        done.add(gid)
                    except Exception as e:  # keep the daemon alive; retry while the window is open
                        print(f"!! game {gid} failed: {e!r}")
                        if (dt.datetime.now(dt.timezone.utc) - start).total_seconds() >= 50:
                            done.add(gid)
            if CALIB:
                maybe_refresh_calib(games, done, now, calib_try)
        except Exception as e:
            print(f"!! poll error: {e!r}")
        time.sleep(1)


def main():
    enable_live_v2()
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("run")
    g = sub.add_parser("game"); g.add_argument("id", type=int); g.add_argument("--dry", action="store_true")
    l = sub.add_parser("local"); l.add_argument("dir")
    args = ap.parse_args()
    if args.cmd == "run":
        run_daemon()
    elif args.cmd == "game":
        play(args.id, args.dry)
    else:
        log_run("local", analyse(args.dir))


if __name__ == "__main__":
    main()
