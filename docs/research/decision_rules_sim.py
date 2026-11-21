#!/usr/bin/env python3
"""Decision-rule research for Claim to Fame: empirical opponent model + censored error model + EV of (a, b) rules.

Research only. Reads alpha's own leaderboard transactions (tx_{1..8}.json from the public feed) and the
per-line beliefs logged in GAME_LOG.md (copied into LINES below). Writes nothing; prints all tables used in
docs/research/decision-rules-vs-opponents.md.

Usage: python3 -I decision_rules_sim.py /path/to/lb      (dir holding tx_1.json .. tx_8.json)

Model (all logs natural):
  e   = log(m / t) ~ N(mu, s)                our median m vs secret fair value t
  r_j = log(a_j / t) ~ N(mu_r, s_r)          an opponent's non-zero charge (zero bills counted apart)
  beta_j = log(b_j / t): b_j = 0 w.p. pb0, else ~ N(mu_b, s_b)   an opponent's acceptance limit
Likelihood per line integrates log t on a grid; observations are
  our bill at reviewer j: accepted / rejected 1.5a (a<=t) / rejected 0 (a>t)
  incoming bill from j:  accepted (a_j known) / rejected 1.5a (a_j known, a_j<=t) / rejected 0 (a_j>max(t,b))
"""
import json, math, sys
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from scipy.special import logsumexp
from scipy.stats import norm

LB = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
N_OPP = 11
Z90 = 1.2816
G8_SIGMA, G8_POK = 0.30, 0.95  # game 8 is unlogged: assume the typical LLM sigma / p_ok to back out m from a

# Final submitted beliefs from GAME_LOG.md (origin/navneet-pipeline): (game, line) -> m, p_ok, a, b, A_Q, B_Q, kind
# kind: main = the principal repair/replacement item; anc = labour, call-out, diagnostic, recovery, secondary part
LINES = {
    (1, 1): (2500, 0.90, 2215.16, 2257.28, .30, .33, "main"),
    (2, 1): (700, .9267, 622.43, 634.21, .30, .33, "main"),
    (2, 2): (320, .9033, 259.17, 267.85, .30, .33, "anc"),
    (2, 4): (75, .91, 59.80, 61.96, .30, .33, "anc"),
    (3, 4): (416.5, .94, 328.51, 341.41, .30, .33, "main"),
    (3, 5): (250, .9067, 187.99, 196.57, .30, .33, "anc"),
    (3, 6): (71.4, .8233, 56.06, 58.21, .30, .33, "anc"),
    (4, 1): (220, .9633, 186.91, 192.09, .30, .33, "anc"),
    (4, 2): (270, .93, 227.62, 233.94, .30, .33, "main"),
    (4, 3): (50, .74, 41.30, 42.55, .30, .33, "anc"),
    (5, 1): (1200, .9067, 891.91, 1025.41, .20, .333, "main"),
    (6, 1): (700, .8567, 457.34, 558.88, .20, .333, "main"),
    (7, 1): (950, .9367, 778.27, 852.96, .30, .40, "main"),
}


def qc(q, p_ok):
    p = max(p_ok, 0.9)  # c2f.py clamps p_ok to >= 0.9 for covered lines
    return (q - (1 - p)) / p


def load():
    lines = []
    for g in range(1, 9):
        items = json.load(open(LB / f"tx_{g}.json"))["items"]
        for L in sorted({x["line_item_index"] for x in items}):
            out = [x for x in items if x["issuer"] == "alpha" and x["line_item_index"] == L]
            inc = [x for x in items if x["reviewer"] == "alpha" and x["line_item_index"] == L]
            acc_amt = [x["amount"] for x in out if x["accepted"] and x["amount"] > 0]
            rej15 = [x["amount"] / 1.5 for x in out if not x["accepted"] and x["amount"] > 0]
            a = (acc_amt or rej15 or [LINES.get((g, L), (0, 0, 0))[2]])[0]
            rec = dict(g=g, l=L, a=a, ours=[], inc=[])
            for x in out:
                rec["ours"].append((x["reviewer"], "A" if x["accepted"] else ("F" if x["amount"] > 0 else "X")))
            for x in inc:
                k = "Z" if (x["accepted"] and x["amount"] == 0) else ("A" if x["accepted"] else ("F" if x["amount"] > 0 else "X"))
                aj = x["amount"] / 1.5 if k == "F" else x["amount"]
                rec["inc"].append((x["issuer"], k, aj))
            if a <= 0:
                rec["priced"] = False
                lines.append(rec); continue
            rec["priced"] = True
            if (g, L) in LINES:
                m, pok, a_log, b, AQ, BQ, kind = LINES[(g, L)]
                zq = norm.ppf(qc(AQ, pok))
                rec["sig_llm"] = max(math.log(a_log / m) / zq, 0.25) if a_log < m else 0.25
            else:  # game 8: back out m from a, b unknown (>= largest accepted incoming bill)
                pok, AQ, BQ, kind = G8_POK, .30, .40, "unk"
                m = a / math.exp(G8_SIGMA * norm.ppf(qc(AQ, pok)))
                rec["sig_llm"] = G8_SIGMA
                b = max([aj for _, k, aj in rec["inc"] if k == "A"] + [m * math.exp(G8_SIGMA * norm.ppf(qc(BQ, pok)))])
            rec.update(m=m, b=b, pok=pok, AQ=AQ, BQ=BQ, kind=kind)
            lo = [a for t, k in rec["ours"] if k == "F"][:1] + [aj for _, k, aj in rec["inc"] if k == "F"]
            rec["L"] = max(lo) if lo else 0.0
            rec["U"] = a if any(k == "X" for _, k in rec["ours"]) else math.inf
            lines.append(rec)
    return lines


