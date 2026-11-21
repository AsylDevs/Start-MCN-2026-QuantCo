"""Benchmark specialist prices against final submissions and common model draws."""
import argparse
import gzip
import hashlib
import json
import math
import os
import re
import statistics
import tempfile
from collections import defaultdict
from pathlib import Path

import backtest as bt
import backtest_ev as ev
import c2f
import calib
import scoped_pricing as policy
from payoff_bounds import line_bounds

FIXTURE = bt.ROOT / "research" / "scoped-pricing" / "alpha-through-38.json.gz"
BASE_PAIR = re.compile(r"\[ens base med ([\d.]+), a/b ([\d.]+)/([\d.]+)\]")
CASH_ARMS = ("service-base-v1", "base quotes", "pooled type floor", "specialist median")


def dump(path, value, compressed=False):
    data = (json.dumps(value, sort_keys=True, indent=None if compressed else 2, allow_nan=False) + "\n").encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp.write(gzip.compress(data, mtime=0) if compressed else data)
        staged = Path(tmp.name)
    os.replace(staged, path)


def case_scopes(folder, game, keys):
    def extract(directory):
        invoice, terms = c2f.find(directory, "invoices.pdf"), c2f.find(directory, "policy.txt")
        if invoice is None or terms is None:
            raise ValueError(f"game {game}: missing invoice or policy")
        return policy.scopes(c2f.pdf_text(invoice), terms.read_text())

    case_dir = folder / f"case_{game:03d}"
    if case_dir.is_dir():
        return extract(case_dir)
    if game not in keys:
        raise ValueError(f"game {game}: missing extracted case or recorded key")
    with tempfile.TemporaryDirectory() as tmp:
        return extract(c2f.decrypt(c2f.find_case_zip(game), keys[game], tmp))


def marker(block):
    prefix = f"- specialist shadow: {policy.VERSION} "
    for line in block[2:]:
        if line.startswith("- lines:"):
            break
        if line.startswith(prefix):
            context, encoded = line[len(prefix):].split(" ", 1)
            return context, {int(k): v for k, v in json.loads(encoded).items()}
    return None


def submitted_base(block, recorded, line, payable):
    if recorded is not None:
        if line not in recorded[1]:
            raise ValueError(f"eligible line {line} missing from recorded policy")
        return recorded[1][line]["base"]
    row = next(row for row in block if row.startswith(f"| {line} |"))
    found = BASE_PAIR.search(row)
    if found:
        median, a, b = map(float, found.groups())
        return [a, b, median]
    if payable and ("ensemble" in block[1].lower() or "super_ens 1" in block[1].lower()):
        raise ValueError(f"unrecorded base prompt for eligible line {line}")
    return None


def pack_matches(game, line, rows):
    """Preserve decisions, payments and pairing within the line. Discard opponent identities."""
    if any(bt.TEAM not in (r["issuer"], r["reviewer"]) for r in rows):
        raise ValueError(f"game {game}: expected only alpha settlements")
    outgoing = {r["reviewer"]: r for r in rows if r["issuer"] == bt.TEAM}
    incoming = {r["issuer"]: r for r in rows if r["reviewer"] == bt.TEAM}
    if (len(rows) != 2 * ev.N_OPP or len(outgoing) != ev.N_OPP or outgoing.keys() != incoming.keys()
            or bt.TEAM in outgoing):
        raise ValueError(f"incomplete or duplicated settlement for game {game} line {line}")
    return [[outgoing[t]["accepted"], outgoing[t]["amount"], incoming[t]["accepted"], incoming[t]["amount"]]
            for t in sorted(outgoing)]


def unpack(lines):
    rows = []
    for idx, line in lines.items():
        if len(line["matches"]) != ev.N_OPP:
            raise ValueError(f"line {idx}: incomplete own-team settlement")
        for i, (accepted, received, approved, paid) in enumerate(line["matches"]):
            for issuer, reviewer, decision, amount in ((bt.TEAM, str(i), accepted, received),
                                                        (str(i), bt.TEAM, approved, paid)):
                if type(decision) is not bool or not math.isfinite(amount) or amount < 0:
                    raise ValueError(f"line {idx}: invalid settlement")
                rows.append(dict(line_item_index=idx, issuer=issuer, reviewer=reviewer, accepted=decision, amount=amount))
    return rows


