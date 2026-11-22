"""Check insurer limits with a separate evidence audit, leaving issuer charges fixed."""
import argparse
import json
from pathlib import Path

import backtest as bt
from backtest_ev import N_OPP
import c2f
import calib
from payoff_bounds import line_bounds

PROMPT = """Audit this claim as insurer. Return JSON {"items":[{"index":1,"gross_cents":null,
"source":"description","evidence":"verbatim excerpt","reason":"short rationale"}]}.
Include every index. Propose a gross total in integer cents only if coverage and scope are supported
and the amount can be derived from stated quantities and a defensible rate, or an applicable
scheduled value. Cite an exact excerpt from description, policy or invoice and explain the sum.
Check other rows for duplication and mixed work. Abstain (null) if unclear, unsupported or excluded.
For lump-sum indemnities check scheduled terms and add separately supported categories subject to
their own caps. A scheduled amount is not a range to average with the standard sublimit when the
schedule expressly supersedes it. Preserve all shared limits and deductibles.
"""


def audit(case, live, decisions=None):
    if decisions is None:
        decisions = c2f.ask_llm_once(case, prompt=PROMPT)
    indices = [row["index"] for row in decisions]
    if len(indices) != len(live) or set(indices) != live.keys() or any(type(i) is not int for i in indices):
        raise ValueError("audit and final submission indices differ")
    result = {}
    for row in decisions:
        i = row["index"]
        charge, limit, *_ = live[i]
        cents, source = row.get("gross_cents"), row.get("source")
        excerpt = row.get("evidence")
        if (type(cents) is int and 0 < cents <= 100 * c2f.MAX_LINE_EUR
                and source in ("description", "policy", "invoice")
                and isinstance(excerpt, str) and len(excerpt.strip()) >= 12
                and " ".join(excerpt.split()).casefold() in " ".join(case[source].split()).casefold()
                and isinstance(row.get("reason"), str) and row["reason"].strip()):
            limit = max(limit, cents / 100)
        result[i] = (charge, limit, row.get("reason", ""))
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("game", type=int)
    p.add_argument("case_dir", type=Path)
    p.add_argument("--save-audit", type=Path)
    args = p.parse_args()
    live = bt.live_submissions()[args.game]
    case = c2f.load_case(args.case_dir)
    decisions = c2f.ask_llm_once(case, prompt=PROMPT)
    proposed = audit(case, live, decisions)
    if args.save_audit:
        with args.save_audit.open("x") as f:
            json.dump({"game": args.game, "model": c2f.MODEL, "items": decisions}, f, indent=2)
    rows = calib.transactions(args.game)
    if set(live) != {r["line_item_index"] for r in rows}:
        raise ValueError("incomplete settlement")
    lower = upper = 0.
    for i, quote in proposed.items():
        old = live[i][:2]
        line = [r for r in rows if r["line_item_index"] == i]
        _, (lo, hi) = line_bounds(old, quote[:2], old, line, expected_opponents=N_OPP)
        lower += lo
        upper += hi
        if quote[:2] != old:
            print(f"{i}: {old[1]:.2f} -> {quote[1]:.2f} [{lo:+.2f}, {hi:+.2f}] {quote[2]}")
    print(f"Game {args.game}: insurer savings [{lower:+.2f}, {upper:+.2f}] EUR")


if __name__ == "__main__":
    main()
