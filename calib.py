#!/usr/bin/env python3
"""Closed-loop price-level calibration from alpha's own transactions.

Problem it fixes: the LLM's price level drifts with prompt, model and case mix. Games 1-12 we charged above t on 58% of
priced lines (too high); games 16-20 on 11%, with t proven >= 2x our charge on the median line and 29.7k paid in 1.5x
penalties for rejecting fair rival bills (too low). Hand-tuned multipliers chased this one game late.

Model: per priced line, e = log(t / x1), where x1 is what the pipeline would submit uncalibrated (k = 1) and
e ~ N(mu, S). Each completed game gives interval bounds on t from our OWN transactions only (team rule):
  - our bill rejected with 1.5a paid  -> t >= a      - our bill rejected at 0 -> t < a
  - a rival bill we rejected and paid 1.5x on -> t >= x
mu is the MAP estimate over the last WINDOW games (interval-censored likelihood, S fixed), with a prior centred on
"the uncalibrated pipeline is already calibrated", so no data means k = 1. Then
  a = k_a * a1 with P(t < a) = P_A (0.30, the charge quantile we already use)
  b = k_b * b1 with P(t < b) = P_B (1/3, payoff-optimal: rejecting a fair bill costs 1.5x, accepting fraud 1x)
i.e. log k = mu + S * Phi^-1(P), fitted separately against the a1 and b1 references.

Reference x1 for a past game: the replay of the CURRENT config on that game at k = 1 (backtest/deployed.json, written
by switch.py), so a model or prompt switch does not inherit the old config's bias; for games played after that replay
was made, the live a / k_used of the same model.

  python calib.py update            # refresh calib.json (the daemon does this after every game)
  python calib.py show              # print the current factors
  python calib.py backtest IN.json OUT.json   # sequential no-lookahead replay on a backtest.py output
"""
import json, math, os, re, sys, time, urllib.request
from pathlib import Path
from statistics import NormalDist

ROOT = Path(__file__).parent
API = "https://c2f.public.quantco.cloud/leaderboard/api"
TEAM = "alpha"
STATE = ROOT / "calib.json"
TX_CACHE = ROOT / "runs" / "tx"
REF = Path(os.environ.get("C2F_CALIB_REF", ROOT / "backtest" / "deployed.json"))

S = float(os.environ.get("C2F_CALIB_SIGMA", "0.6"))        # spread of log(t / estimate)
WINDOW = int(os.environ.get("C2F_CALIB_WINDOW", "12"))      # games
PRIOR_SD = float(os.environ.get("C2F_CALIB_PRIOR_SD", "0.15"))  # how far k may move from 1; the main robustness knob
P_A = float(os.environ.get("C2F_CALIB_PA", "0.30"))
P_B = float(os.environ.get("C2F_CALIB_PB", str(1 / 3)))
MIN_N = int(os.environ.get("C2F_CALIB_MIN_N", "20"))  # fewer observed lines than this -> load() returns k = 1 (no data, no change)
K_MIN, K_MAX = float(os.environ.get("C2F_CALIB_KMIN", "0.8")), float(os.environ.get("C2F_CALIB_KMAX", "1.5"))
N = NormalDist()


# --- data (own transactions only) ---------------------------------------------------------------------------------
def _get(path):
    with urllib.request.urlopen(API + path, timeout=15) as r:
        return json.load(r)


def transactions(g):
    """alpha's own transactions for a completed game (cached: completed games never change)."""
    f = TX_CACHE / f"tx_{g}.json"
    if f.exists():
        return json.loads(f.read_text())
    items, p = [], 1
    while True:
        d = _get(f"/transactions?game_id={g}&team={TEAM}&page={p}")
        items += d["items"]
        if p >= d["total_pages"]:
            break
        p += 1
    if items:  # never cache an empty answer (results not published yet)
        TX_CACHE.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(items))
    return items


def completed_games():
    return sorted(x["id"] for x in _get("/games?completed_only=true&page_size=1000")["items"] if x["id"] != 0)


def bounds(items, live_lines):
    """{line: (lo, hi)} on t. live_lines {line: (a, b)} = what we actually submitted."""
    out = {}
    for L in {r["line_item_index"] for r in items}:
        a = live_lines.get(L, (0.0, 0.0))[0]
        lo, hi = 0.0, math.inf
        for r in items:
            if r["line_item_index"] != L or r["accepted"]:
                continue
            if r["issuer"] == TEAM and a > 0:
                if r["amount"] > 0:
                    lo = max(lo, a)
                else:
                    hi = min(hi, a)
            elif r["reviewer"] == TEAM and r["amount"] > 0:
                lo = max(lo, r["amount"] / 1.5)
        if lo > 0 or hi < math.inf:
            out[L] = (lo, hi)
    return out