def capture(through, folder):
    text = bt.game_log_text()
    live, blocks = bt.live_submissions(text), dict(bt.final_log_blocks(text))
    done, keys = set(calib.completed_games()), bt.read_keys()
    result = {}
    for g in range(1, through + 1):
        if g not in done or g not in blocks or g not in live:
            raise ValueError(f"game {g} is missing its settlement or final submission")
        eligible = case_scopes(folder, g, keys)
        record = marker(blocks[g])
        by_line = defaultdict(list)
        for row in calib.transactions(g):
            by_line[row["line_item_index"]].append(row)
        if by_line.keys() != live[g].keys() or eligible.keys() - live[g].keys():
            raise ValueError(f"game {g}: invoice, final submission and settlement indices differ")
        result[g] = {}
        for i, (a, b, _) in live[g].items():
            entry = {"actual": [a, b], "matches": pack_matches(g, i, by_line[i])}
            if i in eligible:
                trade, limit, siblings = eligible[i]
                entry.update(trade=trade, limit=limit, siblings=siblings,
                             base=submitted_base(blocks[g], record, i, min(a, b) > 0))
            result[g][i] = entry
    return {"version": policy.VERSION, "through": through, "games": result}


def load_fixture(path):
    data = json.loads(gzip.decompress(path.read_bytes()))
    games = {int(g): {int(i): line for i, line in lines.items()} for g, lines in data["games"].items()}
    if data["version"] != policy.VERSION or sorted(games) != list(range(1, data["through"] + 1)):
        raise ValueError("incomplete cohort or incompatible scope definition")
    return games


def replay_cash(games):
    type_floors = defaultdict(list)
    live = {g: {i: (*s["actual"], 0) for i, s in lines.items()} for g, lines in games.items()}
    actual, intervals, data, changes = {}, {}, {}, {}
    quotes_by_arm = {arm: {} for arm in ("incumbent", *CASH_ARMS)}
    for g in sorted(games):
        lines = games[g]
        rows = unpack(lines)
        data[g] = ev.line_data(g, live, rows)
        actual[g] = sum(r["amount"] if r["issuer"] == bt.TEAM else -r["amount"] for r in rows)
        intervals[g] = {arm: [0., 0.] for arm in CASH_ARMS}
        changes[g] = {}
        for prices in quotes_by_arm.values():
            prices[g] = {i: tuple(line["actual"]) for i, line in lines.items()}
        observations = defaultdict(list)
        for i, line in lines.items():
            if "trade" not in line:
                continue
            old, base = tuple(line["actual"]), line["base"]
            limit = policy.available(line["limit"], line["siblings"], quotes_by_arm["incumbent"][g])
            base_quotes = policy.quote(old, base, limit, c2f.MAX_LINE_EUR, use_median=False)
            median_quotes = policy.quote(old, base, limit, c2f.MAX_LINE_EUR)
            # An offline ablation pools previous games by trade. Two prior-equivalent
            # observations shrink the proposed floor toward this invoice's base quotes.
            pooled = base_quotes
            past = type_floors[line["trade"]]
            if len(past) >= 2 and min(base_quotes) > 0:
                weight = len(past) / (len(past) + 2)
                floor = statistics.median(past)
                ceiling = c2f.MAX_LINE_EUR if limit is None else min(limit, c2f.MAX_LINE_EUR)
                pooled = tuple(round(max(v, min(ceiling, v * max(1, floor / v) ** weight)), 2) for v in base_quotes)
            control_b = max(old[1], base[1]) if old[1] > 0 and base else old[1]
            quotes = ((old[0], control_b), base_quotes, pooled, median_quotes)
            own = [r for r in rows if r["line_item_index"] == i]
            for arm, new in zip(CASH_ARMS, quotes, strict=True):
                quotes_by_arm[arm][g][i] = new
                issuer, reviewer = line_bounds(old, new, old, own, expected_opponents=ev.N_OPP)
                if arm == "specialist median" and new != old:
                    changes[g][i] = dict(old=old, new=new, issuer=issuer, insurer=reviewer)
                for end in (0, 1):
                    intervals[g][arm][end] += issuer[end] + reviewer[end]
            if min(old) > 0 and data[g][i]["lo"] > 0:
                observations[line["trade"]].append(data[g][i]["lo"])
        for trade, bounds in observations.items():
            type_floors[trade].append(statistics.median(bounds))
    ev.fill_rates(data)
    return actual, intervals, data, quotes_by_arm, changes


