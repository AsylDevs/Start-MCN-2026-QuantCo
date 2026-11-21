"""Offline payoff simulator for Claim to Fame. Plays our (a,b) per line against opponent mixes.
Payoffs from docs/game_description.md: H=issuer, I=insurer, t fair value, c=4t cap (floor ignored).
Our (a,b) come from the REAL c2f.py functions (price_items / optimal_a / t_quantile) so the
benchmark exercises the shipped code, plus alternatives.
Usage: python payoff_sim.py /path/to/review-main
"""
import sys, importlib.util, math
import numpy as np
from pathlib import Path
REPO = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("c2f", REPO / "c2f.py"); c2f = importlib.util.module_from_spec(spec); spec.loader.exec_module(c2f)
rng = np.random.default_rng(7)
M = 100.0          # our reported median (normalised)
NS = 400_000       # lines simulated
Z90 = 1.2816
CFLOOR = 50.0  # ASSUMPTION: absolute floor of the cap c (rules say 'c>=4t and never below an absolute floor'; value unknown)

def item(s_rep, M=M, p_ok=0.97):
    return {"index": 1, "covered": True, "related": True, "p_ok": p_ok, "median": M,
            "p10": M * math.exp(-Z90 * s_rep), "p90": M * math.exp(Z90 * s_rep)}

# ---- rules: return (a, b) for a belief (M, s_rep) --------------------------------------------
def rule(a_rule, b_q, s_rep):
    it = item(s_rep)
    if a_rule == "optimal": a = c2f.optimal_a(it)
    elif a_rule.startswith("q"): a = c2f.t_quantile(it, float(a_rule[1:]))
    elif a_rule.startswith("x"): a = M * float(a_rule[1:])       # fixed multiple of median
    b = c2f.t_quantile(it, b_q) if b_q < 1 else M * (b_q - 1 + 1) * 0 + M * b_q  # b_q>=1 -> multiple of median
    return a, b

# ---- payoff primitives -----------------------------------------------------------------------
def gain_as_issuer(a, b_opp, t):
    """our income when we charge a to opponents with limit b_opp (arrays)."""
    fair = a <= t; acc = a <= b_opp
    return np.where(fair, np.where(acc, a, 1.5 * a), np.where(acc, np.minimum(a, np.maximum(4 * t, CFLOOR)), 0.0))

def cost_as_insurer(a_opp, b, t):
    fair = a_opp <= t; acc = a_opp <= b
    return np.where(fair, np.where(acc, a_opp, 1.5 * a_opp), np.where(acc, np.minimum(a_opp, np.maximum(4 * t, CFLOOR)), 0.0))

def opponent(kind, t, r):
    n = t.shape[0]
    if kind == "default":  return np.zeros(n), np.zeros(n)
    if kind == "honest":   return t.copy(), t.copy()                     # a=t, b=t (oracle-honest)
    if kind == "over2":    return 2.0 * t, t.copy()                      # overcharger a=2t, b=t
    if kind == "over1.3":  return 1.3 * t, t.copy()
    if kind == "lenient":  return t.copy(), 10 * t                       # accepts everything
    if kind == "noisy":    # alpha-like estimator, sigma .3
        T = t * np.exp(0.30 * r.standard_normal(n)); return 0.85 * T, 0.87 * T
    if kind == "noisy_hi": # sloppier, overcharging-biased estimator
        T = t * np.exp(0.45 * r.standard_normal(n) + 0.2); return T, 0.9 * T
    raise ValueError(kind)

MIXES = {
  "G1-4 observed (42% defaulters)": {"default": .42, "honest": .08, "noisy": .25, "noisy_hi": .10, "over2": .08, "lenient": .07},
  "G5-like (25% defaulters)":       {"default": .25, "honest": .10, "noisy": .30, "noisy_hi": .15, "over2": .10, "lenient": .10},
  "No defaulters":                  {"honest": .12, "noisy": .40, "noisy_hi": .20, "over2": .13, "lenient": .15},
  "Sharp field (all noisy s=.3)":   {"noisy": 1.0},
  "Honest field (a=t,b=t)":         {"honest": 1.0},
}