def live_log(path=ROOT / "GAME_LOG.md"):
    """{game: {"model", "k_a", "k_b", "lines": {L: (a, b)}}} from the last FINAL submission per game."""
    out = {}
    for blk in re.split(r"\n(?=## Game )", path.read_text()):
        m = re.match(r"## Game (\d+) - ", blk)
        ls = blk.split("\n")
        if not m or len(ls) < 2 or "status: **submitted" not in ls[1]:
            continue
        mm, ka, kb = re.search(r"model `([^`]+)`", ls[1]), re.search(r"k_a=([\d.]+)", ls[1]), re.search(r"k_b=([\d.]+)", ls[1])
        rows = {}
        for l in ls:
            if re.match(r"\| \d+ \|", l):
                c = [x.strip() for x in l.strip("|").split("|")]
                rows[int(c[0])] = (float(c[1]), float(c[2]))
        out[int(m.group(1))] = {"model": mm.group(1) if mm else "", "k_a": float(ka.group(1)) if ka else 1.0,
                                "k_b": float(kb.group(1)) if kb else 1.0, "lines": rows}
    return out


# --- fit ----------------------------------------------------------------------------------------------------------
def observations(games, ref, bnds):
    """ref {g: {L: (a1, b1)}}, bnds {g: {L: (lo, hi)}} -> (obs_a, obs_b): lists of (log lo/x1, log hi/x1)."""
    oa, ob = [], []
    for g in games:
        for L, (lo, hi) in bnds.get(g, {}).items():
            a1, b1 = ref.get(g, {}).get(L, (0.0, 0.0))
            for x1, obs in ((a1, oa), (b1, ob)):
                if x1 > 0:
                    obs.append((math.log(lo / x1) if lo > 0 else -math.inf, math.log(hi / x1) if hi < math.inf else math.inf))
    return oa, ob


def fit_mu(obs, prior_mu, s=None, prior_sd=None):
    """MAP of mu for e ~ N(mu, s) from interval-censored observations, normal prior N(prior_mu, prior_sd)."""
    s, prior_sd = s or S, prior_sd or PRIOR_SD
    best, best_ll = prior_mu, -math.inf
    for i in range(-250, 251):  # grid centred on the prior: no data -> mu = prior_mu exactly -> k = 1
        mu = prior_mu + i / 100
        ll = -0.5 * ((mu - prior_mu) / prior_sd) ** 2
        for lo, hi in obs:
            p = (N.cdf((hi - mu) / s) if hi < math.inf else 1.0) - (N.cdf((lo - mu) / s) if lo > -math.inf else 0.0)
            ll += math.log(max(p, 1e-12))
        if ll > best_ll:
            best, best_ll = mu, ll
    return best


def factors(oa, ob, s=None, prior_sd=None, p_a=None, p_b=None):
    """(k_a, k_b, mu_a, mu_b). The prior mean makes k = 1 when there is no data."""
    s = s or S
    za, zb = N.inv_cdf(p_a or P_A), N.inv_cdf(p_b or P_B)
    mu_a, mu_b = fit_mu(oa, -s * za, s, prior_sd), fit_mu(ob, -s * zb, s, prior_sd)
    clamp = lambda k: min(max(k, K_MIN), K_MAX)
    return clamp(math.exp(mu_a + s * za)), clamp(math.exp(mu_b + s * zb)), mu_a, mu_b