def paired_quotes(games, data, cache_path):
    """Use the exact same model draws in every arm. Mixed-provider runs require both providers."""
    archive = json.loads((bt.BT / "deployed.json").read_text())
    mixed = c2f.SUPER_ENS and not c2f.SPLIT
    if c2f.SPECIALIST_MEDIAN:
        raise ValueError("score applies the specialist policy itself. Unset C2F_SPECIALIST_MEDIAN for its reference arm.")
    ids = archive["games"]
    if ids != list(range(2, 34)) or any(g not in games for g in ids):
        raise ValueError("benchmark requires the complete frozen games 2–33 cohort")
    if not mixed and bt.comparison_config(c2f.run_cfg()) != bt.comparison_config(archive["cfg"]):
        raise ValueError("pricing configuration differs from the pinned incumbent")
    cache = json.loads(cache_path.read_text())
    arms = {name: {} for name in ("incumbent", "specialist median")}
    arms.update({"role-v1": {}, "role-v1 + specialist median": {}})
    for g in ids:
        items = cache.get(bt.cache_key(g))
        if not bt.samples_match_mode(items, mixed):
            raise ValueError(f"game {g}: missing matching {'Gemini–Luna' if mixed else 'Luna'} draw")
        subs = c2f.price_items(items)
        old = {s["index"]: (s["charge_price"], s["acceptance_limit"]) for s in subs}
        if len(old) != len(subs) or set(old) != set(data[g]):
            raise ValueError(f"game {g}: missing or duplicate pricing indices")
        if not mixed and {int(i): tuple(ab) for i, ab in archive["lines"][str(g)].items()} != old:
            raise ValueError(f"game {g}: prices differ from the archived incumbent")
        arms["incumbent"][g] = old
        arms["role-v1"][g] = c2f.role_quotes(items, subs)
        for ref, target in [("incumbent", "specialist median"), ("role-v1", "role-v1 + specialist median")]:
            updated = dict(arms[ref][g])
            for item, sub in zip(items, subs, strict=True):
                i = sub["index"]
                line = games[g][i]
                if "trade" in line:
                    src = c2f.specialist_base(item, sub)
                    limit = policy.available(line["limit"], line["siblings"], arms[ref][g])
                    updated[i] = policy.quote(updated[i], src, limit, c2f.MAX_LINE_EUR)
            arms[target][g] = updated
    return arms


def modeled(arms, data):
    return {f"{prior}/{'stress' if stress else 'flat'}": {
            name: ev.evaluate(prices, {g: data[g] for g in prices}, prior, stress)[1]
            for name, prices in arms.items()} for prior in ev.PRIORS for stress in (False, True)}


def ratio(a, b):
    return a / b if b > 0 else None


def benchmark(fixture, cache, output, through=None):
    games = load_fixture(fixture)
    if through is not None:
        if through < 33 or through not in games:
            raise ValueError("settlement cutoff must include the frozen model cohort and exist in the fixture")
        games = {g: v for g, v in games.items() if g <= through}
    actual, intervals, data, final_quotes, changes = replay_cash(games)
    net = sum(actual.values())
    print(f"Settled games 1–{len(games)}. Actual net {net:.2f} EUR ({net / len(games):.2f}/game)")
    for arm in CASH_ARMS:
        low, high = [sum(group[arm][j] for group in intervals.values()) for j in (0, 1)]
        print(f"  {arm:24} gain [{low:.2f}, {high:.2f}], net [{net+low:.2f}, {net+high:.2f}]")
    rows = [change for game in changes.values() for change in game.values()]
    print(f"  {len(rows)} changed lines in {sum(bool(game) for game in changes.values())} games")
    for side in ("issuer", "insurer"):
        low, high = [sum(r[side][k] for r in rows) for k in (0, 1)]
        print(f"  {side} gain [{low:.2f}, {high:.2f}]")
    best = max(intervals, key=lambda g: intervals[g]["specialist median"][1])
    other_net = net - actual[best]
    other_gain = sum(v["specialist median"][0] for g, v in intervals.items() if g != best)
    print(f"  excluding game {best}: incumbent {other_net:.2f}, candidate lower net {other_net+other_gain:.2f}")
    finals = modeled(final_quotes, data)
    final_means = {arm: sum(sum(sc[arm].values()) for sc in finals.values()) / (len(actual) * len(finals))
                   for arm in final_quotes}
    print("Final submission draws, six-scenario mean EUR/game:",
          "  ".join(f"{k} {v:.2f}" for k, v in final_means.items()))
    arms = paired_quotes(games, data, cache)
    scores = modeled(arms, data)
    print("Modeled EUR per game, averaged equally over the six existing scenarios")
    summaries = {}
    for label, cohort in [("all", range(2, 34)), ("later", range(24, 34))]:
        totals = {name: sum(prices[name][g] for prices in scores.values() for g in cohort)
                        / (len(scores) * len(cohort)) for name in arms}
        summaries[label] = totals
        print(f"  {label:6}", "  ".join(f"{k} {v:.2f}" for k, v in totals.items()))
    if output:
        dump(output, dict(actual=actual, intervals=intervals, changed_lines=changes,
                          final_scores=finals, scores=scores, average=summaries))
    return actual, intervals, final_means, summaries


