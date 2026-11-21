"""Claim to Fame bot: watch for rounds, decrypt the case, price every line, submit.

Usage:
  python bot.py run                    # loop forever, play every scheduled round
  python bot.py test                   # full flow against permanent test game 0
  python bot.py offline <case.zip> <key>   # analyse a case locally, print prices, no submit
  python bot.py offline <folder>           # same, for an already extracted case folder

Environment:
  TEAM_API_KEY      team key from the QuantCo platform (required for run/test)
  OPENAI_API_KEY    (or OPENAI_KEY) for the LLM
  CASES_DIR         folder with case_XXX.zip files from Drive (default ./cases)
  MODEL_MAIN        default gpt-4.1
  MODEL_FAST        default gpt-4.1-mini  (submitted first, overwritten by MODEL_MAIN)
  HONEST            1 (default): charge 0 on lines we think are invalid. 0: charge anyway.
"""

from __future__ import annotations

import base64
import concurrent.futures as cf
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path

import requests

from pricing import LineBelief, price_line

ROOT = Path(__file__).resolve().parent
BASE_URL = os.environ.get("BASE_URL", "https://c2f.public.quantco.cloud").rstrip("/")
CASES_DIR = Path(os.environ.get("CASES_DIR", ROOT / "cases"))
RUNS_DIR = ROOT / "runs"
MODEL_MAIN = os.environ.get("MODEL_MAIN", "gpt-4.1")
MODEL_FAST = os.environ.get("MODEL_FAST", "gpt-4.1-mini")
HONEST = os.environ.get("HONEST", "1") != "0"
ROUND_SECONDS = 60
SAFETY_MARGIN = 4  # stop trying to submit this many seconds before the deadline
LLM_TIMEOUT = 45
MAX_IMAGES = 6
MAX_IMAGE_SIDE = 1400


def log(msg: str) -> None:
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}", flush=True)


# --------------------------------------------------------------------------- API


def api_headers() -> dict:
    key = os.environ.get("TEAM_API_KEY", "").strip()
    if not key:
        sys.exit("Set TEAM_API_KEY first.")
    return {"X-API-Key": key}


def list_games() -> list[dict]:
    r = requests.get(f"{BASE_URL}/api/games/list", headers=api_headers(), timeout=10)
    r.raise_for_status()
    return r.json()


def fetch_key(game_id, deadline: float) -> str | None:
    while time.time() < deadline:
        try:
            r = requests.get(f"{BASE_URL}/api/games/{game_id}/key", headers=api_headers(), timeout=5)
            if r.status_code == 200:
                return r.json()["decryption_key"]
            log(f"key not ready ({r.status_code}): {r.text[:120]}")
        except requests.RequestException as e:
            log(f"key request failed: {e}")
        time.sleep(0.5)
    return None


_submit_lock = threading.Lock()


def submit(game_id, prices: list[dict]) -> bool:
    with _submit_lock:
        try:
            r = requests.put(
                f"{BASE_URL}/api/games/{game_id}/submissions",
                headers=api_headers(),
                json=prices,
                timeout=10,
            )
        except requests.RequestException as e:
            log(f"SUBMIT FAILED for game {game_id}: {e}")
            return False
        if r.status_code != 200:
            log(f"SUBMIT REJECTED for game {game_id}: {r.status_code} {r.text[:300]}")
            return False
        log(f"submitted {len(prices)} line(s) for game {game_id}")
        return True


def parse_time(s: str) -> float:
    dt = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.timestamp()


# --------------------------------------------------------------------- case files


def find_case_zip(game: dict) -> Path | None:
    """Map a game to its zip. Uses any case-like field the API gives, else case_<id>.zip."""
    names = []
    for k, v in game.items():
        if isinstance(v, str) and ("case" in k.lower() or "file" in k.lower() or v.endswith(".zip")):
            names.append(Path(v).name if v.endswith(".zip") else v)
        if isinstance(v, int) and "case" in k.lower():
            names.append(f"case_{v:03d}.zip")
    try:
        names.append(f"case_{int(game['id']):03d}.zip")
    except (KeyError, ValueError, TypeError):
        pass
    for n in names:
        for cand in (CASES_DIR / n, CASES_DIR / f"{n}.zip"):
            if cand.is_file():
                return cand
        hits = list(CASES_DIR.rglob(n if n.endswith(".zip") else f"{n}*.zip"))
        if hits:
            return hits[0]
    return None


