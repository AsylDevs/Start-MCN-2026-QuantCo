#!/usr/bin/env python3
"""Expected-value backtest: score per-line (a, b) choices in EUR against what our own transactions prove about t.

backtest.py's proxy only credits a charge as safe below a bound that our OLD live price revealed, so any change in
price level (up on known-fair lines, down on overshoot lines) shows up as 'unknown' and loses credit. This scorer
instead draws t from the interval our own transactions allow and computes the money of both roles:

  issuer:   a <= t -> a from each accepting opponent, 1.5a from each rejecting one; a > t -> a from the few that
            accept (min(a, c), c >= 4t), 0 otherwise. Accept counts: the line's own observed count at our live a for
            the zone that a was proven in, else the mean observed count of that zone over the RATE_WINDOW games
            before this one (no lookahead; FAIR_ACC / OVER_ACC only while fewer than RATE_MIN lines exist).
            Opponents adapt (games 1-9: 4.4 fair / 2.4 over accepted; games 19-27: about 7 / 6), so the
            constants alone overstate the cost of overcharging. The legacy scenario holds counts fixed within a zone. --sens also stresses higher inflated charges.
  reviewer: every rival bill we received on the line (amounts from our own transactions): x <= b -> pay x;
            x > b -> pay 1.5x if x <= t, else 0. A bill we rejected at 0 has an unknown amount above our live b;
            it is above t (that is what a rejection at 0 proves), placed at UNK x live b (a scenario parameter).

Scenarios (r_up, r_dn, unk): t given bounds [lo, hi) is log-uniform on [lo, hi); with no upper bound [lo, r_up*lo];
with no lower bound [r_dn*hi, hi). Evidence for r_up: on lines where rival bills proved t above our fair live a,
t was >= 2x our a at the median and > 1.5x on 73% of them (games 1-23), so base uses 2.0. Run --sens for all three.
Every priced line has at most one bound and that bound usually comes from our OWN live charge, so a rule fitted on
these games looks better in-sample than it will be: always read the --holdout slice (default: last 4 games).
Only alpha's own transactions are used (team rule). Never submits, never calls the key endpoint.

  python backtest_ev.py                    # live actual vs backtest/deployed.json vs backtest/last.json
  python backtest_ev.py A.json B.json ...  # compare any backtest.py outputs (their 'lines' field)
  add --sens for all priors with flat and falling overcharge acceptance, --by-type for a per-line-type breakdown, --holdout N (default 4, 0 = off),
  --strict to exit 1 when completed games are missing from the logs
"""
import argparse, json, math, random, sys
from pathlib import Path
import backtest as bt

N_OPP = 11
FAIR_ACC = 4.4   # fallback only: mean opponents accepting a fair bill of ours (games 1-9); the rest pay 1.5a
OVER_ACC = 2.4   # fallback only: mean opponents accepting a bill of ours above t
RATE_WINDOW = 10  # games before the scored one used to estimate the two acceptance rates
RATE_MIN = 5      # minimum observed lines per zone before the estimate replaces the fallback
UNK_BILL = 1.25
# scenario: (r_up, r_dn, unk) = how far t may sit above / below a one-sided bound, and where unknown rejected bills sit
PRIORS = {"base": (2.0, 0.5, UNK_BILL), "narrow": (1.5, 0.7, 1.1), "wide": (3.0, 0.35, 2.0)}


def line_data(g, live):
    """{L: {lo, hi, bills_known: [x], n_unknown, live_b}} for game g (own transactions only)."""
    import calib
    items = calib.transactions(g)
    out = {}
    tr = bt.truth(g, live, items)
    for L, t in tr.items():
        known, unk = [], 0
        for r in items:
            if r["line_item_index"] != L or r["reviewer"] != bt.TEAM:
                continue
            if r["accepted"]:
                if r["amount"] > 0: known.append(r["amount"])
            elif r["amount"] > 0:
                known.append(r["amount"] / 1.5)
            else:
                unk += 1
        acc = sum(1 for r in items if r["line_item_index"] == L and r["issuer"] == bt.TEAM and r["accepted"])
        la = live[g][L][0]
        # observed opponent behaviour at our live a, used for the zone that a was proven to be in
        zone = "fair" if la > 0 and la <= t["lo"] else "over" if la > 0 and la >= t["hi"] else None
        line_rows = [r for r in items if r["line_item_index"] == L]
        received = [r["amount"] for r in line_rows if r["issuer"] == bt.TEAM and r["accepted"]]
        out[L] = {"live_a": la, "live_income": sum(r["amount"] for r in line_rows if r["issuer"] == bt.TEAM),
                  "cap_min": max((r["amount"] for r in line_rows if r["accepted"]), default=0.0),
                  "observed_cap": min((x for x in received if x < la), default=None),
                  "lo": t["lo"], "hi": t["hi"], "known": known, "unk": unk, "live_b": live[g][L][1],
                  "zone": zone, "acc": acc, "fair_acc": acc if zone == "fair" else FAIR_ACC,
                  "over_acc": acc if zone == "over" else OVER_ACC}
    return out


