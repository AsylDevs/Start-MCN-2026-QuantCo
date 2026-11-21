#!/usr/bin/env python3
"""Isolated backtest: replay the CURRENT working-tree pipeline on every unlocked case (keys in KEYS.md),
and score it against what the server revealed (bounds on t from alpha's own transactions).
Never submits, never writes GAME_LOG/DECISIONS, never calls the key endpoint.
Env overrides work as for c2f.py, e.g.  C2F_A_Q=0.15 .venv/bin/python backtest.py
  --cache-only      require matching model outputs already on disk
  C2F_SPECIALIST_MEDIAN=1   replay the optional specialist policy with the released case documents
  --save-deployed   store this run as the 'deployed' baseline (done by switch.py)
LLM output is cached (backtest/llm_cache.json) per (prompt, model, effort, samples, game), so
pricing-rule-only changes are free and repeatable."""
import hashlib, json, math, os, re, sys, tempfile, threading, urllib.request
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


# The VM runner publishes GAME_LOG.md / DECISIONS.md / KEYS.md to this separate private repo after every game
# (deploy/azure/c2f-publish-logs.sh). Override with C2F_VM_LOGS="<git url or remote> <branch>"; C2F_NO_VM_LOGS=1 = off.
VM_LOGS = os.environ.get("C2F_VM_LOGS", "https://github.com/Larsters/Start-MCN-2026-QuantCo-vm-logs.git main")
VM_REF = "refs/c2f/vm-logs"
_VM_CACHE = {}


def vm_file(name):
    """Text of `name` in the VM logs repo ('' if unreachable or missing). Fetches once per process into a private ref
    (best effort: offline or no access falls back to the last fetched copy), so evaluations include the games the VM
    played that never reached main."""
    import subprocess
    if not _VM_CACHE.get("_fetched"):
        _VM_CACHE["_fetched"] = True
        src, _, branch = VM_LOGS.partition(" ")
        try:
            r = subprocess.run(["git", "-C", str(ROOT), "fetch", "-q", src, f"+{branch or 'main'}:{VM_REF}"],
                               capture_output=True, text=True, timeout=30)
            if r.returncode != 0:
                print(f"WARNING: could not fetch VM logs ({src}): {r.stderr.strip()[:160]}; using the last fetched copy")
        except Exception as e:
            print(f"WARNING: could not fetch VM logs ({e!r}); using the last fetched copy")
    if name not in _VM_CACHE:
        r = subprocess.run(["git", "-C", str(ROOT), "show", f"{VM_REF}:{name}"], capture_output=True, text=True)
        _VM_CACHE[name] = r.stdout if r.returncode == 0 else ""
    return _VM_CACHE[name]


def game_log_text():
    """GAME_LOG.md from the repo, then the VM's copy: for a game in both, the VM's (later) final submission wins."""
    return (ROOT / "GAME_LOG.md").read_text() + "\n" + ("" if os.environ.get("C2F_NO_VM_LOGS") else vm_file("GAME_LOG.md"))


def read_keys():
    keys = {}
    vm = "" if os.environ.get("C2F_NO_VM_LOGS") else vm_file("KEYS.md")
    for l in ((ROOT / "KEYS.md").read_text() + "\n" + vm).splitlines():
        c = [x.strip().strip("`") for x in l.strip("|").split("|")]
        if len(c) >= 2 and c[0].isdigit(): keys.setdefault(int(c[0]), c[1])
    return keys


def coverage_warning(live, done):
    """Completed games with no line-level submission in the logs: evaluations silently skip them."""
    missing = sorted(g for g in done if g != 0 and g not in live)
    if missing:
        print(f"WARNING: {len(missing)} completed game(s) have no line-level submission in GAME_LOG.md or "
              f"the VM logs repo: {missing}. Results below do NOT include them (publish the VM logs).")
    return missing


def final_log_blocks(log_text):
    """Yield successful final submission sections in log precedence order."""
    for blk in re.split(r"\n(?=## Game )", log_text):
        m = re.match(r"## Game (\d+) - ", blk)
        lines = blk.splitlines()
        if m and len(lines) >= 2 and "status: **submitted" in lines[1]:
            yield int(m[1]), lines


def live_submissions(log_text=None):
    """{game: {idx: (a, b, median)}} from the last final submission (+ manual overrides)."""
    out = {}
    for game, lines in final_log_blocks(game_log_text() if log_text is None else log_text):
        rows = {}
        for l in lines:
            if re.match(r"\| \d+ \|", l):
                c = [x.strip() for x in l.strip("|").split("|")]
                rows[int(c[0])] = (float(c[1]), float(c[2]), float(c[3]))
        out[game] = rows
    for g, d in OVERRIDE.items():
        out[g] = d
    return out


def truth(g, live, items=None):
    if items is None:
        import calib
        items = calib.transactions(g)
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