# ---------------------------------------------------------------- descriptive (Q1)
def describe(lines):
    pr = [r for r in lines if r["priced"]]
    print("\n## Q1a. Priced lines: bounds on t and outcome of our bill (A accepted, F rejected 1.5a, X rejected 0)")
    print("g.l  kind     m       a       b      t>=      t<    a/m  nA nF nX  regime")
    for r in pr:
        nA = sum(k == "A" for _, k in r["ours"]); nF = sum(k == "F" for _, k in r["ours"]); nX = sum(k == "X" for _, k in r["ours"])
        reg = "fair" if nF else ("fraud" if nX else "?")
        print(f"{r['g']}.{r['l']}  {r['kind']:5s} {r['m']:7.1f} {r['a']:7.1f} {r['b']:7.1f} {r['L']:7.1f} {r['U']:7.1f}  {r['a']/r['m']:.2f}  {nA:2d} {nF:2d} {nX:2d}  {reg}")
        r["regime"] = reg
    fair = [r for r in pr if r["regime"] == "fair"]; fraud = [r for r in pr if r["regime"] == "fraud"]
    accf = [sum(k == "A" for _, k in r["ours"]) for r in fair]; accx = [sum(k == "A" for _, k in r["ours"]) for r in fraud]
    print(f"our fair bills: {len(fair)} lines, accepted by {np.mean(accf):.2f}/11 on average (rest pay 1.5a): {accf}")
    print(f"our overshoots: {len(fraud)} lines, accepted (paid anyway) by {np.mean(accx):.2f}/11: {accx}")
    teams = sorted({t for r in pr for t, _ in r["ours"]})
    print("\n## Q1b. Per-opponent behaviour on priced lines")
    print("team                 acc-our-fair acc-our-fraud  zero-bills  their a / t-lowerbound (fair-zone lines)")
    for tm in teams:
        af = sum(1 for r in fair for t, k in r["ours"] if t == tm and k == "A")
        ax = sum(1 for r in fraud for t, k in r["ours"] if t == tm and k == "A")
        z = sum(1 for r in pr for t, k, _ in r["inc"] if t == tm and k == "Z")
        rat = [aj / r["L"] for r in pr if r["L"] > 0 for t, k, aj in r["inc"] if t == tm and k in "AF"]
        rs = " ".join(f"{x:.2f}" for x in rat)
        print(f"{tm[:20]:20s}  {af:2d}/{len(fair):<2d}         {ax:2d}/{len(fraud):<2d}         {z:2d}/{len(pr):<2d}     {rs}")
    print("\n## Q1c. Shift over games: zero bills, accept rate of our bill, incoming bill outcomes (priced lines)")
    for g in range(1, 9):
        rs = [r for r in pr if r["g"] == g]
        if not rs: continue
        z = sum(k == "Z" for r in rs for _, k, _ in r["inc"]); n = 11 * len(rs)
        acc = sum(k == "A" for r in rs for _, k in r["ours"])
        ia = sum(k == "A" for r in rs for _, k, _ in r["inc"]); iF = sum(k == "F" for r in rs for _, k, _ in r["inc"])
        iX = sum(k == "X" for r in rs for _, k, _ in r["inc"])
        print(f"G{g}: lines {len(rs)}  zero-bills {z}/{n}  our bill accepted {acc}/{n}  incoming accepted {ia} fair-rejected {iF} fraud-rejected {iX}")
    zl = [r for r in lines if not r["priced"]]
    nz = sum(1 for r in zl for _, k, _ in r["inc"] if k != "Z"); bad = sum(1 for r in zl for _, k, _ in r["inc"] if k == "F")
    print(f"zero-priced lines: {len(zl)}; opponents' non-zero bills on them: {nz}, of which fair (we paid 1.5a): {bad}")
    tot = {k: sum(1 for r in lines for _, kk, _ in r["inc"] if kk == k) for k in "AZFX"}
    print(f"all incoming: accepted>0 {tot['A']}, accepted 0 {tot['Z']}, penalties {tot['F']}, correct rejections {tot['X']}"
          f"  (leaderboard: accepted 200 = 145 right + 55 wrong, 74 correct rejections, 12 penalties)")