def seven_zip() -> str | None:
    exe = shutil.which("7z") or shutil.which("7za")
    if exe:
        return exe
    for p in (r"C:\Program Files\7-Zip\7z.exe", r"C:\Program Files (x86)\7-Zip\7z.exe"):
        if Path(p).is_file():
            return p
    return None


def decrypt(zip_path: Path, key: str, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    if not seven_zip():
        import pyzipper  # pip install pyzipper; handles AES-encrypted zips without 7-Zip

        with pyzipper.AESZipFile(zip_path) as zf:
            zf.setpassword(key.encode())
            zf.extractall(out_dir)
        return out_dir
    res = subprocess.run(
        [seven_zip(), "x", str(zip_path), f"-p{key}", f"-o{out_dir}", "-y"],
        capture_output=True,
        text=True,
        timeout=30,
    )
    if res.returncode != 0:
        raise RuntimeError(f"7z failed: {res.stdout[-400:]} {res.stderr[-400:]}")
    return out_dir


def _read_text(p: Path) -> str:
    for enc in ("utf-8", "cp1252", "latin-1"):
        try:
            return p.read_text(encoding=enc)
        except UnicodeDecodeError:
            continue
    return p.read_text(errors="replace")


def _image_data_url(p: Path) -> str | None:
    try:
        from PIL import Image

        im = Image.open(p)
        im = im.convert("RGB")
        im.thumbnail((MAX_IMAGE_SIDE, MAX_IMAGE_SIDE))
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=82)
        data = buf.getvalue()
        mime = "image/jpeg"
    except Exception:
        data = p.read_bytes()
        if len(data) > 8_000_000:
            return None
        mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(data).decode()}"


def load_case(folder: Path) -> dict:
    files = [p for p in folder.rglob("*") if p.is_file() and "__MACOSX" not in p.parts]
    case = {"policy": "", "description": "", "invoice_text": "", "invoice_pdfs": [], "images": [], "other": ""}
    for p in sorted(files):
        name, suf = p.name.lower(), p.suffix.lower()
        if suf == ".txt" and "polic" in name:
            case["policy"] += _read_text(p)
        elif suf == ".txt" and ("descr" in name or "damage" in name or "schaden" in name):
            case["description"] += _read_text(p)
        elif suf == ".txt" and "invoice" in name:
            case["invoice_text"] += _read_text(p)
        elif suf == ".txt" or suf == ".md":
            case["other"] += f"\n--- {p.name} ---\n{_read_text(p)}"
        elif suf == ".pdf":
            case["invoice_pdfs"].append(p)
            try:
                from pypdf import PdfReader

                case["invoice_text"] += "\n".join(pg.extract_text() or "" for pg in PdfReader(str(p)).pages)
            except Exception as e:
                log(f"pdf text extraction failed for {p.name}: {e}")
        elif suf in (".png", ".jpg", ".jpeg", ".webp"):
            case["images"].append(p)
    return case


# --------------------------------------------------------------------------- LLM

SYSTEM = """You are a senior German property and motor insurance claims adjuster (Schadenregulierer).
For every line item on a tradesperson's invoice you decide:
1. covered: is this item insured under the policy text? Read exclusions, sub-limits and deductibles carefully.
   Excluded or uninsured items have fair value 0.
2. related: is the item plausibly needed to repair THIS reported damage (location, cause, extent, photos)?
   Unrelated work (e.g. kitchen cabinets for a bathroom pipe burst) has fair value 0.
3. reasonable price: the maximum gross line total (quantity x unit price incl. VAT) a claims expert in
   Germany would still accept today for this exact quantity and unit. Use realistic German 2025/2026
   tradesperson rates (labour typically 50-90 EUR/h net, call-out fees, material at retail-ish prices).

Give honest probabilities; do not be overconfident. If the invoice states quantities, use them exactly.
Prices you output are NET UNIT prices in EUR (we multiply by quantity and VAT ourselves).
unit_net_low / unit_net_mid / unit_net_high are your 10th / 50th / 90th percentile for the maximum
acceptable net unit price. Index lines 1..N in the order they appear on the invoice (use the invoice's
position number if it starts at 1 and is consecutive)."""