def opp_rates(data, g, window=None):
    """(fair_acc, over_acc) for game g: mean observed opponent acceptances per zone over the `window` games before g."""
    window = RATE_WINDOW if window is None else window
    past = sorted(h for h in data if h < g)[-window:]
    res = []
    for zone, fallback in (("fair", FAIR_ACC), ("over", OVER_ACC)):
        v = [d["acc"] for h in past for d in data[h].values() if d.get("zone") == zone]
        res.append(sum(v) / len(v) if len(v) >= RATE_MIN else fallback)
    return tuple(res)


def fill_rates(data, window=None):
    """Replace the fallback constants on lines without an observed count of their own (in place); returns {g: rates}."""
    rates = {}
    for g in sorted(data):
        fa, oa = rates[g] = opp_rates(data, g, window)
        for d in data[g].values():
            if d.get("zone") != "fair": d["fair_acc"] = fa
            if d.get("zone") != "over": d["over_acc"] = oa
    return rates


def draw_t(d, r_up, r_dn, rng):
    lo, hi = d["lo"], d["hi"]
    if lo <= 0 and hi == math.inf:
        return 0.0  # never proven fair: treat as t = 0 (all our zero lines were consistent with that)
    L = lo if lo > 0 else r_dn * hi
    H = hi if hi < math.inf else r_up * lo
    if H <= L:
        return L
    return math.exp(rng.uniform(math.log(L), math.log(H)))


def line_ev(a, b, d, prior, n=400, seed=0, stress=False):
    inc, cost = line_ev_parts(a, b, d, prior, n, seed, stress)
    return inc - cost


def issuer_income(a, t, d, stress):
    if stress and a == d["live_a"]:
        return d["live_income"]
    if a <= t:
        return a * (d["fair_acc"] + 1.5 * (N_OPP - d["fair_acc"]))
    if not stress:
        return a * d["over_acc"]
    # Anchor at the observed inflated charge if available; otherwise start at t.
    # Stress only the upside of charging more. A lower quote gets no speculative
    # increase in acceptances. The absolute cap floor is unknown, so retain at
    # least every observed accepted payment on this line.
    anchor = d["live_a"] if d["zone"] == "over" else t
    accepted = d["over_acc"] * min(1.0, anchor / a)
    cap = d["observed_cap"]
    if cap is None:
        cap = max(4 * t, d["cap_min"], 50.0)  # same assumed absolute floor as bench/payoff_sim.py
    return accepted * min(a, cap)


def line_ev_parts(a, b, d, prior, n=400, seed=0, stress=False):
    """(expected issuer income, expected reviewer cost) for one line."""
    rng = random.Random(seed)
    r_up, r_dn, unk_mult = PRIORS[prior]
    unk_x = unk_mult * d["live_b"] if d["live_b"] > 0 else None
    tot_inc = tot_cost = 0.0
    for _ in range(n):
        t = draw_t(d, r_up, r_dn, rng)
        if stress and d["observed_cap"] is not None:
            t = min(t, d["observed_cap"] / 4)  # a known cap also bounds the fair threshold
        inc = issuer_income(a, t, d, stress) if a > 0 else 0.0
        cost = 0.0
        for x in d["known"]:
            cost += x if x <= b else (1.5 * x if x <= t else 0.0)
        if unk_x:  # rejected at 0 by us => proven above t: costs x only if a higher b would now accept it
            cost += d["unk"] * (unk_x if unk_x <= b else 0.0)
        tot_inc += inc
        tot_cost += cost
    return tot_inc / n, tot_cost / n