# ---------------------------------------------------------------- likelihood
UG = np.arange(-4.0, 4.0001, 0.01)  # grid of log(t/m)
DU = 0.01


def unpack(th):
    mu, ls, mur, lsr, lpb, mub, lsb = th
    return mu, math.exp(ls), mur, math.exp(lsr), 1 / (1 + math.exp(-lpb)), mub, math.exp(lsb)


def line_loggrid(r, th, mode="joint", mu_over=None):
    """Unnormalised log posterior of log(t/m) on UG. mode 'bounds' uses only L/U (pure error model)."""
    mu, s, mur, sr, pb0, mub, sb = unpack(th)
    if mu_over is not None:
        mu = mu_over
    lt = math.log(r["m"]) + UG
    ll = norm.logpdf(-UG, mu, s) + math.log(DU)
    la = math.log(r["a"])
    if mode == "bounds":
        if r["L"] > 0: ll = np.where(lt >= math.log(r["L"]), ll, -np.inf)
        if r["U"] < math.inf: ll = np.where(lt < math.log(r["U"]), ll, -np.inf)
        return ll
    pacc = np.clip((1 - pb0) * norm.sf((la - lt - mub) / sb), 1e-12, 1 - 1e-12)
    for _, k in r["ours"]:
        if k == "A": ll = ll + np.log(pacc)
        elif k == "F": ll = ll + np.log(1 - pacc) + np.where(lt >= la, 0, -np.inf)
        else: ll = ll + np.log(1 - pacc) + np.where(lt < la, 0, -np.inf)
    lb = math.log(r["b"])
    for _, k, aj in r["inc"]:
        if k == "Z": continue
        laj = math.log(aj) if aj > 0 else -50
        if k == "A": ll = ll + norm.logpdf(laj - lt, mur, sr)
        elif k == "F": ll = ll + norm.logpdf(laj - lt, mur, sr) + np.where(lt >= laj, 0, -np.inf)
        else: ll = ll + norm.logsf((np.maximum(lt, lb) - lt - mur) / sr)
    return ll


def fraud_count_grid(r):
    """# of incoming non-zero bills we accepted that were fraud (a_j > t), per grid point of t."""
    lt = math.log(r["m"]) + UG
    return sum((lt < math.log(aj)).astype(int) for _, k, aj in r["inc"] if k == "A") if any(k == "A" for _, k, _ in r["inc"]) else np.zeros(len(UG), int)


def total_nll(th, lines, mode="joint", kinds=None, count=None):
    """-log L. count=n adds the leaderboard aggregate 'n accepted incoming bills were fraud' (exact convolution)."""
    tot = 0.0
    conv = np.array([1.0])
    for r in lines:
        mo = None
        if kinds is not None and r["kind"] in kinds:
            mo = kinds[r["kind"]]
        lg = line_loggrid(r, th, mode, mo)
        if count is None:
            tot += logsumexp(lg); continue
        cg = fraud_count_grid(r)
        mx = lg.max()
        pk = np.array([np.exp(lg[cg == k] - mx).sum() for k in range(12)])
        tot += mx
        conv = np.convolve(conv, pk)
    if count is not None:
        tot += math.log(max(conv[count] if count < len(conv) else 0.0, 1e-300))
    return -tot