# --- live -----------------------------------------------------------------------------------------------------------
def reference(model, log, cfg=None):
    """{g: {L: (a1, b1)}}: replay of the current config (REF) where its cfg matches `cfg` exactly (or, without `cfg`,
    the model). With no matching replay it returns {} (k = 1); live a / k_used of the same model only extends a matching
    replay to games played after it was made."""
    ref = {}
    # the shared baseline first, then a per-model replay (backtest/deployed-<model>.json, written by
    # backtest.py --save-deployed), so a runner on another model than the team default still has a matching reference
    cands = [REF] + ([REF.with_name(f"deployed-{model}.json")] if "C2F_CALIB_REF" not in os.environ else [])
    for path in cands:
        try:
            d = json.loads(path.read_text())
        except FileNotFoundError:
            continue
        except Exception as e:
            print(f"calib: unreadable reference replay {path.name} ({e!r})")
            continue
        ok = d.get("cfg") == json.loads(json.dumps(cfg)) if cfg else d.get("cfg", {}).get("model") == model
        if ok:
            ref = {int(g): {int(L): (float(v[0]), float(v[1])) for L, v in lines.items()} for g, lines in d["lines"].items()}
            break
    else:
        print(f"calib: no reference replay matches this config ({', '.join(p.name for p in cands)}); "
              "run switch.py (or backtest.py --save-deployed) to refresh it")
    if not ref:
        # No replay matches this config: live a / k_used lines come from mixed configs and would be fitted as if they
        # were the current one (the VM sat at k 0.80 / 0.80 for this reason). No reference -> no observations -> k = 1.
        return ref
    for g, e in log.items():  # games played after the replay was made: live a / k_used of the same model
        if g not in ref and e["model"] == model:
            ref[g] = {L: (a / e["k_a"], b / e["k_b"]) for L, (a, b) in e["lines"].items()}
    return ref


def update(model, cfg=None, window=None):
    window = window or WINDOW
    log = live_log()
    done = [g for g in completed_games() if g in log]
    ref = reference(model, log, cfg)
    games = [g for g in done if g in ref][-window:]
    bnds = {g: bounds(transactions(g), log[g]["lines"]) for g in games}
    oa, ob = observations(games, ref, bnds)
    k_a, k_b, mu_a, mu_b = factors(oa, ob)
    state = {"model": model, "k_a": round(k_a, 3), "k_b": round(k_b, 3), "mu_a": mu_a, "mu_b": mu_b,
             "n_a": len(oa), "n_b": len(ob), "games": games, "through_game": max(done) if done else 0,
             "sigma": S, "window": window, "p_a": P_A, "p_b": P_B, "updated": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime())}
    tmp = STATE.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=1))
    os.replace(tmp, STATE)  # atomic: play() may read it at any moment
    return state


def load(model):
    """(k_a, k_b) for this model from calib.json, (1, 1) if missing, for another model, or unreadable."""
    try:
        st = json.loads(STATE.read_text())
        if st.get("model") == model:
            if min(st.get("n_a", 0), st.get("n_b", 0)) < MIN_N:  # a handful of lines (e.g. a new model) must not move the level
                print(f"calib: n_a {st.get('n_a', 0)} / n_b {st.get('n_b', 0)} < {MIN_N}, using k = 1")
                return 1.0, 1.0, st
            return float(st["k_a"]), float(st["k_b"]), st
    except Exception:
        pass
    return 1.0, 1.0, None


# --- backtest -------------------------------------------------------------------------------------------------------
def backtest(src, dst, window=None, s=None, prior_sd=None, p_a=None, p_b=None):
    """Sequential replay: game g is scaled by factors fitted on games before g only (no lookahead). Bounds come from
    the real live outcomes; the reference is the replayed config itself (as if it had been live all along)."""
    window = window or WINDOW
    d = json.loads(Path(src).read_text())
    ref = {int(g): {int(L): (float(v[0]), float(v[1])) for L, v in lines.items()} for g, lines in d["lines"].items()}
    log = live_log()
    games = sorted(g for g in ref if g in log)
    bnds = {g: bounds(transactions(g), log[g]["lines"]) for g in games}
    out, ks = {}, {}
    for g in games:
        past = [h for h in games if h < g][-window:]
        k_a, k_b, *_ = factors(*observations(past, ref, bnds), s=s, prior_sd=prior_sd, p_a=p_a, p_b=p_b)
        ks[g] = (round(k_a, 3), round(k_b, 3))
        out[g] = {L: apply(a1, b1, k_a, k_b) for L, (a1, b1) in ref[g].items()}
    d["lines"], d["calib"] = out, ks
    Path(dst).write_text(json.dumps(d, indent=1))
    return ks


def apply(a, b, k_a, k_b):
    """Scale one line's (a, b); keep a <= b on priced lines, zero lines stay zero."""
    a, b = a * k_a, b * k_b
    if b > 0:
        a = min(a, b)
    return round(a, 2), round(b, 2)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "show"
    model = os.environ.get("OPENAI_MODEL", "gpt-5.6-luna")
    if cmd == "update":
        print(json.dumps(update(model), indent=1))
    elif cmd == "backtest":
        for g, k in backtest(sys.argv[2], sys.argv[3]).items():
            print(f"g{g}: k_a {k[0]:.2f}  k_b {k[1]:.2f}")
    else:
        print(load(model))