def export_draws(text, folder, first, last):
    """Bind each raw draw to the last successful submission, including after resubmits."""
    blocks = dict(bt.final_log_blocks(text))
    result = {}
    for g in range(first, last + 1):
        digest = None
        for line in blocks.get(g, [])[2:]:
            if line.startswith("- lines:"):
                break
            if hit := re.fullmatch(r"- pricing draw: ([0-9a-f]{64})", line):
                digest = hit[1]
        if digest is None:
            raise ValueError(f"game {g}: final submission has no archived pricing draw")
        raw = (folder / f"{digest}.json").read_bytes()
        draw = json.loads(raw)
        if hashlib.sha256(raw).hexdigest() != digest or len(draw) != 1 or result.keys() & draw.keys():
            raise ValueError(f"game {g}: invalid or duplicated draw")
        result.update(draw)
    return result


def score_recorded(first, last, combined=False):
    from backtest_role_shadow import recorded as recorded_roles
    text = bt.game_log_text()
    blocks = dict(bt.final_log_blocks(text))
    live, done = bt.live_submissions(text), set(calib.completed_games())
    role_records = recorded_roles(text) if combined else {}
    context = None
    lower = upper = net = changes = 0
    by_game = {}
    issuer_low = issuer_high = insurer_low = insurer_high = 0.0
    for g in range(first, last + 1):
        rec = marker(blocks.get(g, []))
        if g not in done or rec is None:
            raise ValueError(f"game {g}: missing settlement or final specialist record")
        ctx, quotes = rec
        role_prices = {}
        if combined:
            if g not in role_records or set(role_records[g][1]) != set(live[g]):
                raise ValueError(f"game {g}: missing final line-type prices")
            role_prices = role_records[g][1]
            ctx = (ctx, role_records[g][0])
        if context is not None and context != ctx:
            raise ValueError(f"game {g}: changed pricing configuration")
        context = ctx
        grouped = defaultdict(list)
        for row in calib.transactions(g):
            grouped[row["line_item_index"]].append(row)
        if grouped.keys() != live[g].keys() or quotes.keys() - grouped.keys():
            raise ValueError(f"game {g}: submitted and settled indices differ")
        game_low = game_high = game_net = 0.0
        for i, own in grouped.items():
            pack_matches(g, i, own)
            game_net += sum(r["amount"] if r["issuer"] == bt.TEAM else -r["amount"] for r in own)
            actual = live[g][i][:2]
            if i in quotes or combined:
                ref = tuple(quotes[i]["reference"]) if i in quotes else actual
                if i in quotes:
                    values = quotes[i].get("combined" if combined else "quote")
                    if values is None:
                        raise ValueError(f"game {g} line {i}: missing final candidate price")
                    new = tuple(values)
                else:
                    new = role_prices[i]
                for pair in (ref, new):
                    if len(pair) != 2 or any(not math.isfinite(x) or x < 0 for x in pair):
                        raise ValueError(f"game {g} line {i}: invalid recorded quote")
                issuer, reviewer = line_bounds(ref, new, actual, own, expected_opponents=ev.N_OPP)
                issuer_low += issuer[0]
                issuer_high += issuer[1]
                insurer_low += reviewer[0]
                insurer_high += reviewer[1]
                game_low += issuer[0] + reviewer[0]
                game_high += issuer[1] + reviewer[1]
                changes += new != ref
        print(f"game {g}: actual {game_net:.2f}, gain vs incumbent [{game_low:.2f}, {game_high:.2f}]")
        by_game[g] = (game_low, game_high)
        net += game_net
        lower += game_low
        upper += game_high
    print(f"{changes} changed lines, actual {net:.2f}, gain [{lower:.2f}, {upper:.2f}]")
    print(f"Issuer gain [{issuer_low:.2f}, {issuer_high:.2f}], insurer savings [{insurer_low:.2f}, {insurer_high:.2f}]")
    best = max(by_game, key=lambda g: by_game[g][1])
    print(f"Excluding game {best}, gain [{lower-by_game[best][0]:.2f}, {upper-by_game[best][1]:.2f}]")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    cmds = p.add_subparsers(dest="command", required=True)
    c = cmds.add_parser("capture", help="snapshot released cases and alpha's complete settlements")
    c.add_argument("--through", type=int, required=True)
    c.add_argument("--case-dir", type=Path, required=True)
    c.add_argument("--output", type=Path, required=True)
    r = cmds.add_parser("score", help="run the frozen benchmark without network or model access")
    r.add_argument("--fixture", type=Path, default=FIXTURE)
    r.add_argument("--cache", type=Path, default=bt.CACHE)
    r.add_argument("--output", type=Path)
    r.add_argument("--through", type=int, help="settled cash cutoff (cached model cohort stays fixed)")
    r.add_argument("--check", action="store_true", help="require the published 1.5x cash and six-scenario mean targets")
    live = cmds.add_parser("recorded", help="score a complete prospective block of final shadow records")
    live.add_argument("--from-game", type=int, required=True)
    live.add_argument("--through", type=int, required=True)
    live.add_argument("--combined", action="store_true", help="score line-type prices with the specialist correction")
    export = cmds.add_parser("export-draws", help="collect the exact model inputs used for final submissions")
    export.add_argument("--from-game", type=int, required=True)
    export.add_argument("--through", type=int, required=True)
    export.add_argument("--draw-dir", type=Path, default=c2f.LOG_DIR / "model-inputs")
    export.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    if args.command == "capture":
        if args.through < 1:
            p.error("expected a positive cutoff")
        dump(args.output, capture(args.through, args.case_dir), compressed=True)
    elif args.command == "export-draws":
        if not 1 <= args.from_game <= args.through:
            p.error("invalid game range")
        dump(args.output, export_draws(bt.game_log_text(), args.draw_dir, args.from_game, args.through))
    elif args.command == "recorded":
        if not 1 <= args.from_game <= args.through:
            p.error("invalid game range")
        score_recorded(args.from_game, args.through, args.combined)
    else:
        actual, bounds, finals, means = benchmark(args.fixture, args.cache, args.output, args.through)
        if args.check:
            net = sum(actual.values())
            floor_gain = sum(g["specialist median"][0] for g in bounds.values())
            best = max(bounds, key=lambda g: bounds[g]["specialist median"][1])
            other_net = net - actual[best]
            old_service_upper = net + sum(g["service-base-v1"][1] for g in bounds.values())
            metrics = {
                "lower cash / actual": ratio(net + floor_gain, net),
                "lower cash / prior specialist": ratio(net + floor_gain, old_service_upper),
                "lower cash / actual excluding best": ratio(other_net + floor_gain - bounds[best]["specialist median"][0], other_net),
                "final-draw scenario mean / incumbent": ratio(finals["specialist median"], finals["incumbent"]),
            }
            for name, block in means.items():
                metrics[f"{name} combined cached mean / incumbent"] = ratio(block["role-v1 + specialist median"], block["incumbent"])
            for label, value in metrics.items():
                print(f"  {label}: {value:.3f}x" if value is not None else f"  {label}: undefined")
            if any(r is None or r < 1.5 for r in metrics.values()):
                p.exit(1, "At least one 1.5x benchmark target is missing.\n")
            print("PASS all 1.5x benchmark targets")



if __name__ == "__main__":
    main()
