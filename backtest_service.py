"""Evaluate the service shadow on settled alpha transactions. See bench/README.md."""
import argparse
import json
import re
import tempfile
from pathlib import Path

import backtest
import c2f
import calib
import hourly_review
from payoff_bounds import line_bounds
from service_shadow import BASE_VERSION, VERSION, proposed_limit, service_fees


def recorded_limits(log_text, version=VERSION):
    """A marked final with no changed lines is a measured zero. An unmarked one is missing."""
    result = {}
    for game, lines in backtest.final_log_blocks(log_text):
        result.pop(game, None)
        prefix = f"- shadow limits: {version} "
        for line in lines[2:]:
            if line.startswith("- lines:"):
                break
            if line.startswith(prefix):
                result[game] = {int(k): float(v) for k, v in json.loads(line[len(prefix):]).items()}
    return result


def logged_base_limits(lines, eligible):
    """Read the archived pre-calibration base quote from the successful final table."""
    result = {}
    for line in lines:
        row = re.match(r"^\| (\d+) \|", line)
        if row and int(row[1]) in eligible:
            pair = re.search(r"\[ens base med [^\]]*?, a/b [\d.]+/([\d.]+)\]", line)
            if pair:
                result[int(row[1])] = float(pair[1])
    return result


def net_gain(rows, line, charge, live_b, shadow_b):
    """Bounds on net gain for a b-only increase. Accepted bills and issuer income cancel."""
    assert shadow_b >= live_b
    rejected = [r for r in rows if r["line_item_index"] == line and not r["accepted"]]
    incoming = [r["amount"] for r in rejected if r["reviewer"] == calib.TEAM]
    # Suppress floating-point noise at a quote boundary; retain sub-cent bills.
    fair = [round(paid / 1.5, 9) for paid in incoming if paid > 0]
    fair_floor = max(fair, default=0)
    if any(r["issuer"] == calib.TEAM and r["amount"] > 0 for r in rejected):
        fair_floor = max(fair_floor, charge)
    saved = sum(x / 2 for x in fair if live_b < x <= shadow_b)
    # A previously rejected zero-payment bill is strictly above both t and live_b.
    # If we now accept it, the payment is at most shadow_b, even when the cap binds.
    exposed = incoming.count(0) if shadow_b > max(fair_floor, live_b) else 0
    return saved - exposed * shadow_b, saved


def read_invoice(game, case_dir, keys):
    folder = case_dir / f"case_{game:03d}"
    if (invoice := c2f.find(folder, "invoices.pdf")):
        return c2f.pdf_text(invoice)
    if game not in keys:
        raise FileNotFoundError(f"no recorded key or extracted invoice for game {game}")
    with tempfile.TemporaryDirectory() as tmp:
        c2f.decrypt(c2f.find_case_zip(game), keys[game], tmp)
        pdf = c2f.find(tmp, "invoices.pdf")
        if pdf is None:
            raise FileNotFoundError(f"no invoice in case {game}")
        return c2f.pdf_text(pdf)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rule", choices=(VERSION, BASE_VERSION, hourly_review.ALLOWED, hourly_review.BILLED), default=VERSION)
    parser.add_argument("--historical", action="store_true", help="reconstruct the shadow using released invoices")
    parser.add_argument("--case-dir", type=Path, default=c2f.CASES_DIR / "extracted",
                        help="directory with case_NNN subfolders (fallback: C2F_CASES_DIR zips + recorded keys)")
    parser.add_argument("--from-game", type=int, required=True)
    parser.add_argument("--through", type=int, required=True)
    args = parser.parse_args()
    if args.from_game < 1 or args.through < args.from_game:
        parser.error("invalid game range")
    text = backtest.game_log_text()
    live = backtest.live_submissions(text)
    recorded = recorded_limits(text, args.rule)
    finals = dict(backtest.final_log_blocks(text))
    keys = backtest.read_keys() if args.historical else {}
    done = set(calib.completed_games())
    missing = []
    per_game = []
    changes = 0
    hourly_statuses = {}
    hourly = args.rule in (hourly_review.ALLOWED, hourly_review.BILLED)
    for g in range(args.from_game, args.through + 1):
        if g not in done or g not in live or (not args.historical and g not in recorded):
            missing.append(g)
            continue
        if args.historical:
            try:
                invoice = read_invoice(g, args.case_dir, keys)
            except FileNotFoundError:
                missing.append(g)
                continue
            if hourly:
                notes = {}
                for line in finals[g]:
                    if re.match(r"^\| \d+ \|", line):
                        cells = line.strip().strip("|").split("|", 6)
                        notes[int(cells[0])] = cells[-1].strip()
                subs = [dict(index=i, charge_price=a, acceptance_limit=b, _note=notes[i])
                        for i, (a, b, _) in live[g].items()]
                records = hourly_review.review(invoice, subs, c2f.MAX_LINE_EUR)
                for row in records.values():
                    status = row["status"]
                    hourly_statuses[status] = hourly_statuses.get(status, 0) + 1
                field = "calculated" if args.rule == hourly_review.ALLOWED else "billed"
                fees = {i: row[field] for i, row in records.items()}
            else:
                fees = service_fees(invoice)
            if args.rule == BASE_VERSION:
                eligible = {i for i in fees if i in live[g] and live[g][i][1] > 0}
                final = finals.get(g, [])
                fees = logged_base_limits(final, eligible)
                if eligible and (not final or ("ensemble" in final[1] and eligible - fees.keys())):
                    missing.append(g)
                    continue
            limits = {idx: proposed_limit(b, fees.get(idx, 0)) for idx, (_, b, _) in live[g].items()}
        else:
            limits = recorded[g]
        lo = hi = 0.0
        changed = {idx: v for idx, v in limits.items() if v != live[g][idx][1]}
        if changed:
            rows = calib.transactions(g)
            for idx, shadow_b in changed.items():
                if not any(r["line_item_index"] == idx and r["reviewer"] == calib.TEAM for r in rows):
                    raise ValueError(f"missing reviewer rows for game {g}, line {idx}")
                a, b, _ = live[g][idx]
                if hourly:
                    own = [r for r in rows if r["line_item_index"] == idx]
                    _, (low, high) = line_bounds((a, b), (a, shadow_b), (a, b), own, expected_opponents=11)
                else:
                    low, high = net_gain(rows, idx, a, b, shadow_b)
                print(f"game {g} line {idx}: b {b:.2f} -> {shadow_b:.2f}, net [{low:+.2f}, {high:+.2f}]")
                lo += low
                hi += high
        changes += len(changed)
        per_game.append((g, lo, hi, bool(changed)))
    if hourly and args.historical:
        print("Hourly lines by verification status:", hourly_statuses)
    mode = "historical reconstruction" if args.historical else "recorded before settlement"
    print(f"{args.rule} {mode}: {len(per_game)} scored games, {sum(r[3] for r in per_game)} changed games, "
          f"{changes} changed lines; net [{sum(r[1] for r in per_game):+.2f}, {sum(r[2] for r in per_game):+.2f}]")
    if any(r[3] for r in per_game):
        best = max((r for r in per_game if r[3]), key=lambda r: r[2])
        others = [r for r in per_game if r[0] != best[0]]
        print(f"without game {best[0]} (best upper bound): [{sum(r[1] for r in others):+.2f}, "
              f"{sum(r[2] for r in others):+.2f}]")
    if missing:
        raise SystemExit(f"INCOMPLETE: missing settlement, final log, shadow record or case for games {missing}")


if __name__ == "__main__":
    main()
