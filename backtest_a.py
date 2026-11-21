#!/usr/bin/env python3
"""What would a lower charge (a * k) have earned? Uses ONLY alpha's own transactions.

Per line, own bounds on t: our bill rejected with 1.5a -> a <= t; rejected at 0 -> a > t; a rival bill we
rejected and paid 1.5x on -> x <= t. For a' = k*a (k <= 1) every reviewer that accepted a also accepts a'.
A reviewer that rejected a may accept or reject a'; both are counted (min / max).
  a' <= lo (fair):  accepted -> a';  rejected-before -> a' (if it now accepts) .. 1.5a' (if it still rejects)
  a' >= hi (above t): accepted -> a'; rejected-before -> 0 .. a'
  unknown: between the two cases.
  python backtest_a.py
"""
import math
from calibrate import TEAM, get, txns
from backtest_b import our_ab

GRID = [1.0, 0.9, 0.8, 0.7, 0.6]


def main():
    ours = our_ab()
    games = [x["id"] for x in get("/games?completed_only=true&page_size=1000")["items"] if x["id"]]
    tot = {k: [0.0, 0.0] for k in GRID}
    for g in sorted(games):
        tx = txns(g)
        for line, (a, b) in ours.get(g, {}).items():
            if a <= 0:
                continue
            rs = [t for t in tx if t["line_item_index"] == line]
            mine = [t for t in rs if t["issuer"] == TEAM]
            lo, hi = 0.0, math.inf
            for t in rs:
                if t["accepted"]:
                    continue
                if t["issuer"] == TEAM:
                    lo, hi = (max(lo, a), hi) if t["amount"] > 0 else (lo, min(hi, a))
                elif t["amount"] > 0:
                    lo = max(lo, t["amount"] / 1.5)
            n_acc = sum(t["accepted"] for t in mine)
            n_rej = len(mine) - n_acc
            for k in GRID:
                ap = k * a
                if k == 1.0:
                    actual = sum(t["amount"] for t in mine)
                    lo_i = hi_i = actual
                elif ap <= lo:
                    lo_i, hi_i = (n_acc + n_rej) * ap, n_acc * ap + n_rej * 1.5 * ap
                elif ap >= hi:
                    lo_i, hi_i = n_acc * ap, (n_acc + n_rej) * ap
                else:
                    lo_i, hi_i = n_acc * ap, n_acc * ap + n_rej * 1.5 * ap
                tot[k][0] += lo_i
                tot[k][1] += hi_i
    print(f"games {games[0]}-{games[-1]}, own transactions only; issuer income for charge a x k")
    for k in GRID:
        print(f"k={k}: income {tot[k][0]:9.0f} .. {tot[k][1]:9.0f}")


if __name__ == "__main__":
    main()