SCHEMA = {
    "name": "claim_assessment",
    "strict": True,
    "schema": {
        "type": "object",
        "additionalProperties": False,
        "required": ["case_summary", "vat_rate", "lines"],
        "properties": {
            "case_summary": {"type": "string"},
            "vat_rate": {"type": "number", "description": "e.g. 0.19"},
            "lines": {
                "type": "array",
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "required": [
                        "index",
                        "description",
                        "quantity",
                        "unit",
                        "reasoning",
                        "covered_prob",
                        "related_prob",
                        "unit_net_low",
                        "unit_net_mid",
                        "unit_net_high",
                    ],
                    "properties": {
                        "index": {"type": "integer"},
                        "description": {"type": "string"},
                        "quantity": {"type": "number"},
                        "unit": {"type": "string"},
                        "reasoning": {"type": "string", "description": "one or two short sentences"},
                        "covered_prob": {"type": "number"},
                        "related_prob": {"type": "number"},
                        "unit_net_low": {"type": "number"},
                        "unit_net_mid": {"type": "number"},
                        "unit_net_high": {"type": "number"},
                    },
                },
            },
        },
    },
}


def build_messages(case: dict) -> list[dict]:
    text = (
        f"POLICY:\n{case['policy'].strip() or '(none)'}\n\n"
        f"DAMAGE DESCRIPTION:\n{case['description'].strip() or '(none)'}\n\n"
        f"INVOICE (extracted text):\n{case['invoice_text'].strip() or '(no text layer, see attached PDF)'}\n"
    )
    if case["other"].strip():
        text += f"\nOTHER FILES:\n{case['other'].strip()}\n"
    content: list[dict] = [{"type": "text", "text": text}]
    if len(case["invoice_text"].strip()) < 80:
        for pdf in case["invoice_pdfs"][:2]:
            content.append(
                {
                    "type": "file",
                    "file": {
                        "filename": pdf.name,
                        "file_data": "data:application/pdf;base64," + base64.b64encode(pdf.read_bytes()).decode(),
                    },
                }
            )
    for img in case["images"][:MAX_IMAGES]:
        url = _image_data_url(img)
        if url:
            content.append({"type": "text", "text": f"Photo: {img.name}"})
            content.append({"type": "image_url", "image_url": {"url": url, "detail": "low"}})
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": content}]


_client = None


def llm_client():
    global _client
    if _client is None:
        from openai import OpenAI

        key = os.environ.get("OPENAI_API_KEY") or os.environ.get("OPENAI_KEY")
        if not key:
            sys.exit("Set OPENAI_API_KEY (or OPENAI_KEY).")
        _client = OpenAI(api_key=key, timeout=LLM_TIMEOUT, max_retries=1)
    return _client


def assess(case: dict, model: str) -> dict:
    t0 = time.time()
    resp = llm_client().chat.completions.create(
        model=model,
        messages=build_messages(case),
        response_format={"type": "json_schema", "json_schema": SCHEMA},
        temperature=0.2,
    )
    out = json.loads(resp.choices[0].message.content)
    log(f"{model}: {len(out['lines'])} line(s) in {time.time() - t0:.1f}s")
    return out


def to_prices(assessment: dict) -> tuple[list[dict], list[dict]]:
    vat = assessment.get("vat_rate") or 0.19
    if vat > 1:  # model answered 19 instead of 0.19
        vat /= 100
    if not 0 <= vat <= 0.3:
        vat = 0.19
    prices, table = [], []
    for i, ln in enumerate(assessment["lines"], start=1):
        idx = ln.get("index") or i
        qty = max(float(ln["quantity"] or 1), 0.0) or 1.0
        g = qty * (1 + vat)
        lo, mid, hi = (max(0.0, float(ln[k])) * g for k in ("unit_net_low", "unit_net_mid", "unit_net_high"))
        lo, mid, hi = sorted((lo, mid, hi))
        p_valid = max(0.0, min(1.0, float(ln["covered_prob"]))) * max(0.0, min(1.0, float(ln["related_prob"])))
        lp = price_line(LineBelief(idx, mid, lo, hi, p_valid), honest=HONEST)
        prices.append({"index": lp.index, "charge_price": lp.charge_price, "acceptance_limit": lp.acceptance_limit})
        table.append({**ln, "gross_mid": round(mid, 2), "p_valid": round(p_valid, 3), **prices[-1]})
    # de-duplicate indices (keep first), the API matches by index
    seen, uniq = set(), []
    for p in prices:
        if p["index"] not in seen:
            seen.add(p["index"])
            uniq.append(p)
    return uniq, table


def print_table(table: list[dict]) -> None:
    print(f"{'#':>3} {'p_valid':>7} {'fair~':>10} {'charge a':>10} {'accept b':>10}  item")
    for r in table:
        print(
            f"{r['index']:>3} {r['p_valid']:>7.2f} {r['gross_mid']:>10.2f} {r['charge_price']:>10.2f} "
            f"{r['acceptance_limit']:>10.2f}  {r['description'][:60]}"
        )


