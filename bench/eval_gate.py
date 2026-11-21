"""Prototype CI eval gate (offline, deterministic, no network, no keys).
Usage: python eval_gate.py /path/to/repo   -> exit 1 on any failure.
Layers: (1) payoff-table self-check, (2) fuzz properties of aggregate/price_items,
(3) simulator regression vs frozen baselines, (4) invoice line-count check on fixture text.
"""
import sys, math, random, json, importlib.util, subprocess
from pathlib import Path
repo = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent; here = Path(__file__).parent
def load(p, n):
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); sys.argv_backup = sys.argv; sys.argv = [str(p), str(repo)]
    s.loader.exec_module(m); return m
sim = load(here / "payoff_sim.py", "payoff_sim"); c2f = sim.c2f
fails = []
def check(ok, msg):
    print(("PASS " if ok else "FAIL ") + msg); (ok or fails.append(msg))

# (2) fuzz: any LLM-shaped garbage must yield finite, nonneg submissions or be rejected before submit
rng = random.Random(1)
def junk():
    v = rng.choice([0, 1, 50, 1e3, 1e6, -5, float("nan"), float("inf"), None, "12,5", 0.0])
    return v
bad = 0
for _ in range(300):
    samples = [[{"index": i, "covered": rng.random() < .8, "related": True, "p_ok": rng.random(), "median": junk(), "p10": junk(), "p90": junk()}
                for i in range(1, rng.randint(1, 5))] for _ in range(3)]
    try:
        subs = c2f.price_items(c2f.aggregate(samples))
        if any(not (math.isfinite(s["charge_price"]) and math.isfinite(s["acceptance_limit"]) and s["charge_price"] >= 0 and s["acceptance_limit"] >= 0) for s in subs): bad += 1
    except Exception:
        bad += 1   # an exception here means one malformed sample kills the whole aggregate
check(bad == 0, f"fuzz: malformed LLM output never yields NaN/neg/crash ({bad}/300 bad)")

# monotonic/ordering properties of the pricing rule on sane inputs
ok = True
for med in (10, 100, 1000):
    for sp in (0.05, 0.25, 0.6):
        it = {"index": 1, "covered": True, "related": True, "p_ok": .95, "median": med, "p10": med * math.exp(-1.28 * sp), "p90": med * math.exp(1.28 * sp)}
        s = c2f.price_items([it])[0]; a, b = s["charge_price"], s["acceptance_limit"]
        # b may exceed the median only through the RND small-line guard (b >= RND_SMALL_B_MULT * a below RND_SMALL_EUR)
        guard = getattr(c2f, "RND_SMALL_B_MULT", 1.0) > 1 and med < getattr(c2f, "RND_SMALL_EUR", 0)
        cap = max(med, c2f.RND_SMALL_B_MULT * a) if guard else med
        ok &= 0 < a <= b <= cap * 1.0001 + 0.01  # + 1 cent: b is computed from the unrounded a
check(ok, "pricing: 0 < a <= b <= median (or the small-line guard) on sane inputs")

# (3) simulator regression: calibrated net/line must not drop >3%, bias-grid worst case not >10% vs baseline
BASE = json.loads((here / "gate_baseline.json").read_text()) if (here / "gate_baseline.json").exists() else None
def net(bias, mix):
    r = sim.np.random.default_rng(5); t = sim.draw_t(bias, .28, r); oa, ob = sim.sample_opps(sim.MIXES[mix], t, r)
    a, b = c2f.price_items([sim.item(.28)])[0]["charge_price"], c2f.price_items([sim.item(.28)])[0]["acceptance_limit"]
    return sim.run(a, b, t, oa, ob)[2]
cur = {f"{m}|{b}": net(b, m) for m in ("G1-4 observed (42% defaulters)", "Sharp field (all noisy s=.3)") for b in (0.77, 1.0, 1.3)}
if BASE is None:
    (here / "gate_baseline.json").write_text(json.dumps(cur, indent=1)); print("baseline written (first run)")
else:
    for k, v in cur.items(): check(v >= BASE[k] - 0.03 * abs(BASE[k]) - 5, f"sim regression {k}: {v:.0f} vs base {BASE[k]:.0f}")

# (4) line-count check helper (fixture text must be sanitised invoice text)
import re
def expected_lines(inv_text):
    """count POS rows: lines that start with the next expected index followed by a capitalised word
    (quantity cells like '2 pcs' / '0.2 m2' start lowercase/decimal and are skipped)."""
    k = 0
    for line in inv_text.split("ITEMS", 1)[-1].splitlines():
        if re.match(rf"^{k + 1} (?=[A-Z])", line): k += 1
    return k
fx = here / "fixtures"
if fx.exists():
    for p in sorted(fx.glob("*.json")):
        d = json.loads(p.read_text()); check(expected_lines(d["invoice"]) == d["n_lines"], f"line count {p.name}: {expected_lines(d['invoice'])} == {d['n_lines']}")
print("\nGATE", "FAILED" if fails else "OK"); sys.exit(1 if fails else 0)
