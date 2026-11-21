#!/usr/bin/env python3
"""Isolated backtest: replay the CURRENT working-tree pipeline on every unlocked case (keys in KEYS.md),
and score it against what the server revealed (bounds on t from alpha's own transactions).
Never submits, never writes GAME_LOG/DECISIONS, never calls the key endpoint.
Env overrides work as for c2f.py, e.g.  C2F_A_Q=0.15 .venv/bin/python backtest.py
  --save-deployed   store this run as the 'deployed' baseline (done by switch.py)
LLM output is cached (backtest/llm_cache.json) per (prompt, model, effort, samples, game), so
pricing-rule-only changes are free and repeatable."""
import hashlib, json, math, os, re, sys, tempfile, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import c2f

ROOT = Path(__file__).parent
BT = ROOT / "backtest"; BT.mkdir(exist_ok=True)
CACHE = BT / "llm_cache.json"
B = "https://c2f.public.quantco.cloud/leaderboard/api"
TEAM = "alpha"
INC_MULT = 13.0  # approx income per EUR of a fair charge: 7 active x 1 + 4 idle teams x 1.5
OVERRIDE = {1: {1: (2215.16, 2257.28, 2500.0), 2: (0, 0, 0)}}  # game 1 was resubmitted by hand


def get(p):
    return json.load(urllib.request.urlopen(B + p))


def live_submissions():
    """{game: {idx: (a, b, median)}} from the last real final submission in GAME_LOG.md."""
    out = {}
    for blk in re.split(r"\n(?=## Game )", (ROOT / "GAME_LOG.md").read_text()):
        m = re.match(r"## Game (\d+) - ", blk)
        lines = blk.split("\n")
        if not m or len(lines) < 2 or "dry run" in lines[0] or "PHASE-1" in lines[1] or "status: **submitted" not in lines[1]:
            continue
        rows = {}
        for l in lines:
            if re.match(r"\| \d+ \|", l):
                c = [x.strip() for x in l.strip("|").split("|")]
                rows[int(c[0])] = (float(c[1]), float(c[2]), float(c[3]))
        out[int(m.group(1))] = rows
    for g, d in OVERRIDE.items():
        out[g] = d
    return out


def truth(g, live):
    items, p = [], 1
    while True:
        d = get(f"/transactions?game_id={g}&team={TEAM}&page={p}")
        items += d["items"]
        if p >= d["total_pages"]:
            break
        p += 1
    res = {}
    for L, (a, b, med) in live.get(g, {}).items():
        lo, hi, bills = 0.0, math.inf, []
        for t in items:
            if t["line_item_index"] != L:
                continue
            if t["issuer"] == TEAM and not t["accepted"]:
                if t["amount"] > 0: lo = max(lo, a)
                else: hi = min(hi, a)
            elif t["reviewer"] == TEAM:
                if not t["accepted"] and t["amount"] > 0:
                    lo = max(lo, t["amount"] / 1.5); bills.append(t["amount"] / 1.5)
                elif t["accepted"] and t["amount"] > 0:
                    bills.append(t["amount"])
        res[L] = {"lo": lo, "hi": hi, "bills": bills}
    return res


def score(lines, tr):
    """lines {idx: (a, b)}; tr truth per idx. Returns dict of proxy metrics (lower-bound style)."""
    s = dict(safe_a=0.0, unk_a=0.0, over=0, unk=0, zero_fp=0, pen=0.0, fraud_acc=0.0, n=0)
    for L, t in tr.items():
        a, b = lines.get(L, (0.0, 0.0))
        zero_line = t["lo"] == 0 and t["hi"] == math.inf and not any(x <= 0 for x in t["bills"]) and all(
            False for _ in [])  # placeholder, refined below
        known_zero = t["lo"] == 0 and t["hi"] == math.inf  # nobody ever proved a fair bill
        if known_zero and a > 0:
            s["zero_fp"] += 1
        elif a > 0:
            s["n"] += 1
            if a <= t["lo"]: s["safe_a"] += a
            elif a >= t["hi"]: s["over"] += 1
            else: s["unk"] += 1; s["unk_a"] += a
        for x in t["bills"]:
            if x <= t["lo"] and x > b: s["pen"] += 0.5 * x          # known-fair bill we would reject
            if x >= t["hi"] and x <= b: s["fraud_acc"] += x          # known-fraud bill we would pay
    s["low"] = INC_MULT * s["safe_a"] - s["pen"] - s["fraud_acc"]
    s["mid"] = s["low"] + 0.5 * INC_MULT * s["unk_a"]
    return s


