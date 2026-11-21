#!/usr/bin/env python3
"""What would a stricter acceptance limit (b * k) have saved? Uses ONLY alpha's own transactions.

For each rival bill x we ACCEPTED (we paid x) and each k < 1, if x > k*b the bill would have been rejected:
  x <= lo  (t >= lo, proven by a fair rejection we saw)   -> we would pay 1.5x instead of x: cost +0.5x
  x >= hi  (t < hi, proven by our own bill rejected at 0)   -> we would pay 0 instead of x:   saving x
  otherwise unknown: worst case fair (+0.5x), best case fraud (-x); both are reported.
Bills we rejected are unaffected by lowering b. Our b per line comes from GAME_LOG.md (final submission).

  python backtest_b.py
"""
import math
import re
from pathlib import Path

from calibrate import TEAM, get, txns

ROOT = Path(__file__).parent
GRID = [1.0, 0.9, 0.8, 0.7, 0.6, 0.5]


def our_ab():
    """{game: {line: (a, b)}} from the last final submission per game in GAME_LOG.md."""
    out = {}
    for blk in re.split(r"\n(?=## Game )", (ROOT / "GAME_LOG.md").read_text(encoding="utf8")):
        m = re.match(r"## Game (\d+) - ", blk)
        if not m or "status: **submitted" not in blk or "PHASE-1" in blk.split("\n")[1]:
            continue
        out[int(m.group(1))] = {int(r[1]): (float(r[2]), float(r[3])) for r in
                                re.findall(r"^\| ((\d+)) \| ([\d.]+) \| ([\d.]+) \|", blk, re.M)}
    return out


def main():
    ours = our_ab()
    games = [x["id"] for x in get("/games?completed_only=true&page_size=1000")["items"] if x["id"]]
    res = {k: [0.0, 0.0, 0.0, 0.0] for k in GRID}  # saved (known fraud), extra (known fair), unknown amount, n unknown
    for g in sorted(games):
        tx = txns(g)
        for line, (a, b) in ours.get(g, {}).items():
            if b <= 0:
                continue
            rs = [t for t in tx if t["line_item_index"] == line]
            lo, hi = 0.0, math.inf
            for t in rs:
                if t["accepted"]:
                    continue
                if t["issuer"] == TEAM:
                    if t["amount"] > 0:
                        lo = max(lo, a)
                    else:
                        hi = min(hi, a)
                elif t["amount"] > 0:
                    lo = max(lo, t["amount"] / 1.5)
            accepted = [t["amount"] for t in rs if t["reviewer"] == TEAM and t["accepted"] and t["amount"] > 0]
            for k in GRID:
                for x in accepted:
                    if x <= k * b:
                        continue
                    if x <= lo:
                        res[k][1] += 0.5 * x
                    elif x >= hi:
                        res[k][0] += x
                    else:
                        res[k][2] += x
                        res[k][3] += 1
    print(f"games {games[0]}-{games[-1]}, own transactions only (team {TEAM})")
    print("k     saved(fraud)  extra(fair)   unknown   net best    net worst")
    for k in GRID:
        s, e, u, n = res[k]
        print(f"{k:<4} {s:12.0f} {e:12.0f} {u:9.0f} ({n:.0f})  {s - e + u:9.0f}  {s - e - 0.5 * u:9.0f}")
    print("net = money saved vs k=1.0; best treats unknown bills as inflated, worst as fair.")


if __name__ == "__main__":
    main()