def fit_bounds(lines, label):
    """Censored MLE of (mu, s) from interval bounds only."""
    f = lambda p: total_nll([p[0], p[1], 0, 0, 0, 0, 0], lines, "bounds")
    res = min((minimize(f, [m0, math.log(s0)], method="Nelder-Mead") for m0 in (-.2, 0, .2) for s0 in (.2, .4)), key=lambda x: x.fun)
    mu, s = res.x[0], math.exp(res.x[1])
    prof = []
    for sv in (0.15, 0.2, 0.25, 0.3, 0.37, 0.45, 0.55, 0.7, 1.0, 1.5, 2.0):
        rr = minimize(lambda p: total_nll([p[0], math.log(sv), 0, 0, 0, 0, 0], lines, "bounds"), [mu], method="Nelder-Mead")
        prof.append((sv, rr.fun - res.fun))
    mprof = []
    for mv in (-0.3, -0.2, -0.1, 0, 0.1, 0.2, 0.3):
        rr = minimize(lambda p: total_nll([mv, p[0], 0, 0, 0, 0, 0], lines, "bounds"), [res.x[1]], method="Nelder-Mead")
        mprof.append((mv, rr.fun - res.fun))
    ci = lambda pr: [v for v, d in pr if d < 1.92]
    print(f"{label:28s} n={len(lines):2d}  mu={mu:+.3f}  s={s:.3f}  nll={res.fun:.2f}  "
          f"95% LR set: mu in [{min(ci(mprof)):+.1f},{max(ci(mprof)):+.1f}] (grid .1), s in [{min(ci(prof)):.2f},{max(ci(prof)):.2f}]")
    return mu, s, res.fun


def fit_joint(lines, count=None, th0=None):
    th0 = th0 if th0 is not None else [0.0, math.log(0.35), -0.3, math.log(0.4), 0.0, 0.0, math.log(0.4)]
    f = lambda th: total_nll(th, lines, count=count)
    res = minimize(f, th0, method="Nelder-Mead", options=dict(maxiter=6000, xatol=1e-4, fatol=1e-4))
    res = minimize(f, res.x, method="Nelder-Mead", options=dict(maxiter=6000, xatol=1e-4, fatol=1e-4))
    return res.x, res.fun


def joint_by_kind(lines, th, key, label):
    """LR test: separate error-bias mu per group, other parameters fixed at the pooled joint fit."""
    groups = sorted({key(r) for r in lines})
    nll = lambda mus: -sum(logsumexp(line_loggrid(r, th, "joint", mus[groups.index(key(r))])) for r in lines)
    res = minimize(nll, [th[0]] * len(groups), method="Nelder-Mead")
    lr = 2 * (total_nll(th, lines) - res.fun)
    from scipy.stats import chi2
    print(f"  {label:22s} mu by group {dict(zip(groups, np.round(res.x, 2).tolist()))}  LR={lr:.2f} df={len(groups)-1} p={chi2.sf(lr, len(groups)-1):.2f}")


def sample_lt(lines, th, ndraw, count=None):
    """Joint posterior draws of log t per line. With count, condition on the aggregate fraud count via
    forward filtering / backward sampling over the per-line count distributions."""
    lgs = [line_loggrid(r, th) for r in lines]
    if count is None:
        out = []
        for r, lg in zip(lines, lgs):
            w = np.exp(lg - logsumexp(lg))
            out.append(math.log(r["m"]) + UG[rng.choice(len(UG), ndraw, p=w)])
        return out
    cgs = [fraud_count_grid(r) for r in lines]
    pks = []
    for lg, cg in zip(lgs, cgs):
        pk = np.array([np.exp(lg[cg == k] - lg.max()).sum() for k in range(12)]); pks.append(pk / pk.sum())
    F = [np.array([1.0])]
    for pk in pks:
        F.append(np.convolve(F[-1], pk))
    ks = np.zeros((len(lines), ndraw), int)
    rem = np.full(ndraw, count)
    for i in range(len(lines) - 1, -1, -1):
        Fi = F[i]
        for d in range(ndraw):
            pr = np.array([pks[i][k] * (Fi[rem[d] - k] if 0 <= rem[d] - k < len(Fi) else 0) for k in range(12)])
            k = rng.choice(12, p=pr / pr.sum()); ks[i, d] = k; rem[d] -= k
    out = []
    for i, (r, lg, cg) in enumerate(zip(lines, lgs, cgs)):
        lt = np.empty(ndraw)
        for k in np.unique(ks[i]):
            idx = np.where(ks[i] == k)[0]
            w = np.where(cg == k, np.exp(lg - lg.max()), 0); w /= w.sum()
            lt[idx] = math.log(r["m"]) + UG[rng.choice(len(UG), len(idx), p=w)]
        out.append(lt)
    return out