def cache_key(game, pipeline=c2f):
    """Historical ensemble cache format, shared by replay and paired prompt comparisons."""
    fields = ("PROMPT", "CLASSIFY_PROMPT", "PRICE_PROMPT", "SPLIT", "CLASS_MODEL", "PRICE_MODEL",
              "MODEL", "REASONING_EFFORT", "N_SAMPLES", "SAMPLE_TEMP")
    parts = [str(getattr(pipeline, field, "")) for field in fields]
    parts.append(f"{game}{getattr(pipeline, 'ENSEMBLE_SIG', '')}")
    if getattr(pipeline, "SUPER_ENS", False) and not pipeline.SPLIT:
        parts.extend(("super-v1", pipeline.GEMINI_MODEL, str(pipeline.GEMINI_THINK), pipeline.PROMPT_BASE))
    sig = "|".join(parts)
    if getattr(pipeline, "MODELS", []):
        sig += f"|{pipeline.MODELS}|v2"
    return hashlib.sha256(sig.encode()).hexdigest()


def archive_draw(folder, game, items, pipeline=c2f):
    """Save the exact aggregate returned in play, keyed identically to an offline replay."""
    payload = json.dumps({cache_key(game, pipeline): items}, sort_keys=True, separators=(",", ":")).encode()
    digest = hashlib.sha256(payload).hexdigest()
    folder.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=folder, delete=False) as tmp:
        tmp.write(payload)
        staged = Path(tmp.name)
    os.replace(staged, folder / f"{digest}.json")
    return digest


def samples_match_mode(items, super_ensemble):
    """A mixed-provider benchmark requires a response from both providers on every line."""
    if not items or any(not isinstance(row, dict) for row in items):
        return False
    if not super_ensemble:
        return all("_super" not in row for row in items)
    for row in items:
        arms = row.get("_super")
        if not isinstance(arms, dict) or row.get("index") is None:
            return False
        present = {k for k, v in arms.items() if isinstance(v, dict) and v.get("index") == row["index"]}
        if set(arms) != present or not (present & {"g4_i", "g4_b"} and present & {"lu_i", "lu_b"}):
            return False
    return True


def comparison_config(config):
    """Pre-Gemini artifacts describe the same pipeline as an explicitly disabled Gemini branch."""
    if config.get("super_ens"):
        return config
    return {k: v for k, v in config.items() if not k.startswith("super_") and k != "gemini_model"}


_CACHE_LOCK = threading.Lock()


def store_draw(key, items):
    # Re-read under a short lock. Model calls run outside it. Replacing the
    # file atomically also lets other workers read while the next game finishes.
    with _CACHE_LOCK, CACHE.with_suffix(".lock").open("a+b") as lock:
        if os.name == "nt":
            import msvcrt
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        current = json.loads(CACHE.read_text()) if CACHE.exists() else {}
        if samples_match_mode(current.get(key), bool(items[0].get("_super"))):
            return current[key]
        current[key] = items
        with tempfile.NamedTemporaryFile(mode="w", dir=CACHE.parent, delete=False) as tmp:
            json.dump(current, tmp)
            staged = Path(tmp.name)
        os.replace(staged, CACHE)
        return items


def replay(g, keys):
    key = cache_key(g)
    mixed = c2f.SUPER_ENS and not c2f.SPLIT
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    items = cache.get(key)
    case = None
    if not samples_match_mode(items, mixed):
        if "--cache-only" in sys.argv:
            raise ValueError(f"game {g}: matching cached draw unavailable")
        with tempfile.TemporaryDirectory() as tmp:
            root = c2f.decrypt(c2f.find_case_zip(g), keys[g], tmp)
            case = c2f.load_case(root)
            items = c2f.ask_llm(case)
        if not samples_match_mode(items, mixed):
            raise ValueError(f"game {g}: incomplete provider draw")
        items = store_draw(key, items)
    subs = c2f.price_items(items)
    if c2f.SPECIALIST_MEDIAN:
        if case is None:
            with tempfile.TemporaryDirectory() as tmp:
                root = c2f.decrypt(c2f.find_case_zip(g), keys[g], tmp)
                case = c2f.load_case(root)
        c2f.stage_specialist(items, subs, case)
    return {s["index"]: (s["charge_price"], s["acceptance_limit"]) for s in subs}


def main():
    keys = read_keys()
    live = live_submissions()
    done = {x["id"] for x in get("/games?completed_only=true&page_size=1000")["items"]}
    coverage_warning(live, done)
    games = sorted(g for g in live if g in done and g in keys and g != 0)
    nozip = [g for g in games if not any((c2f.CASES_DIR / n).exists() for n in (f"case_{g:03d}.zip", f"case_{g}.zip"))]
    if nozip:
        print(f"WARNING: no case zip for games {nozip} in {c2f.CASES_DIR}; skipped")
        games = [g for g in games if g not in nozip]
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
    res = {"games": games, "cfg": c2f.run_cfg(),
           "actual": tot["actual"], "replay": tot["replay"], "lines": {g: reps[g] for g in games}}
    dep = BT / "deployed.json"
    if "--save-deployed" in sys.argv:
        dep.write_text(json.dumps(res, indent=1))
        (BT / f"deployed-{c2f.MODEL}.json").write_text(json.dumps(res, indent=1))  # per-model calib reference
        print(f"saved as deployed baseline (and deployed-{c2f.MODEL}.json)")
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