LINE_TYPES = [  # first match wins; keyword lists are lower-case substrings of the invoice line text
    ("travel", ("vehicle", "travel", "call-out", "callout", "attendance", "return visit", "anfahrt")),
    ("disposal", ("disposal", "haul", "skip", "waste")),
    ("diagnostics", ("diagnos", "inspection", "report", "fault", "thermal", "leak detection", "leak location", "check")),
    ("labour", ("hour", "labour", "labor", "installer", "fitter", "sundries")),
    ("device", ("laptop", "notebook", "tv", "speaker", "receiver", "amplifier", "router", "phone", "console", "monitor",
                "printer", "camera", "electronics", "appliance", "dvd")),
    ("materials", ("material", "hose", "valve", "plug", "cable", "lead", "consumable", "fitting", "glass", "pane")),
]


def line_type(text):
    t = (text or "").lower()
    for name, keys in LINE_TYPES:
        if any(k in t for k in keys):
            return name
    return "repair/other"


def descriptions():
    """{game: {line: invoice text}} from the last real submission per game in GAME_LOG.md."""
    import re
    out = {}
    for blk in re.split(r"\n(?=## Game )", bt.game_log_text()):
        m = re.match(r"## Game (\d+) - ", blk)
        ls = blk.split("\n")
        if not m or len(ls) < 2 or "status: **submitted" not in ls[1]:
            continue
        rows = {}
        for l in ls:
            if re.match(r"\| \d+ \|", l):
                c = [x.strip() for x in l.strip("|").split("|")]
                rows[int(c[0])] = c[5] if len(c) > 5 else ""
        out[int(m.group(1))] = rows
    return out


def by_type(lines_by_game, data, desc, prior="base"):
    """{type: dict(n, ev, inc, cost, over, under)} over priced lines (t proven > 0 somewhere or a > 0)."""
    res = {}
    for g, dd in data.items():
        lg = lines_by_game.get(g) or lines_by_game.get(str(g)) or {}
        for L, d in dd.items():
            a, b = (float(x) for x in (lg.get(L) or lg.get(str(L)) or (0.0, 0.0))[:2])
            if d["lo"] <= 0 and d["hi"] == math.inf and a == 0:
                continue  # never shown to be worth anything and we did not charge: no signal
            inc, cost = line_ev_parts(a, b, d, prior)
            r = res.setdefault(line_type(desc.get(g, {}).get(L, "")), dict(n=0, ev=0.0, inc=0.0, cost=0.0, over=0, under=0))
            r["n"] += 1; r["ev"] += inc - cost; r["inc"] += inc; r["cost"] += cost
            r["over"] += a > 0 and a >= d["hi"]
            r["under"] += 0 < a < d["lo"] / 1.15 or (a == 0 and d["lo"] > 0)
    return res


def evaluate(lines_by_game, data, prior="base", stress=False):
    """lines_by_game {g: {L: (a, b)}} -> (total EV, {g: EV})."""
    per = {}
    for g, dd in data.items():
        lg = lines_by_game.get(g) or lines_by_game.get(str(g)) or {}
        s = 0.0
        for L, d in dd.items():
            ab = lg.get(L) or lg.get(str(L)) or (0.0, 0.0)
            s += line_ev(float(ab[0]), float(ab[1]), d, prior, stress=stress)
        per[g] = s
    return sum(per.values()), per


def holdout_verdict(training, holdout, expected):
    """Compare per-scenario training totals and per-game holdout deltas."""
    if any(len(deltas) != expected or not deltas for deltas in holdout):
        return "INCOMPLETE HOLDOUT"
    wins_training = all(delta > 0 for delta in training)
    wins_holdout = all(sum(deltas) > 0 for deltas in holdout)
    if wins_training and wins_holdout:
        if any(sum(deltas) - max(deltas) < 0.01 for deltas in holdout):
            return "FRAGILE: best holdout game decides"
        return "WINS"
    if wins_training:
        return "in-sample only: likely overfit"
    return "holdout only: noisy, re-check" if wins_holdout else "loses"