def posterior_checks(lines, th, count=None, label=""):
    lts = sample_lt(lines, th, 4000, count)
    print(f"\nper-line posterior {label}: t/m median [10%, 90%], P(our a > t), E[# of our accepted incoming bills that were fraud]")
    tot = 0.0
    for r, lt in zip(lines, lts):
        tm = np.exp(lt) / r["m"]
        ew = np.mean(sum((lt < math.log(aj)) for _, k, aj in r["inc"] if k == "A")) if any(k == "A" for _, k, _ in r["inc"]) else 0.0
        tot += ew
        print(f"  G{r['g']}L{r['l']} {r['kind']:4s} t/m {np.median(tm):.2f} [{np.quantile(tm,.1):.2f},{np.quantile(tm,.9):.2f}]  "
              f"P(a>t)={np.mean(np.exp(lt) < r['a']):.2f}  fraud accepted {ew:.1f}/{sum(k=='A' for _,k,_ in r['inc'])}")
    print(f"  total E[# accepted incoming fraud] = {tot:.1f} (leaderboard reviewed_accepted_wrong = 55)")
    return lts


# ---------------------------------------------------------------- EV (Q3)
rng = np.random.default_rng(11)
NS = 200_000


def draws(mu, s, mur, sr):
    e = rng.normal(mu, s, NS)
    t = np.exp(-e)  # m = 1
    aj = t * np.exp(rng.normal(mur, sr, NS))
    return t, aj


def ev_issue(x, t, pb0, mub, sb):
    """expected income from 11 opponents for a = x*m (vector x allowed per draw)."""
    pacc = (1 - pb0) * norm.sf((np.log(x / t) - mub) / sb)
    fair = x <= t
    per = np.where(fair, x * (pacc + 1.5 * (1 - pacc)), pacc * np.minimum(x, 4 * t))
    return N_OPP * per


def ev_review(y, t, aj, pz):
    acc = aj <= y; fair = aj <= t
    cost = np.where(acc, np.where(fair, aj, np.minimum(aj, 4 * t)), np.where(fair, 1.5 * aj, 0.0))
    return -N_OPP * (1 - pz) * cost


def llm_rule(q, sig, pok=0.94):
    return math.exp(sig * norm.ppf(qc(q, pok)))


def argmax_rule(sig, pok=0.94):
    xs = np.arange(0.005, 1.0001, 0.005)
    return xs[np.argmax(xs * (1 - norm.cdf(np.log(xs) / sig)))]


def ev_tables(th, pz, sig_llm, label=""):
    mu, s, mur, sr, pb0, mub, sb = unpack(th)
    t, aj = draws(mu, s, mur, sr)
    xs = np.round(np.arange(0.50, 1.21, 0.05), 2)
    evI = {x: ev_issue(x, t, pb0, mub, sb).mean() for x in xs}
    evR = {y: ev_review(y, t, aj, pz).mean() for y in xs}
    fine = np.arange(0.40, 1.40, 0.01)
    xa = fine[np.argmax([ev_issue(x, t, pb0, mub, sb).mean() for x in fine])]
    yb = fine[np.argmax([ev_review(y, t, aj, pz).mean() for y in fine])]
    if label:
        print(f"\n## EV per line in units of m (11 opponents) {label}")
        print("x     " + " ".join(f"{x:6.2f}" for x in xs))
        print("issue " + " ".join(f"{evI[x]:6.2f}" for x in xs))
        print("review" + " ".join(f"{evR[x]:6.2f}" for x in xs))
        print(f"optimal a = {xa:.2f} m (P(t>=a) = {np.mean(t >= xa):.2f}), optimal b = {yb:.2f} m (P(t>=b) = {np.mean(t >= yb):.2f})")
    out = {}

    def both(name, fa, fb):
        A = np.array([fa(sg) for sg in sig_llm]); B = np.array([fb(sg) for sg in sig_llm])
        ei = np.mean([ev_issue(a, t, pb0, mub, sb).mean() for a in A]); er = np.mean([ev_review(b, t, aj, pz).mean() for b in B])
        out[name] = (A.mean(), B.mean(), ei, er, ei + er)

    both("current q.30/q.40 (a<=b)", lambda sg: min(llm_rule(.30, sg), llm_rule(.40, sg)), lambda sg: llm_rule(.40, sg))
    both("G1-4 q.30/q.33", lambda sg: min(llm_rule(.30, sg), llm_rule(.33, sg)), lambda sg: llm_rule(.33, sg))
    both("old q.20/q.333", lambda sg: llm_rule(.20, sg), lambda sg: llm_rule(.333, sg))
    both("argmax(LLM sig)/q.40", lambda sg: min(argmax_rule(sg), llm_rule(.40, sg)), lambda sg: llm_rule(.40, sg))
    both("argmax(LLM sig)/q.333", lambda sg: min(argmax_rule(sg), llm_rule(.333, sg)), lambda sg: llm_rule(.333, sg))
    both("q1/3 with calibrated s, a=argmax(cal s)", lambda sg: argmax_rule(s) * math.exp(-mu), lambda sg: math.exp(-mu - .4307 * s))
    both("RECOMMENDED a=0.77m / b=0.90m", lambda sg: .77, lambda sg: .90)
    both("a=0.80m / b=0.80m", lambda sg: .80, lambda sg: .80)
    both("a=0.75m / b=0.80m", lambda sg: .75, lambda sg: .80)
    both("a=0.72m / b=0.84m", lambda sg: .72, lambda sg: .84)
    both("a=0.80m / b=0.70m (b<a)", lambda sg: .80, lambda sg: .70)
    both(f"EV-optimal a={xa:.2f}m / b={yb:.2f}m", lambda sg: xa, lambda sg: yb)
    return out, xa, yb