def replay(g, keys):
    zp = c2f.find_case_zip(g)
    with tempfile.TemporaryDirectory() as tmp:
        root = c2f.decrypt(zp, keys[g], tmp)
        case = c2f.load_case(root)
        sig = f"{c2f.PROMPT}|{getattr(c2f,"CLASSIFY_PROMPT","")}|{getattr(c2f,"PRICE_PROMPT","")}|{getattr(c2f,"SPLIT","")}|{getattr(c2f,"CLASS_MODEL","")}|{getattr(c2f,"PRICE_MODEL","")}|{c2f.MODEL}|{c2f.REASONING_EFFORT}|{c2f.N_SAMPLES}|{c2f.SAMPLE_TEMP}|{g}{getattr(c2f,'ENSEMBLE_SIG','')}" + (f"|{getattr(c2f,"MODELS",[])}|v2" if getattr(c2f,"MODELS",[]) else "")
        ck = hashlib.sha256(sig.encode()).hexdigest()
        cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
        if ck not in cache:
            cache[ck] = c2f.ask_llm(case)
            cache.update(json.loads(CACHE.read_text()) if CACHE.exists() else {}) if False else None
            old = json.loads(CACHE.read_text()) if CACHE.exists() else {}
            old[ck] = cache[ck]; CACHE.write_text(json.dumps(old))
        items = cache[ck]
    return {s["index"]: (s["charge_price"], s["acceptance_limit"]) for s in c2f.price_items(items)}


def main():
    keys = {}
    for l in (ROOT / "KEYS.md").read_text().splitlines():
        c = [x.strip().strip("`") for x in l.strip("|").split("|")]
        if len(c) >= 2 and c[0].isdigit(): keys[int(c[0])] = c[1]
    live = live_submissions()
    done = {x["id"] for x in get("/games?completed_only=true&page_size=1000")["items"]}
    games = sorted(g for g in live if g in done and g in keys and g != 0)
    with ThreadPoolExecutor(4) as ex:
        trs = dict(zip(games, ex.map(lambda g: truth(g, live), games)))
        reps = dict(zip(games, ex.map(lambda g: replay(g, keys), games)))
    tot = {"actual": {}, "replay": {}}
    for name, getl in (("actual", lambda g: {L: (v[0], v[1]) for L, v in live[g].items()}), ("replay", lambda g: reps[g])):
        agg = None
        for g in games:
            s = score(getl(g), trs[g])
            agg = s if agg is None else {k: agg[k] + s[k] for k in s}
        tot[name] = agg
    res = {"games": games, "cfg": {"model": c2f.MODEL, "effort": c2f.REASONING_EFFORT, "a_q": c2f.A_QUANTILE,
           "b_q": c2f.B_QUANTILE, "split": getattr(c2f,"SPLIT",None), "sigma_floor": c2f.SIGMA_FLOOR, "a_mode": c2f.A_MODE, "samples": c2f.N_SAMPLES},
           "actual": tot["actual"], "replay": tot["replay"], "lines": {g: reps[g] for g in games}}
    dep = BT / "deployed.json"
    if "--save-deployed" in sys.argv:
        dep.write_text(json.dumps(res, indent=1)); print("saved as deployed baseline")
    (BT / "last.json").write_text(json.dumps(res, indent=1))
    f = lambda s: (f"proxy low {s['low']:+.0f} / mid {s['mid']:+.0f} EUR | overshoots {s['over']}/{s['n']} "
                   f"unknown {s['unk']} | zero-line false-pos {s['zero_fp']} | wrongful-reject pen {s['pen']:.0f} | fraud-accept {s['fraud_acc']:.0f}")
    print(f"BACKTEST on games {games} (n priced lines {res['replay']['n']}; cfg {res['cfg']})")
    print("live actual   :", f(res["actual"]))
    print("this candidate:", f(res["replay"]))
    if dep.exists():
        d = json.loads(dep.read_text())
        if d["games"] == games:
            print("deployed replay:", f(d["replay"]))
            gain = res["replay"]["mid"] - d["replay"]["mid"]
            worse = res["replay"]["over"] > d["replay"]["over"] or res["replay"]["zero_fp"] > d["replay"]["zero_fp"]
            ok = gain > 0.05 * abs(d["replay"]["mid"]) and not worse
            print(f"TLDR: candidate vs deployed mid {gain:+.0f} EUR proxy; verdict: {'WORTH SWITCHING' if ok else 'NOT worth switching'}"
                  f"{' (more overshoots/zero-line FPs)' if worse else ''}. Tiny sample: indicative only.")
        else:
            print("deployed baseline covers different games; re-run with --save-deployed on the deployed code first")
    else:
        print("no deployed baseline yet (run with --save-deployed on the deployed code)")


if __name__ == "__main__":
    main()