def sample_opps(mix, t, r, n_opp=11):
    """returns list of (a_opp, b_opp) arrays, one per opponent slot, kinds drawn per line per slot."""
    kinds = list(mix); p = np.array([mix[k] for k in kinds]); p = p / p.sum()
    out_a = np.zeros((n_opp, t.shape[0])); out_b = np.zeros_like(out_a)
    for j in range(n_opp):
        pick = r.choice(len(kinds), size=t.shape[0], p=p)
        for ki, k in enumerate(kinds):
            m = pick == ki
            if m.any():
                a_, b_ = opponent(k, t[m], r); out_a[j, m] = a_; out_b[j, m] = b_
    return out_a, out_b

def run(a, b, t, opp_a, opp_b):
    g = np.mean([gain_as_issuer(a, opp_b[j], t).mean() for j in range(opp_a.shape[0])]) * opp_a.shape[0]
    cst = np.mean([cost_as_insurer(opp_a[j], b, t).mean() for j in range(opp_a.shape[0])]) * opp_a.shape[0]
    return g, cst, g - cst

def draw_t(bias, sigma_true, r, n=NS):
    """true t = (t_med/M) * M * lognormal(sigma_true); bias = t_med/M (0.77 => our median 30% too high)."""
    return M * bias * np.exp(sigma_true * r.standard_normal(n))

def _selfcheck():
    t = np.array([100.0]); T = {"Alpha": (100, 130), "Beta": (150, 90), "Delta": (100, 110)}
    net = {k: 0.0 for k in T}
    for h, (ah, _) in T.items():
        for i, (_, bi) in T.items():
            if h == i: continue
            g = float(gain_as_issuer(ah, np.array([bi]), t)[0]); net[h] += g; net[i] -= g
    assert {k: round(v) for k, v in net.items()} == {"Alpha": 150, "Beta": -300, "Delta": 150}, net