def print_rules(out, mbar):
    base = out["current q.30/q.40 (a<=b)"][4]
    print(f"{'rule':42s}  a/m   b/m  issue  review   net   vs current  (EUR/line at m={mbar:.0f})")
    for k, (a, b, ei, er, n) in out.items():
        print(f"{k:42s} {a:.2f}  {b:.2f}  {ei:5.2f}  {er:6.2f}  {n:5.2f}   {n-base:+.2f}m = {mbar*(n-base):+6.0f}")


# ---------------------------------------------------------------- posterior replay (Q4)
def replay(lines, th, lts, rules):
    """Replay each historical line under a rule, imputing unknowns (t, opponents' b, hidden charges) from the posterior."""
    mu, s, mur, sr, pb0, mub, sb = unpack(th)
    res = {k: {} for k in rules}
    for r, lt in zip(lines, lts):
        ndraw = len(lt); t = np.exp(lt); la = math.log(r["a"])
        bj = []  # opponents' limits, consistent with their decision on our actual bill
        for _, k in r["ours"]:
            cut = (la - lt - mub) / sb
            if k == "A":
                u = rng.uniform(norm.cdf(cut), 1)
                bj.append(t * np.exp(mub + sb * norm.ppf(np.clip(u, 1e-12, 1 - 1e-12))))
            else:
                pz = pb0 / (pb0 + (1 - pb0) * norm.cdf(cut))
                u = rng.uniform(0, norm.cdf(cut))
                v = t * np.exp(mub + sb * norm.ppf(np.clip(u, 1e-12, 1 - 1e-12)))
                bj.append(np.where(rng.uniform(size=ndraw) < pz, 0.0, v))
        aj = []
        for _, k, a in r["inc"]:
            if k == "X":
                lo = np.maximum(lt, math.log(r["b"])) - lt
                u = rng.uniform(norm.cdf((lo - mur) / sr), 1)
                aj.append(t * np.exp(mur + sr * norm.ppf(np.clip(u, 1e-12, 1 - 1e-12))))
            else:
                aj.append(np.full(ndraw, a))
        for name, fn in rules.items():
            A, B = fn(r)
            inc = sum(np.where(A <= t, np.where(A <= b, A, 1.5 * A), np.where(A <= b, np.minimum(A, 4 * t), 0)) for b in bj)
            cost = sum(np.where(a <= B, np.where(a <= t, a, np.minimum(a, 4 * t)), np.where(a <= t, 1.5 * a, 0)) for a in aj)
            res[name][(r["g"], r["l"])] = (inc.mean(), cost.mean())
    return res


def q_rule(AQ, BQ, cap=True):
    def f(r):
        a = r["m"] * llm_rule(AQ, r["sig_llm"], r["pok"]); b = r["m"] * llm_rule(BQ, r["sig_llm"], r["pok"])
        return (min(a, b) if cap else a), b
    return f


def print_replay(rp):
    keys = sorted(next(iter(rp.values())))
    groups = {"G1-4": [k for k in keys if k[0] <= 4], "G5-6": [k for k in keys if k[0] in (5, 6)], "G7-8": [k for k in keys if k[0] >= 7]}
    print(f"{'rule':30s} " + " ".join(f"{g:>8s}" for g in groups) + "    total  (net EUR on the 17 priced lines)")
    for name, d in rp.items():
        cells, tot = [], 0
        for g, ks in groups.items():
            n = sum(d[k][0] - d[k][1] for k in ks); tot += n; cells.append(f"{n:8.0f}")
        inc = sum(v[0] for v in d.values()); cost = sum(v[1] for v in d.values())
        print(f"{name:30s} " + " ".join(cells) + f"   {tot:6.0f}   (income {inc:6.0f}, cost {cost:6.0f})")