# ------------------------------------------------------------------------ rounds


def analyse_and_submit(game_id, case: dict, deadline: float, run_dir: Path, do_submit: bool = True) -> None:
    """Run fast and main model in parallel; submit whichever finishes, main last wins."""
    done_main = threading.Event()

    def worker(model: str, is_main: bool):
        try:
            a = assess(case, model)
        except Exception as e:
            log(f"{model} failed: {e}")
            return
        prices, table = to_prices(a)
        (run_dir / f"assessment_{model}.json").write_text(json.dumps({"assessment": a, "table": table}, indent=2))
        if not is_main and done_main.is_set():
            return  # main already submitted, do not overwrite it with the fast model
        if time.time() > deadline - SAFETY_MARGIN:
            log(f"{model} too late for the deadline, not submitting")
            return
        print_table(table)
        if do_submit and submit(game_id, prices):
            (run_dir / f"submitted_{model}.json").write_text(json.dumps(prices, indent=2))
        if is_main:
            done_main.set()

    models = [(MODEL_MAIN, True)] + ([(MODEL_FAST, False)] if MODEL_FAST and MODEL_FAST != MODEL_MAIN else [])
    with cf.ThreadPoolExecutor(len(models)) as ex:
        futs = [ex.submit(worker, m, main) for m, main in models]
        cf.wait(futs, timeout=max(1, deadline - time.time()))


def play_game(game: dict, do_submit: bool = True) -> None:
    gid = game["id"]
    start = parse_time(game["start_time"]) if game.get("start_time") else time.time()
    deadline = max(start, time.time()) + ROUND_SECONDS if gid == 0 else start + ROUND_SECONDS
    run_dir = RUNS_DIR / f"game_{gid}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "game.json").write_text(json.dumps(game, indent=2))
    log(f"=== game {gid} === {json.dumps(game)}")

    zip_path = find_case_zip(game)
    if not zip_path:
        log(f"!!! no case zip for game {gid} in {CASES_DIR}. Download the Cases folder from Drive.")
        return
    key = fetch_key(gid, deadline - 10)
    if not key:
        log(f"!!! no key for game {gid} before the deadline")
        return
    (run_dir / "key.txt").write_text(key)
    folder = decrypt(zip_path, key, run_dir / "case")
    case = load_case(folder)
    log(
        f"case {zip_path.name}: policy {len(case['policy'])}c, description {len(case['description'])}c, "
        f"invoice {len(case['invoice_text'])}c, {len(case['images'])} image(s), {time.time() - start:.1f}s after start"
    )
    analyse_and_submit(gid, case, deadline, run_dir, do_submit)


def run_loop() -> None:
    log(f"watching {BASE_URL}, cases in {CASES_DIR}, models {MODEL_MAIN} + {MODEL_FAST}, honest={HONEST}")
    played: set = set()
    while True:
        try:
            games = list_games()
        except Exception as e:
            log(f"list failed: {e}")
            time.sleep(5)
            continue
        now = time.time()
        upcoming = []
        for g in games:
            if g.get("id") == 0 or g.get("id") in played or not g.get("start_time"):
                continue
            try:
                st = parse_time(g["start_time"])
            except ValueError:
                continue
            if st + ROUND_SECONDS - 10 > now:  # still playable
                upcoming.append((st, g))
        if not upcoming:
            time.sleep(10)
            continue
        st, g = min(upcoming, key=lambda x: x[0])
        wait = st - time.time()
        if wait > 30:
            log(f"next: game {g['id']} in {wait / 60:.1f} min")
            time.sleep(min(wait - 20, 60))
            continue
        if wait > 0:
            time.sleep(max(0, wait - 0.3))
        played.add(g["id"])
        try:
            play_game(g)
        except Exception:
            log("round crashed:\n" + traceback.format_exc())


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else "run"
    if cmd == "run":
        run_loop()
    elif cmd == "test":
        games = list_games()
        log(f"games: {json.dumps(games)[:800]}")
        g0 = next((g for g in games if g.get("id") == 0), {"id": 0})
        play_game(g0)
    elif cmd == "offline":
        src = Path(sys.argv[2])
        run_dir = RUNS_DIR / f"offline_{src.stem}_{datetime.now().strftime('%H%M%S')}"
        run_dir.mkdir(parents=True, exist_ok=True)
        folder = decrypt(src, sys.argv[3], run_dir / "case") if src.suffix == ".zip" else src
        case = load_case(folder)
        analyse_and_submit(None, case, time.time() + 120, run_dir, do_submit=False)
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
