"""Score hourly issuer, insurer and combined shadows against complete alpha settlements."""
import argparse
from collections import defaultdict
import json
import math
import re
from pathlib import Path

import backtest as bt
import c2f
import calib
import hourly_review as hourly
from backtest_scoped import pack_matches
from backtest_service import read_invoice
from payoff_bounds import line_bounds

ARMS = ("issuer", "insurer", "combined")


def metadata(block, name):
    prefix = f"- {name}: "
    for line in block[2:]:
        if line.startswith("- lines:"):
            break
        if line.startswith(prefix):
            return json.loads(line[len(prefix):])
    return None


def historical_record(block, live, invoice):
    notes = {}
    for line in block:
        if line.startswith("| ") and line.split("|", 2)[1].strip().isdigit():
            fields = line.strip().strip("|").split("|", 6)
            notes[int(fields[0])] = fields[-1].strip()
    subs = [dict(index=i, charge_price=a, acceptance_limit=b, _note=notes[i]) for i, (a, b, _) in live.items()]
    records = hourly.review(invoice, subs, c2f.MAX_LINE_EUR)
    coverage = metadata(block, "provider coverage")
    if "SUPER_ENS 1" not in block[1]:
        mode = "primary only"
    elif coverage and coverage["lines"] == len(live):
        mode = "both providers" if coverage["both"] == len(live) else "provider fallback"
    else:
        # Older zero-price notes omitted arm names. A single observed dropout proves fallback.
        arms = [m[1] for note in notes.values() if (m := re.search(r"\[super arms=\[([^\]]*)\]", note))]
        mode = "mixed coverage unknown"
        if any("g4_" not in arm or "lu_" not in arm for arm in arms):
            mode = "provider fallback"
        elif len(arms) == len(live):
            mode = "both providers"
    lines = {}
    for i, r in records.items():
        a, b = live[i][:2]
        gross = min(r["calculated_gross"], c2f.MAX_LINE_EUR) if r["status"] == "verified" else 0
        lines[i] = dict(reference=[a, b], candidate=[max(a, gross), max(b, gross)])
    return dict(availability=mode, family=hourly.trade_family(invoice), lines=lines)


def score_game(game, record, live, rows):
    grouped = defaultdict(list)
    for row in rows:
        grouped[row["line_item_index"]].append(row)
    if grouped.keys() != live.keys():
        raise ValueError(f"game {game}: settlements and submitted lines differ")
    for i, own in grouped.items():
        pack_matches(game, i, own)
    gain = {arm: [0., 0.] for arm in ARMS}
    changes = dict.fromkeys(ARMS, 0)
    for key, entry in record["lines"].items():
        i = int(key)
        ref, new = tuple(entry["reference"]), tuple(entry["candidate"])
        if (ref != tuple(live[i][:2]) or len(new) != 2 or
                not all(math.isfinite(x) and x >= old for x, old in zip(new, ref))):
            raise ValueError(f"game {game} line {i}: invalid final hourly quotes")
        issuer, insurer = line_bounds(ref, new, ref, grouped[i], expected_opponents=11)
        for arm, interval, changed in zip(ARMS, (issuer, insurer, tuple(map(sum, zip(issuer, insurer)))),
                                          (ref[0] != new[0], ref[1] != new[1], ref != new)):
            changes[arm] += changed
            for end in (0, 1):
                gain[arm][end] += interval[end]
    income = sum(r["amount"] for r in rows if r["issuer"] == bt.TEAM)
    cost = sum(r["amount"] for r in rows if r["reviewer"] == bt.TEAM)
    return dict(game=game, family=record["family"], availability=record["availability"],
                actual=income-cost, issuer_income=income, insurer_cost=cost, context=record.get("context"),
                eligible=len(record["lines"]), changes=changes, gain=gain)


def summarize(games):
    net = sum(g["actual"] for g in games)
    gains = {a: [sum(g["gain"][a][k] for g in games) for k in (0, 1)] for a in ARMS}
    return dict(games=len(games), actual=net, issuer_income=sum(g["issuer_income"] for g in games),
                insurer_cost=sum(g["insurer_cost"] for g in games), gain=gains,
                average_net={a: [(net + v) / len(games) for v in bounds] if games else None
                             for a, bounds in gains.items()},
                changes={a: sum(g["changes"][a] for g in games) for a in ARMS})


def report(games):
    by_provider, by_family, by_context = defaultdict(list), defaultdict(list), defaultdict(list)
    for game in games:
        by_provider[game["availability"]].append(game)
        by_family[game["family"]].append(game)
        by_context[game["context"] or "unknown"].append(game)
    families = {name: summarize(group) for name, group in by_family.items()}
    sensitivity = {}
    for arm in ARMS:
        best = max(sorted(families), key=lambda name: families[name]["gain"][arm][1])
        remaining = [g for g in games if g["family"] != best]
        sensitivity[arm] = dict(removed=best, games=len(remaining), gain=summarize(remaining)["gain"][arm])
    return dict(overall=summarize(games), providers={k: summarize(v) for k, v in by_provider.items()},
                families=families, contexts={k: summarize(v) for k, v in by_context.items()},
                without_best_family=sensitivity, games=games)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--from-game", required=True, type=int)
    p.add_argument("--through", required=True, type=int)
    p.add_argument("--historical", action="store_true", help="reconstruct the older representative calculation only")
    p.add_argument("--case-dir", type=Path, default=c2f.CASES_DIR / "extracted")
    p.add_argument("--family-map", type=Path, help="optional preassigned JSON mapping from every game ID to a family")
    p.add_argument("--output", type=Path)
    opt = p.parse_args()
    if not 1 <= opt.from_game <= opt.through:
        p.error("invalid game range")
    labels = json.loads(opt.family_map.read_text()) if opt.family_map else None
    text = bt.game_log_text()
    blocks, live = dict(bt.final_log_blocks(text)), bt.live_submissions(text)
    done = set(calib.completed_games())
    keys = bt.read_keys() if opt.historical else {}
    games = []
    for g in range(opt.from_game, opt.through + 1):
        if g not in blocks or g not in done:
            p.error(f"game {g}: missing successful final or settlement")
        if opt.historical:
            record = historical_record(blocks[g], live[g], read_invoice(g, opt.case_dir, keys))
        else:
            record = metadata(blocks[g], "hourly roles")
            if not record or record.get("version") != hourly.ROLE_VERSION:
                p.error(f"game {g}: missing versioned hourly shadow on accepted final")
        if labels is not None:
            if not isinstance(labels.get(str(g)), str) or not labels[str(g)].strip():
                p.error(f"game {g}: missing family assignment")
            record["family"] = labels[str(g)]
        games.append(score_game(g, record, live[g], calib.transactions(g)))
    result = report(games)
    result["source"] = "historical representative calculation" if opt.historical else hourly.ROLE_VERSION
    for key in ("source", "overall", "providers", "without_best_family"):
        print(key, json.dumps(result[key], sort_keys=True))
    if opt.output:
        opt.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