def world(label, lines, th, count, pz, sig_llm, mbar, rules_extra):
    mu, s, mur, sr, pb0, mub, sb = unpack(th)
    print(f"\n######## WORLD {label}")
    print(f"mu={mu:+.3f} s={s:.3f} | opponents' a: log(a/t)~N({mur:+.3f},{sr:.3f}) -> median a/t={math.exp(mur):.2f}, "
          f"P(a>t)={norm.sf(-mur/sr):.2f} | opponents' b: P(b=0)={pb0:.2f}, log(b/t)~N({mub:+.3f},{sb:.3f})")
    print("P(opponent accepts our bill) at a/t = 0.6, 0.8, 1.0, 1.2, 1.5: "
          + ", ".join(f"{(1-pb0)*norm.sf((math.log(x)-mub)/sb):.2f}" for x in (0.6, 0.8, 1.0, 1.2, 1.5)))
    lts = posterior_checks(lines, th, count, label)
    out, xa, yb = ev_tables(th, pz, sig_llm, f"[{label}]")
    print_rules(out, mbar)
    rules = {
        "actual (as submitted)": lambda r: (r["a"], r["b"]),
        "current q.30/q.40": q_rule(.30, .40),
        "G1-4 q.30/q.33": q_rule(.30, .33),
        "old q.20/q.333": q_rule(.20, .333),
        "argmax(LLM sig)/q.40": lambda r: (min(r["m"] * argmax_rule(r["sig_llm"]), q_rule(.3, .4)(r)[1]), q_rule(.3, .4)(r)[1]),
        "argmax(LLM sig)/q.333": lambda r: (min(r["m"] * argmax_rule(r["sig_llm"]), q_rule(.3, .333)(r)[1]), q_rule(.3, .333)(r)[1]),
        f"EV-opt here a={xa:.2f}m/b={yb:.2f}m": lambda r: (xa * r["m"], yb * r["m"]),
        **rules_extra,
    }
    print(f"\nQ4 posterior replay [{label}]")
    print_replay(replay(lines, th, lts, rules))
    # separable grid: income depends only on a, cost only on b
    t, aj = draws(mu, s, mur, sr)
    grid = (0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 1.00, 1.10)
    gr = replay(lines, th, lts, {x: (lambda x: lambda r: (x * r["m"], x * r["m"]))(x) for x in grid})
    sel = lambda ks: [k for k in sorted(gr[grid[0]]) if ks(k[0])]
    print(f"\nseparable grid [{label}]: x = a/m for income rows, x = b/m for cost rows (EV in units of m per line; replay in EUR)")
    print("x                     " + " ".join(f"{x:7.2f}" for x in grid))
    print("EV issue (model)      " + " ".join(f"{ev_issue(x, t, pb0, mub, sb).mean():7.2f}" for x in grid))
    print("EV review (model)     " + " ".join(f"{ev_review(x, t, aj, pz).mean():7.2f}" for x in grid))
    for gname, f in (("G1-6", lambda g: g <= 6), ("G7-8", lambda g: g >= 7), ("all", lambda g: True)):
        print(f"replay income {gname:7s} " + " ".join(f"{sum(gr[x][k][0] for k in sel(f)):7.0f}" for x in grid))
    for gname, f in (("G1-6", lambda g: g <= 6), ("G7-8", lambda g: g >= 7), ("all", lambda g: True)):
        print(f"replay cost   {gname:7s} " + " ".join(f"{-sum(gr[x][k][1] for k in sel(f)):7.0f}" for x in grid))
    return out, xa, yb


