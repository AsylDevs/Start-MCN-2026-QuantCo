#!/usr/bin/env python3
"""Per-game and per-era money breakdown from alpha's OWN transactions (team rule: no other teams' rows).

  .venv/bin/python docs/research/results_through_game_30.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import calib
import backtest

ERAS = [("A g1-15", range(1, 16)), ("B g16-21", range(16, 22)), ("C g22-24", range(22, 25)),
        ("D g25-28", range(25, 29)), ("E g29-32", range(29, 33)), ("F g33", [33]), ("g34+ (from revert)", range(34, 10_000))]  # era E: VM on gpt-5.6-luna, calib off, K_OTHER_BASE 0.85, K_INSPECT 1.5


def game(rows, submitted):
    iss = [r for r in rows if r["issuer"] == calib.TEAM]
    rev = [r for r in rows if r["reviewer"] == calib.TEAM]
    priced = {idx for idx, (a, *_) in submitted.items() if a > 0}
    own = [r for r in iss if r["line_item_index"] in priced]
    riv = [r for r in rev if r["line_item_index"] in priced]
    rejected_paid = sum(r["amount"] for r in rev if not r["accepted"])
    return {
        "net": sum(r["amount"] for r in iss) - sum(r["amount"] for r in rev),
        "income": sum(r["amount"] for r in iss), "paid": sum(r["amount"] for r in rev),
        "pen": rejected_paid, "excess": rejected_paid / 3,
        "n_pen": sum(1 for r in rev if not r["accepted"] and r["amount"] > 0), "priced": len(priced),
        "own_acc": sum(r["accepted"] for r in own), "own_rej15": sum(1 for r in own if not r["accepted"] and r["amount"] > 0),
        "own_rej0": sum(1 for r in own if not r["accepted"] and r["amount"] == 0),
        "riv_rej": sum(1 for r in riv if not r["accepted"]), "riv_n": len(riv),
    }


def main():
    live = backtest.live_submissions()
    done = calib.completed_games()
    backtest.coverage_warning(live, done)
    gs = {g: game(calib.transactions(g), live[g]) for g in done if g in live}
    print(f"{'game':>4} {'net':>7} {'income':>7} {'paid':>7} {'pen1.5':>7} {'excess':>7} {'own acc':>8} {'#pen':>4} {'priced':>6}")
    for g, d in gs.items():
        print(f"{g:>4} {d['net']:>+7.0f} {d['income']:>7.0f} {d['paid']:>7.0f} {d['pen']:>7.0f} {d['excess']:>7.0f} {d['own_acc']:>3}/{d['own_acc'] + d['own_rej15'] + d['own_rej0']:<4} {d['n_pen']:>4} {d['priced']:>6}")
    print()
    for name, rng in ERAS:
        ds = [gs[g] for g in rng if g in gs]
        if not ds:
            continue
        s = {k: sum(d[k] for d in ds) for k in ds[0]}
        own = max(s["own_acc"] + s["own_rej15"] + s["own_rej0"], 1)
        print(f"{name}: games {len(ds)}, net {s['net']:+.0f} ({s['net'] / len(ds):+.0f}/game), paid {s['paid']:.0f}, "
              f"wrongly rejected 1.5x {s['pen']:.0f} ({100 * s['pen'] / max(s['paid'], 1):.0f}% of payments), excess {s['excess']:.0f}, "
              f"own accepted {s['own_acc'] / own:.0%} / rej 1.5a {s['own_rej15'] / own:.0%} / rej 0 {s['own_rej0'] / own:.0%}, "
              f"rival rejected {s['riv_rej'] / max(s['riv_n'], 1):.0%}")


if __name__ == "__main__":
    main()