_selfcheck()
A_RULES = ["q0.30", "q0.40", "q0.50", "optimal", "x0.80", "x1.00"]
B_QS = [0.20, 1/3, 0.50, 0.65, 0.80]
if __name__ == "__main__":
    s_rep = 0.28; sigma_true = 0.28
    out = []
    P = lambda *a: out.append(" ".join(str(x) for x in a))
    P("# payoff_sim output (EUR at our median = 100; per line, summed over 11 opponents; net = income - cost)")
    P(f"s_rep={s_rep} sigma_true={sigma_true}; code path: c2f.t_quantile/optimal_a (p_ok floored 0.9 as shipped)\n")
    # 1) separate sweeps (a-income depends only on opp b; b-cost only on opp a)
    for mname, mix in MIXES.items():
        r = np.random.default_rng(11); t = draw_t(1.0, sigma_true, r); oa, ob = sample_opps(mix, t, r)
        P(f"## mix: {mname} | bias t_med/M=1.00")
        P("a-rule | a | income (11 opp)")
        for ar in A_RULES:
            a, _ = rule(ar, 1/3, s_rep); P(f"{ar:8s} {a:7.1f} {np.mean([gain_as_issuer(a, ob[j], t).mean() for j in range(11)])*11:8.1f}")
        P("b-rule | b | cost (11 opp)")
        for bq in B_QS:
            _, b = rule("q0.30", bq, s_rep); P(f"q{bq:.2f}   {b:7.1f} {np.mean([cost_as_insurer(oa[j], b, t).mean() for j in range(11)])*11:8.1f}")
        P("")
    # 2) bias sensitivity, full combos, mix G1-4 and G5-like and no-default
    combos = [("CURRENT q0.30/b=q.333", "q0.30", 1/3), ("argmax/b=q.333", "optimal", 1/3),
              ("q0.30/b=median", "q0.30", 0.5), ("q0.30/b=q.65", "q0.30", 0.65),
              ("q0.40/b=q.50", "q0.40", 0.5), ("q0.50/b=q.50", "q0.50", 0.5), ("x1.00/b=q.80", "x1.00", 0.8), ("optimal/b=q.65", "optimal", 0.65)]
    BIAS = [0.65, 0.77, 0.90, 1.00, 1.15, 1.30, 1.43]
    for mname in ["G1-4 observed (42% defaulters)", "G5-like (25% defaulters)", "No defaulters", "Sharp field (all noisy s=.3)"]:
        mix = MIXES[mname]
        P(f"## NET per line vs bias (t_med/M), mix: {mname}")
        P("rule".ljust(24) + " ".join(f"{b:7.2f}" for b in BIAS) + "   mean   worst")
        for name, ar, bq in combos:
            row = []
            for bias in BIAS:
                r = np.random.default_rng(5); t = draw_t(bias, sigma_true, r); oa, ob = sample_opps(mix, t, r)
                a, b = rule(ar, bq, s_rep); row.append(run(a, b, t, oa, ob)[2])
            P(name.ljust(24) + " ".join(f"{x:7.0f}" for x in row) + f"  {np.mean(row):6.0f} {min(row):6.0f}")
        P("")
    # 3) defaulter share sweep at bias 1.0 and 0.77 (LLM too high) and 1.3
    P("## NET per line vs defaulter share (other opps: G5-like proportions renormalised), bias=1.0 | 0.77 | 1.30")
    base = {k: v for k, v in MIXES["G5-like (25% defaulters)"].items() if k != "default"}
    for name, ar, bq in combos[:4]:
        cells = []
        for bias in (1.0, 0.77, 1.30):
            row = []
            for dshare in (0.0, 0.2, 0.4, 0.6):
                mix = {**{k: v * (1 - dshare) / sum(base.values()) for k, v in base.items()}, "default": dshare}
                r = np.random.default_rng(3); t = draw_t(bias, sigma_true, r); oa, ob = sample_opps(mix, t, r)
                a, b = rule(ar, bq, s_rep); row.append(run(a, b, t, oa, ob)[2])
            cells.append("/".join(f"{x:5.0f}" for x in row))
        P(name.ljust(24) + "  d=0,.2,.4,.6 ->  " + "  |  ".join(cells))
    # 4) sigma floor / calibration: s_rep vs sigma_true for CURRENT rule
    P("\n## CURRENT rule net/line, mix G5-like, bias 1.0: s_rep (rows) vs sigma_true (cols)")
    ST = [0.15, 0.28, 0.40, 0.55]
    P("s_rep".ljust(8) + " ".join(f"{s:7.2f}" for s in ST))
    for sr in (0.05, 0.15, 0.25, 0.35, 0.50):
        row = []
        for st in ST:
            r = np.random.default_rng(9); t = draw_t(1.0, st, r); oa, ob = sample_opps(MIXES["G5-like (25% defaulters)"], t, r)
            a, b = rule("q0.30", 1/3, sr); row.append(run(a, b, t, oa, ob)[2])
        P(f"{sr:<8.2f}" + " ".join(f"{x:7.0f}" for x in row))
    # 5) coverage error cost: line truly uncovered (t=0) but we say covered with p~: price at M -> pays fraud?
    P("\n## Coverage errors, mix G5-like (EUR per line, 11 opps)")
    r = np.random.default_rng(4); t0 = np.zeros(NS); oa, ob = sample_opps(MIXES["G5-like (25% defaulters)"], np.full(NS, M), r)
    # opponents bill for t=0 line: honest ones bill 0 (they know it's excluded); noisy ones may bill positive; approximate: 70% bill 0, 30% bill U(.5,1.2)*M
    bill = np.where(r.random(oa.shape) < 0.3, M * r.uniform(0.5, 1.2, oa.shape), 0.0)
    a, b = rule("q0.30", 1/3, s_rep)
    g = np.mean([gain_as_issuer(a, ob[j] * 0 + 1e9 * 0, t0).mean() for j in range(11)]) * 11
    cst = np.mean([cost_as_insurer(bill[j], b, t0).mean() for j in range(11)]) * 11
    P(f"Truly excluded, we price a={a:.0f} b={b:.0f}: income ~0 (a>t=0, opponents with b>=a pay, others reject), cost accepted-fraud = {cst:.1f}  (vs 0 if b=0)")
    # truly covered but we zero it: lose 1.5 * sum of fair bills, a=0
    tt = draw_t(1.0, sigma_true, r); oa2, ob2 = sample_opps(MIXES["G5-like (25% defaulters)"], tt, r)
    z = run(0.0, 0.0, tt, oa2, ob2); full = run(*rule("q0.30", 1/3, s_rep), tt, oa2, ob2)
    P(f"Truly covered but zeroed (a=b=0): net {z[2]:.0f} vs {full[2]:.0f} priced -> miss costs {full[2]-z[2]:.0f}/line")
    txt = "\n".join(out); print(txt)
    (Path(__file__).parent / "payoff_sim_output.txt").write_text(txt)