def main():
    lines = load()
    describe(lines)
    pr = [r for r in lines if r["priced"]]
    print("\n## Q2. Error model e = log(m/t), censored MLE on interval bounds only")
    fit_bounds(pr, "all priced lines")
    fit_bounds([r for r in pr if r["g"] <= 7], "logged lines only (G1-7)")
    fit_bounds([r for r in pr if r["kind"] == "main"], "main repair lines")
    fit_bounds([r for r in pr if r["kind"] in ("anc", "unk")], "ancillary + G8 lines")
    fit_bounds([r for r in pr if r["m"] >= 300], "m >= 300")
    fit_bounds([r for r in pr if r["m"] < 300], "m < 300")

    print("\n## Joint model fits (error + opponents' charges + opponents' limits)")
    thA, nllA = fit_joint(pr)
    thB, nllB = fit_joint(pr, count=55, th0=thA)
    print(f"A (transactions only): nll={nllA:.2f}; at A's params incl. count term: {total_nll(thA, pr, count=55):.2f}")
    print(f"B (refit incl. '55 accepted were fraud'): nll={nllB:.2f}; B's params on transactions only: {total_nll(thB, pr):.2f}")
    print("error-bias by group (world A, LR tests):")
    joint_by_kind(pr, thA, lambda r: r["kind"], "type main/anc/G8")
    joint_by_kind([r for r in pr if r["kind"] != "unk"], thA, lambda r: r["kind"], "type main/anc (G1-7)")
    joint_by_kind(pr, thA, lambda r: "m>=300" if r["m"] >= 300 else "m<300", "size")
    joint_by_kind(pr, thA, lambda r: "G1-4" if r["g"] <= 4 else "G5-8", "early/late")

    late = [r for r in pr if r["g"] >= 6]
    pz = sum(1 for r in late for _, k, _ in r["inc"] if k == "Z") / (11 * len(late))
    print(f"zero-bill share on priced lines: all games {sum(1 for r in pr for _,k,_ in r['inc'] if k=='Z')/(11*len(pr)):.2f}, games 6-8 {pz:.2f} (used for EV)")
    sig_llm = [r["sig_llm"] for r in pr]
    print(f"LLM sigma per line (backed out of a): {np.round(sig_llm, 2).tolist()}")
    mbar = float(np.mean([r["m"] for r in pr]))
    extra = {"RECOMMENDED a=0.77m / b=0.90m": lambda r: (.77 * r["m"], .90 * r["m"]),
             "a=0.75m / b=q.40 (LLM sig)": lambda r: (.75 * r["m"], q_rule(.3, .4)(r)[1]),
             "a=0.78m / b=q.40 (LLM sig)": lambda r: (.78 * r["m"], q_rule(.3, .4)(r)[1]),
             "a=0.75m / b=0.90m": lambda r: (.75 * r["m"], .90 * r["m"]),
             "a=0.75m / b=0.80m": lambda r: (.75 * r["m"], .80 * r["m"]),
             "a=0.75m / b=0.75m": lambda r: (.75 * r["m"], .75 * r["m"]),
             "a=0.72m / b=0.84m": lambda r: (.72 * r["m"], .84 * r["m"]),
             "a=0.70m / b=0.70m": lambda r: (.70 * r["m"], .70 * r["m"])}
    world("A: transactions only", pr, thA, None, pz, sig_llm, mbar, extra)
    world("B: + leaderboard '55 accepted were fraud'", pr, thB, 55, pz, sig_llm, mbar, extra)

    print("\n## Sensitivity (world A unless noted): optimal a/m, b/m and EV net per line in units of m")
    variants = {
        "A joint fit": thA, "B joint fit": thB,
        "A, s=0.25": [thA[0], math.log(.25), *thA[2:]], "A, s=0.60": [thA[0], math.log(.60), *thA[2:]],
        "A, mu=-0.15 (we run low)": [-.15, *thA[1:]], "A, mu=+0.30 (we run high)": [.30, *thA[1:]],
        "A, opp a median 0.9t": [thA[0], thA[1], math.log(.9), *thA[3:]],
        "A, opp a median 0.6t": [thA[0], thA[1], math.log(.6), *thA[3:]],
        "A, opp b lenient (+0.3)": [*thA[:5], thA[5] + .3, thA[6]],
        "A, opp b strict (-0.3)": [*thA[:5], thA[5] - .3, thA[6]],
    }
    print(f"{'variant':28s} a*/m  b*/m  cur q.30/.40  .77/.90  .75/.80  .72/.84  .80/.80  opt")
    for k, v in variants.items():
        o, xa2, yb2 = ev_tables(v, pz, sig_llm)
        print(f"{k:28s} {xa2:.2f}  {yb2:.2f}   {o['current q.30/q.40 (a<=b)'][4]:6.2f}      {o['RECOMMENDED a=0.77m / b=0.90m'][4]:6.2f}  {o['a=0.75m / b=0.80m'][4]:6.2f}  {o['a=0.72m / b=0.84m'][4]:6.2f}  {o['a=0.80m / b=0.80m'][4]:6.2f}  {list(o.values())[-1][4]:6.2f}")


if __name__ == "__main__":
    main()
