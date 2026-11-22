"""Replay a fixed 5% issuer markup against alpha's settled matchups."""
import argparse
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

import backtest as bt
from backtest_ev import N_OPP
import calib
from payoff_bounds import line_bounds


def marked_up(price):
    return float((Decimal(str(price)) * Decimal("1.05")).quantize(Decimal(".01"), rounding=ROUND_HALF_UP))


def replay(live, rows):
    grouped = defaultdict(list)
    for row in rows:
        grouped[row["line_item_index"]].append(row)
    if not live or grouped.keys() != live.keys():
        raise ValueError("final submission and settlement indices differ")
    lower = upper = 0.0
    for index, (charge, limit, _) in live.items():
        old = charge, limit
        new = marked_up(charge), limit
        (lo, hi), _ = line_bounds(old, new, old, grouped[index], expected_opponents=N_OPP)
        lower += lo
        upper += hi
    return lower, upper


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("games", type=int, nargs="+")
    args = parser.parse_args()
    completed = set(calib.completed_games())
    live = bt.live_submissions()
    for game in args.games:
        if game not in completed or game not in live:
            parser.error(f"game {game} needs a completed settlement and final submission")
    results = {g: replay(live[g], calib.transactions(g)) for g in args.games}
    for game, (lo, hi) in results.items():
        print(f"Game {game}: [{lo:+,.2f}, {hi:+,.2f}] EUR")
    print(f"Total: [{sum(v[0] for v in results.values()):+,.2f}, "
          f"{sum(v[1] for v in results.values()):+,.2f}] EUR")


if __name__ == "__main__":
    main()
