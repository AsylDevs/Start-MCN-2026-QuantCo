#!/usr/bin/env python3
"""Expected-value backtest: score per-line (a, b) choices in EUR against what our own transactions prove about t.

backtest.py's proxy only credits a charge as safe below a bound that our OLD live price revealed, so any change in
price level (up on known-fair lines, down on overshoot lines) shows up as 'unknown' and loses credit. This scorer
instead draws t from the interval our own transactions allow and computes the money of both roles:

  issuer:   a <= t -> a from each accepting opponent, 1.5a from each rejecting one; a > t -> a from the few that
            accept (min(a, c), c >= 4t), 0 otherwise. Accept counts: the line's own observed count at our live a for the zone that a was proven in, else pooled (FAIR_ACC, OVER_ACC).
  reviewer: every rival bill we received on the line (amounts from our own transactions): x <= b -> pay x;
            x > b -> pay 1.5x if x <= t, else 0. A bill we rejected at 0 has an unknown amount above our live b;
            it is above t (that is what a rejection at 0 proves), placed at UNK_BILL x live b.

t prior given bounds [lo, hi): log-uniform on [lo, hi); with no upper bound [lo, R_UP*lo]; with no lower bound
[R_DN*hi, hi). Run with --sens to see results under wider/narrower priors.
Only alpha's own transactions are used (team rule). Never submits, never calls the key endpoint.

  python backtest_ev.py                    # live actual vs backtest/deployed.json vs backtest/last.json
  python backtest_ev.py A.json B.json ...  # compare any backtest.py outputs (their 'lines' field)
"""
import json, math, random, sys
from pathlib import Path
import backtest as bt

N_OPP = 11
FAIR_ACC = 4.4   # mean opponents accepting a fair bill of ours (games 1-9); the rest reject and pay 1.5a
OVER_ACC = 2.4   # mean opponents accepting a bill of ours above t
UNK_BILL = 1.25
PRIORS = {"base": (1.5, 0.5), "narrow": (1.25, 0.7), "wide": (2.0, 0.35)}


def tx(g):
    items, p = [], 1
    while True:
        d = bt.get(f"/transactions?game_id={g}&team={bt.TEAM}&page={p}")
        items += d["items"]
        if p >= d["total_pages"]:
            return items
        p += 1


def line_data(g, live):
    """{L: {lo, hi, bills_known: [x], n_unknown, live_b}} for game g (own transactions only)."""
    items, out = tx(g), {}
    tr = bt.truth(g, live)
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
        fair_acc = acc if la > 0 and la <= t["lo"] else FAIR_ACC
        over_acc = acc if la > 0 and la >= t["hi"] else OVER_ACC
        out[L] = {"lo": t["lo"], "hi": t["hi"], "known": known, "unk": unk, "live_b": live[g][L][1],
                  "fair_acc": fair_acc, "over_acc": over_acc}
    return out


def draw_t(d, r_up, r_dn, rng):
    lo, hi = d["lo"], d["hi"]
    if lo <= 0 and hi == math.inf:
        return 0.0  # never proven fair: treat as t = 0 (all our zero lines were consistent with that)
    L = lo if lo > 0 else r_dn * hi
    H = hi if hi < math.inf else r_up * lo
    if H <= L:
        return L
    return math.exp(rng.uniform(math.log(L), math.log(H)))


def line_ev(a, b, d, prior, n=400, seed=0):
    rng = random.Random(seed)
    r_up, r_dn = PRIORS[prior]
    unk_x = UNK_BILL * d["live_b"] if d["live_b"] > 0 else None
    tot = 0.0
    for _ in range(n):
        t = draw_t(d, r_up, r_dn, rng)
        inc = 0.0
        if a > 0:
            inc = a * (d["fair_acc"] + 1.5 * (N_OPP - d["fair_acc"])) if a <= t else a * d["over_acc"]
        cost = 0.0
        for x in d["known"]:
            cost += x if x <= b else (1.5 * x if x <= t else 0.0)
        if unk_x:  # rejected at 0 by us => proven above t: costs x only if a higher b would now accept it
            cost += d["unk"] * (unk_x if unk_x <= b else 0.0)
        tot += inc - cost
    return tot / n


def evaluate(lines_by_game, data, prior="base"):
    """lines_by_game {g: {L: (a, b)}} -> (total EV, {g: EV})."""
    per = {}
    for g, dd in data.items():
        lg = lines_by_game.get(g) or lines_by_game.get(str(g)) or {}
        s = 0.0
        for L, d in dd.items():
            ab = lg.get(L) or lg.get(str(L)) or (0.0, 0.0)
            s += line_ev(float(ab[0]), float(ab[1]), d, prior)
        per[g] = s
    return sum(per.values()), per


def main():
    live = bt.live_submissions()
    done = {x["id"] for x in bt.get("/games?completed_only=true&page_size=1000")["items"]}
    games = sorted(g for g in live if g in done and g != 0)
    data = {g: line_data(g, live) for g in games}
    cands = {"live actual": {g: {L: (v[0], v[1]) for L, v in live[g].items()} for g in games}}
    files = [a for a in sys.argv[1:] if not a.startswith("--")] or [str(bt.BT / "deployed.json"), str(bt.BT / "last.json")]
    for f in files:
        cands[Path(f).stem] = json.loads(Path(f).read_text())["lines"]
    priors = list(PRIORS) if "--sens" in sys.argv else ["base"]
    m = {x["team_name"]: x["cells"] for x in bt.get("/matrix?page=1&game_limit=1000")["items"]}.get(bt.TEAM, [])
    print(f"EV backtest, games {games}; real leaderboard net for these games: "
          f"{sum(m[g - 1] for g in games if g - 1 < len(m)):+.0f}")
    for p in priors:
        print(f"-- prior {p} (R_UP, R_DN = {PRIORS[p]})")
        for name, lines in cands.items():
            tot, per = evaluate(lines, data, p)
            print(f"{name:>28}: {tot:+9.0f}  | " + " ".join(f"g{g}:{per[g]:+.0f}" for g in games))
        if p == "base":
            print(f"{'real leaderboard':>28}: {sum(m[g - 1] for g in games):+9.0f}  | " + " ".join(f"g{g}:{m[g - 1]:+.0f}" for g in games))


if __name__ == "__main__":
    main()