def main():
    parser = argparse.ArgumentParser(description="Evaluate candidate replay files against alpha's settled games.")
    parser.add_argument("files", nargs="*")
    parser.add_argument("--sens", action="store_true")
    parser.add_argument("--by-type", action="store_true")
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--holdout", type=int, default=4)
    parser.add_argument("--through", type=int, help="freeze the sample at this completed game")
    args = parser.parse_args()
    live = bt.live_submissions()
    done = {x["id"] for x in bt.get("/games?completed_only=true&page_size=1000")["items"]}
    if args.through is not None:
        done = {g for g in done if g <= args.through}
    missing = bt.coverage_warning(live, done)
    if missing and args.strict:
        sys.exit(1)
    games = sorted(g for g in live if g in done and g != 0)
    if not games:
        parser.exit(message="No settled games with final submissions in this range.\n")
    data = {g: line_data(g, live) for g in games}
    rates = fill_rates(data)
    hold_n = args.holdout
    settled = sorted(g for g in done if g != 0)
    hold = settled[-hold_n:] if hold_n > 0 else []
    ins = [g for g in games if g not in hold]
    cands = {"live actual": {g: {L: (v[0], v[1]) for L, v in live[g].items()} for g in games}}
    files = args.files or [
        str(bt.BT / "deployed.json"), str(bt.BT / "last.json")]
    for f in files:
        cands[Path(f).stem] = json.loads(Path(f).read_text())["lines"]
    covered = {n: {int(g) for g in c} for n, c in cands.items()}
    for n, cg in covered.items():
        lack = [g for g in hold if g not in cg]
        if lack:
            print(f"WARNING: {n} has no replay for holdout games {lack} (stale artifact?): its holdout total is partial")
    priors = list(PRIORS) if args.sens else ["base"]
    m = {x["team_name"]: x["cells"] for x in bt.get("/matrix?page=1&game_limit=1000")["items"]}.get(bt.TEAM, [])
    fr = rates[games[-1]] if games else (FAIR_ACC, OVER_ACC)
    print(f"EV backtest, games {games}; real leaderboard net for these games: "
          f"{sum(m[g - 1] for g in games if g - 1 < len(m)):+.0f}")
    print(f"opponent acceptance (window {RATE_WINDOW} games before game {games[-1] if games else '-'}): "
          f"fair {fr[0]:.1f}/{N_OPP}, over {fr[1]:.1f}/{N_OPP}; holdout = last {len(hold)} games {hold}")
    res = {}
    scenarios = {prior + (" / stress" if stress else ""): (prior, stress)
                 for prior in priors for stress in ([False, True] if args.sens else [False])}
    for p, (prior, stress) in scenarios.items():
        print(f"-- scenario {p} (r_up, r_dn, unk = {PRIORS[prior]})")
        for name, lines in cands.items():
            tot, per = evaluate(lines, data, prior, stress)
            res[(p, name)] = per
            sl = lambda gs: sum(per[g] for g in gs if g in per)
            print(f"{name:>28}: {tot:+9.0f}  [in-sample {sl(ins):+8.0f} | holdout {sl(hold):+7.0f}]  | "
                  + " ".join(f"g{g}:{per[g]:+.0f}" for g in games))
        if p == priors[0]:
            print(f"{'real leaderboard':>28}: {sum(m[g - 1] for g in games):+9.0f}  | " + " ".join(f"g{g}:{m[g - 1]:+.0f}" for g in games))
    names = [n for n in cands if n != "live actual"]
    if len(names) >= 2 and hold:
        base = names[0]
        print(f"-- verdict vs {base} (same games; must win in-sample AND on the holdout in every scenario)")
        for n in names[1:]:
            common = sorted(covered[n] & covered[base] & set(games))
            ci, ch = [g for g in common if g in ins], [g for g in common if g in hold]
            training = {p: sum(res[p, n][g] - res[p, base][g] for g in ci) for p in scenarios}
            held = {p: [res[p, n][g] - res[p, base][g] for g in ch] for p in scenarios}
            verdict = holdout_verdict(training.values(), held.values(), hold_n)
            if verdict == "WINS" and not args.sens:
                verdict = "base scenario only: run --sens"
            print(f"  {n:>26}: " + " | ".join(f"{p} {training[p]:+.0f} / {sum(held[p]):+.0f}" for p in scenarios)
                  + f"  -> {verdict} (in-sample / holdout delta, {len(ci)} / {len(ch)} games)")
    if args.by_type:
        desc = descriptions()
        print("-- by line type (base scenario): n lines | EV | issuer income | reviewer cost | a >= proven max | a < proven min/1.15")
        for name, lines in cands.items():
            print(f"  {name}")
            for t, r in sorted(by_type(lines, data, desc).items(), key=lambda kv: kv[1]["ev"]):
                print(f"    {t:13} n={r['n']:3} EV {r['ev']:+8.0f} | inc {r['inc']:8.0f} | cost {r['cost']:8.0f} | over {r['over']:2} | under {r['under']:2}")


if __name__ == "__main__":
    main()
