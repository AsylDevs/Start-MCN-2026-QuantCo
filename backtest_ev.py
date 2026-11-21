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
  add --sens for prior sensitivity, --by-type for a per-line-type breakdown,
  --a-mult to score the live (a, b) with a x m (capped at b; c2f.py C2F_A_FINAL_MULT) and b x m,
  --unk-worst to place every bill we rejected at 0 just above max(live b, t) (worst case for raising b)
"""
import json, math, random, sys
from pathlib import Path
import backtest as bt

N_OPP = 11
FAIR_ACC = 4.4   # mean opponents accepting a fair bill of ours (games 1-9); the rest reject and pay 1.5a
OVER_ACC = 2.4   # mean opponents accepting a bill of ours above t
UNK_BILL = 1.25
UNK_WORST = "--unk-worst" in sys.argv  # a bill rejected at 0 proves x > live b and x > t; worst case: just above both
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
    inc, cost = line_ev_parts(a, b, d, prior, n, seed)
    return inc - cost


def line_ev_parts(a, b, d, prior, n=400, seed=0):
    """(expected issuer income, expected reviewer cost) for one line."""
    rng = random.Random(seed)
    r_up, r_dn = PRIORS[prior]
    tot_inc = tot_cost = 0.0
    for _ in range(n):
        t = draw_t(d, r_up, r_dn, rng)
        inc = 0.0
        if a > 0:
            inc = a * (d["fair_acc"] + 1.5 * (N_OPP - d["fair_acc"])) if a <= t else a * d["over_acc"]
        cost = 0.0
        for x in d["known"]:
            cost += x if x <= b else (1.5 * x if x <= t else 0.0)
        if d["unk"] and d["live_b"] > 0:  # rejected at 0 by us => proven above t: costs x only if a higher b accepts it
            unk_x = 1.02 * max(d["live_b"], t) if UNK_WORST else UNK_BILL * d["live_b"]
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
    for blk in re.split(r"\n(?=## Game )", (bt.ROOT / "GAME_LOG.md").read_text()):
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
    if "--a-mult" in sys.argv:
        base = cands["live actual"]
        recent = [g for g in games if g >= max(games) - 5]
        print(f"-- multipliers on live actual (delta EV vs live; all games | last 6 games {recent}); "
              f"unknown bills {'worst case' if UNK_WORST else f'at {UNK_BILL} x live b'}")
        for p in priors:
            for kind in ("a", "b"):
                row = []
                for mult in (1.05, 1.1, 1.15, 1.2, 1.3):
                    lines = {g: {L: ((min(a * mult, b) if b > 0 else a * mult), b) if kind == "a" else (a, b * mult)
                                 for L, (a, b) in base[g].items()} for g in games}
                    d_all = evaluate(lines, data, p)[0] - evaluate(base, data, p)[0]
                    d_rec = sum(evaluate(lines, data, p)[1][g] - evaluate(base, data, p)[1][g] for g in recent)
                    row.append(f"x{mult}: {d_all:+7.0f} | {d_rec:+7.0f}")
                print(f"  {p:6} {kind}  " + "   ".join(row))
    if "--by-type" in sys.argv:
        desc = descriptions()
        print("-- by line type (base prior): n lines | EV | issuer income | reviewer cost | a >= proven max | a < proven min/1.15")
        for name, lines in cands.items():
            print(f"  {name}")
            for t, r in sorted(by_type(lines, data, desc).items(), key=lambda kv: kv[1]["ev"]):
                print(f"    {t:13} n={r['n']:3} EV {r['ev']:+8.0f} | inc {r['inc']:8.0f} | cost {r['cost']:8.0f} | over {r['over']:2} | under {r['under']:2}")


if __name__ == "__main__":
    main()
