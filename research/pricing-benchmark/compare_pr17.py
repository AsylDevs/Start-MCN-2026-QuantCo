"""Compare a fitted replay with the incumbent using the PR 17 evaluator."""
import argparse
from collections import defaultdict
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
os.environ["C2F_NO_VM_LOGS"] = "1"

import backtest
import backtest_ev as ev
from backtest_service import read_invoice
import calib
from service_shadow import proposed_limit, service_fees


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", required=True, type=Path)
    parser.add_argument("--challenger", required=True, type=Path)
    parser.add_argument("--case-dir", type=Path, help="also test the service rule and hybrid")
    args = parser.parse_args()

    def read_rows(game):
        rows = json.loads((args.rows / f"rows{game}.json").read_text())
        if not rows or any("alpha" not in (r["issuer"], r["reviewer"]) for r in rows):
            raise ValueError(f"Missing or unfiltered transactions for game {game}")
        return rows

    original = calib.transactions
    calib.transactions = read_rows
    try:
        live = backtest.live_submissions()
        data = {game: ev.line_data(game, live) for game in range(1, 34)}
        ev.fill_rates(data)
        data.pop(1)
    finally:
        calib.transactions = original

    baseline = json.loads((ROOT / "backtest/deployed.json").read_text())["lines"]
    challenger = json.loads(args.challenger.read_text())["lines"]
    names = ev.descriptions()
    keys = backtest.read_keys() if args.case_dir else {}
    variants = defaultdict(dict)
    definitions = ["incumbent", "charge only", "limit only", "challenger"]
    if args.case_dir:
        definitions += ["service-v1", "challenger + service"]
    for game, lines in data.items():
        fees = {}
        if args.case_dir:
            fees = service_fees(read_invoice(game, args.case_dir, keys))
        for label in definitions:
            variants[label][game] = {}
        for line in lines:
            a0, b0 = baseline[str(game)][str(line)]
            a, b = challenger[str(game)][str(line)]
            # Attribute gains by role with the other side held fixed. These
            # synthetic pairs can have charge > limit and are for scoring only.
            prices = [(a0, b0), (a, b0), (a0, b), (a, b)]
            if args.case_dir:
                prices += [(a0, proposed_limit(b0, fees.get(line, 0))),
                           (a, proposed_limit(b, fees.get(line, 0)))]
            for label, pair in zip(definitions, prices, strict=True):
                variants[label][game][line] = pair

    for prior in ev.PRIORS:
        for stress in (False, True):
            print(f"{prior}, {'stress' if stress else 'flat'}")
            for label in definitions:
                total, per_game = ev.evaluate(variants[label], data, prior, stress)
                holdout = sum(value for game, value in per_game.items() if game >= 24)
                print(f"  {label:22} {total:+.0f}  games 24–33 {holdout:+.0f}")

    for label in definitions[1:]:
        by_type = defaultdict(lambda: [0.0, 0.0])
        for game, lines in data.items():
            for line, observed in lines.items():
                base = ev.line_ev_parts(*variants["incumbent"][game][line], observed, "base", stress=True)
                alternative = ev.line_ev_parts(*variants[label][game][line], observed, "base", stress=True)
                row = by_type[ev.line_type(names.get(game, {}).get(line, ""))]
                row[0] += alternative[0] - base[0]
                row[1] += base[1] - alternative[1]
        print(f"{label}: change in issuer income / savings as insurer")
        for line_type, pair in sorted(by_type.items(), key=lambda x: -sum(x[1])):
            print(f"  {line_type:16} {pair[0]:+.0f} / {pair[1]:+.0f}")



if __name__ == "__main__":
    main()
