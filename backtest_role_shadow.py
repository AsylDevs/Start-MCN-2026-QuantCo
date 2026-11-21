"""Score prospective role-v1 quotes from the successful final submission of each game."""
import argparse
import json
import math

import backtest as bt
import backtest_ev as ev
import calib
from line_policy import VERSION
from payoff_bounds import line_bounds


def recorded(text):
    result = {}
    prefix = f"- role shadow: {VERSION} "
    for g, lines in bt.final_log_blocks(text):
        result.pop(g, None)
        # Metadata belongs to this submission, before the line table.
        for line in lines[2:]:
            if line.startswith("- lines:"):
                break
            if line.startswith(prefix):
                context, prices = line[len(prefix):].split(" ", 1)
                result[g] = (context, {int(k): tuple(v) for k, v in json.loads(prices).items()})
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--from-game", type=int, required=True)
    p.add_argument("--through", type=int, required=True)
    args = p.parse_args()
    if not 1 <= args.from_game <= args.through:
        p.error("invalid game range")
    games = range(args.from_game, args.through + 1)
    text = bt.game_log_text()
    live, shadow = bt.live_submissions(text), recorded(text)
    done = set(calib.completed_games())
    missing = [g for g in games if g not in done or g not in live or g not in shadow]
    if missing:
        p.exit(1, f"Incomplete prospective block; missing settled shadow records: {missing}\n")
    if len({shadow[g][0] for g in games}) != 1:
        p.exit(1, "Pricing context changed during the block. Score contexts separately.\n")
    history = {g: ev.line_data(g, live) for g in sorted(live) if 0 < g <= args.through and g in done}
    ev.fill_rates(history)
    total_low = total_high = net = 0.0
    issuer_low = issuer_high = reviewer_low = reviewer_high = 0.0
    changed_games = 0
    for g in games:
        _, prices = shadow[g]
        if set(prices) != set(live[g]) or any(len(v) != 2 or not all(math.isfinite(x) for x in v) or not 0 <= v[0] <= v[1]
                                              for v in prices.values()):
            p.exit(1, f"Invalid or incomplete quote for game {g}\n")
        rows = calib.transactions(g)
        if {r["line_item_index"] for r in rows} != set(prices):
            p.exit(1, f"Settlement and invoice indices differ for game {g}\n")
        low = high = 0.0
        changes = 0
        for line, new in prices.items():
            old = live[g][line][:2]
            own_rows = [r for r in rows if r["line_item_index"] == line]
            issuer, reviewer = line_bounds(old, new, old, own_rows, expected_opponents=ev.N_OPP)
            low += issuer[0] + reviewer[0]
            high += issuer[1] + reviewer[1]
            issuer_low += issuer[0]
            issuer_high += issuer[1]
            reviewer_low += reviewer[0]
            reviewer_high += reviewer[1]
            changes += new != old
        settled = sum(r["amount"] if r["issuer"] == bt.TEAM else -r["amount"] for r in rows)
        print(f"game {g}: actual {settled:+.2f}, changes {changes}, compatible gain [{low:+.2f}, {high:+.2f}]")
        changed_games += changes > 0
        total_low += low
        total_high += high
        net += settled
    print(f"{changed_games}/{len(games)} games changed; actual net {net:+.2f}; gain [{total_low:+.2f}, {total_high:+.2f}]")
    print(f"Issuer receipt change [{issuer_low:+.2f}, {issuer_high:+.2f}], "
          f"insurer savings [{reviewer_low:+.2f}, {reviewer_high:+.2f}]")
    data = {g: history[g] for g in games}
    for prior in ev.PRIORS:
        for stress in (False, True):
            _, baseline = ev.evaluate(live, data, prior, stress)
            _, candidate = ev.evaluate({g: shadow[g][1] for g in games}, data, prior, stress)
            deltas = [candidate[g] - baseline[g] for g in games]
            print(f"{prior} stress={stress}: modeled gain {sum(deltas):+.2f}, without best game {sum(deltas)-max(deltas):+.2f}")


if __name__ == "__main__":
    main()
