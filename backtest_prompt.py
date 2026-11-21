"""Replay a change to one ensemble prompt, holding the other prompt's sampled outputs fixed.

Example and interpretation in docs/research/paired-prompt-payoff.md. No model calls or submissions.
"""
import argparse
import importlib.util
import json
from pathlib import Path

import backtest as bt
import backtest_ev as ev
import c2f
import calib
from payoff_bounds import line_bounds


def crossed_items(item_draw, base_draw, expected):
    """Join by invoice index. A missing branch is not a second independent estimate."""
    def indexed(items):
        out = {x["index"]: x for x in items}
        if len(out) != len(items) or set(out) != expected:
            raise ValueError("line indices differ")
        return out

    item, base = indexed(item_draw), indexed(base_draw)
    combined = []
    for line in sorted(expected):
        if item[line].get("_src") == "base" or "_base" not in base[line]:
            raise ValueError("missing ensemble component")
        component = base[line]["_base"]
        if component.get("index") != line or component.get("_src") != "base":
            raise ValueError("base estimate has wrong source or line index")
        combined.append({**item[line], "_base": component})
    return combined


def archive_pipeline(root):
    # Only use trusted local checkouts. Config and both cached diagonal replays
    # are validated before scoring. Never run either checkout's daemon.
    spec = importlib.util.spec_from_file_location("candidate_pricing", root / "c2f.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def price_map(submitted):
    return {s["index"]: (s["charge_price"], s["acceptance_limit"]) for s in submitted}


def saved_prices(artifact, game):
    return {int(k): tuple(v) for k, v in artifact["lines"][str(game)].items()}


def build_arms(games, live, candidate_root, old_file, new_file):
    candidate = archive_pipeline(candidate_root)
    current_cfg = bt.comparison_config(c2f.run_cfg())
    if (not c2f.ENSEMBLE or not candidate.ENSEMBLE or c2f.PROMPT == candidate.PROMPT
            or c2f.PROMPT_BASE != candidate.PROMPT_BASE or current_cfg != bt.comparison_config(candidate.run_cfg())
            or current_cfg != bt.comparison_config(old_file["cfg"]) or current_cfg != bt.comparison_config(new_file["cfg"])):
        raise ValueError("requires one changed itemising prompt, an unchanged base prompt and matching pricing configs")
    old_cache = json.loads(bt.CACHE.read_text())
    new_cache = json.loads((candidate_root / "backtest/llm_cache.json").read_text())
    arms = {name: {} for name in ("old", "base redraw", "new item", "both", "role/old", "role/base redraw")}
    missing = {}
    base_lines = base_changes = 0
    for game in games:
        old = old_cache.get(bt.cache_key(game))
        new = new_cache.get(bt.cache_key(game, candidate))
        if not old or not new or any(str(game) not in f["lines"] for f in (old_file, new_file)):
            missing[game] = "missing cached draw or saved prices"
            continue
        expected = set(live[game])
        try:
            mixes = {name: crossed_items(i, b, expected) for name, i, b in
                     [("old", old, old), ("base redraw", old, new), ("new item", new, old), ("both", new, new)]}
        except ValueError as exc:
            missing[game] = str(exc)
            continue
        old_base = price_map(c2f.price_items([it["_base"] for it in mixes["old"]]))
        new_base = price_map(c2f.price_items([it["_base"] for it in mixes["both"]]))
        base_lines += len(old_base)
        base_changes += sum(old_base[line] != new_base[line] for line in expected)
        for name, items in mixes.items():
            submitted = c2f.price_items(items)
            prices = price_map(submitted)
            artifact = {"old": old_file, "both": new_file}.get(name)
            if artifact and prices != saved_prices(artifact, game):
                raise ValueError(f"game {game}: reconstructed {name} prices differ from archived prices")
            arms[name][game] = prices
            if name in ("old", "base redraw"):
                arms[f"role/{name}"][game] = c2f.role_quotes(items, submitted)
    return arms, missing, {"changed": base_changes, "total": base_lines}


def comparisons(arms, data, fit_end):
    splits = {"earlier": [g for g in data if g <= fit_end], "later": [g for g in data if g > fit_end]}
    output = []
    for prior in ev.PRIORS:
        for stress in (False, True):
            scores = {name: ev.evaluate(prices, data, prior, stress)[1] for name, prices in arms.items()}
            for split, games in splits.items():
                for label, target, reference in [
                    ("full redraw", "both", "old"), ("base-only placebo", "base redraw", "old"),
                    ("tiered | old base", "new item", "old"), ("tiered | new base", "both", "base redraw"),
                    ("frozen roles | old base", "role/old", "old"),
                    ("frozen roles | new base", "role/base redraw", "base redraw"),
                ]:
                    deltas = {g: scores[target][g] - scores[reference][g] for g in games}
                    best = max(deltas, key=deltas.get)
                    output.append(dict(prior=prior, stress=stress, split=split, comparison=label,
                                       net_delta=sum(deltas.values()), best_game=best,
                                       without_best=sum(v for g, v in deltas.items() if g != best),
                                       per_game=deltas))
    return output


def settlement_checks(arms, live, fit_end):
    """Remove the EV assumptions for the leading candidate, paired against each incumbent draw."""
    from collections import defaultdict
    results = []
    for game in arms["old"]:
        by_line = defaultdict(list)
        for row in calib.transactions(game):
            by_line[row["line_item_index"]].append(row)
        if set(by_line) != set(live[game]):
            raise ValueError(f"game {game}: incomplete line coverage")
        for draw in ("old", "base redraw"):
            for line, reference in arms[draw][game].items():
                candidate = arms[f"role/{draw}"][game][line]
                issuer, reviewer = line_bounds(reference, candidate, live[game][line], by_line[line],
                                              expected_opponents=ev.N_OPP)
                results.append(dict(game=game, line=line, draw=draw, issuer=issuer, reviewer=reviewer))
    for draw in ("old", "base redraw"):
        later = [r for r in results if r["game"] > fit_end and r["draw"] == draw]
        low, high = (sum(r["issuer"][i] + r["reviewer"][i] for r in later) for i in (0, 1))
        print(f"Later frozen roles vs {draw}, settlement-compatible net change [{low:+.0f}, {high:+.0f}]")
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate-repo", required=True, type=Path)
    parser.add_argument("--from-game", required=True, type=int)
    parser.add_argument("--through", required=True, type=int)
    parser.add_argument("--split-after", required=True, type=int)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not 1 <= args.from_game <= args.split_after < args.through:
        parser.error("invalid game range or split")
    live = bt.live_submissions()
    games = list(range(args.from_game, args.through + 1))
    if any(g not in live for g in games):
        parser.error("missing final submissions in requested range")
    old = json.loads((bt.BT / "deployed.json").read_text())
    new = json.loads((args.candidate_repo / "backtest/last.json").read_text())
    arms, missing, noise = build_arms(games, live, args.candidate_repo, old, new)
    print(f"Paired {len(arms['old'])}/{len(games)} games. Exclusions: {missing}")
    print(f"Unchanged base prompt: {noise['changed']}/{noise['total']} matched line prices changed on redraw.")
    if not all(any((g <= args.split_after) == early for g in arms["old"]) for early in (True, False)):
        parser.error("no paired support on one side of the split")
    # Rate history includes all prior logged games, even when a paired draw was unavailable.
    history = {g: ev.line_data(g, live) for g in sorted(live) if 0 < g <= args.through}
    ev.fill_rates(history)
    data = {g: history[g] for g in arms["old"]}
    rows = comparisons(arms, data, args.split_after)
    for r in rows:
        if r["stress"] and r["prior"] == "base":
            print(f"{r['split']:8s} {r['comparison']:25s} {r['net_delta']:+9.0f}  ex-best {r['without_best']:+8.0f}")
    bounds = settlement_checks(arms, live, args.split_after)
    # Keep singly observed games out of the paired comparison. Still expose
    # per-line failure modes of the proposed archived policy vs settled actions.
    unpaired = {}
    for g in missing:
        if str(g) in new["lines"]:
            quotes = saved_prices(new, g)
            if set(quotes) == set(live[g]):
                transactions = calib.transactions(g)
                unpaired[g] = {l: line_bounds(actual[:2], quotes[l], actual,
                                              [r for r in transactions if r["line_item_index"] == l],
                                              expected_opponents=ev.N_OPP)
                               for l, actual in live[g].items()}
    if args.output:
        args.output.write_text(json.dumps({"included": sorted(data), "excluded": missing, "base_redraw": noise,
                                           "scores": rows, "bounds": bounds,
                                           "unpaired_vs_actual_by_line": unpaired}, indent=2))


if __name__ == "__main__":
    main()
