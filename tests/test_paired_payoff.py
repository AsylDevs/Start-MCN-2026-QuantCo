import random
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import backtest_prompt as prompt
import backtest_role_shadow as shadow
import c2f
from payoff_bounds import line_bounds


def item(idx, med):
    return dict(index=idx, median=med, p10=med * .7, p90=med * 1.3, p_ok=1,
                covered=True, related=True, description="installer hours")


def draw(idx, med, base):
    return {**item(idx, med), "_base": {**item(idx, base), "_src": "base"}}


def test_cross_preserves_the_unchanged_draw_and_fails_on_missing_or_duplicate_indices():
    old = [draw(1, 200, 250), draw(2, 15, 10)]
    new = [draw(2, 25, 35), draw(1, 400, 500)]
    result = prompt.crossed_items(new, old, {1, 2})
    assert [(x["median"], x["_base"]["median"]) for x in result] == [(400, 250), (25, 10)]
    with pytest.raises(ValueError):
        prompt.crossed_items(old, [old[0], old[0]], {1, 2})
    with pytest.raises(ValueError):
        prompt.crossed_items(old, [item(1, 90), old[1]], {1, 2})


def test_prospective_marker_matches_staged_quotes_and_does_not_change_submission(tmp_path, monkeypatch):
    monkeypatch.setattr(c2f, "GAME_LOG", tmp_path / "log")
    items = [draw(1, 430, 190), draw(2, 0, 0)]
    subs = c2f.price_items(items)
    original = c2f.clean(subs)
    c2f.record_role_quotes(items, subs)
    assert c2f.clean(subs) == original
    c2f.append_game_log(8, "submitted 2 lines", .1, subs)
    context, prices = shadow.recorded(c2f.GAME_LOG.read_text())[8]
    assert len(context) == 64 and prices == c2f.role_quotes(items, subs)
    assert prices[2] == (0, 0) and 0 < prices[1][0] <= prices[1][1]
    # Last-write wins; don't use an old shadow record after an unrecorded resubmit.
    c2f.append_game_log(8, "submitted 2 lines", .1, c2f.price_items(items))
    assert not shadow.recorded(c2f.GAME_LOG.read_text())


def test_bounds_contain_true_deltas_across_legal_games_and_are_zero_for_identical_quotes():
    rng = random.Random(474)
    for _ in range(1200):
        t = rng.choice([0, 5, 35, 70])
        cap = max(t * 4, rng.choice([2, 25, 200]))
        prices = [0, 1, 2, 5, 25, 35, 70, 100, 200, 500]
        live, old, new = [rng.choices(prices, k=2) for _ in range(3)]

        def payment(a, b):
            return min(a, cap) if a <= b else 1.5 * a if a <= t else 0

        rows = []
        issuer = reviewer = 0
        for i in range(4):
            a, b = rng.choices(prices, k=2)
            rows.extend([dict(issuer="alpha", reviewer=str(i), accepted=live[0] <= b, amount=payment(live[0], b)),
                         dict(issuer=str(i), reviewer="alpha", accepted=a <= live[1], amount=payment(a, live[1]))])
            issuer += payment(new[0], b) - payment(old[0], b)
            reviewer += payment(a, old[1]) - payment(a, new[1])
        ii, rr = line_bounds(old, new, live, rows)
        assert ii[0] <= issuer <= ii[1] and rr[0] <= reviewer <= rr[1]
        assert line_bounds(new, new, live, rows) == ((0, 0), (0, 0))


def test_known_fair_charge_being_zeroed_has_identifiable_loss():
    rows = [dict(issuer="alpha", reviewer="x", accepted=False, amount=150),
            dict(issuer="x", reviewer="alpha", accepted=True, amount=40)]
    with pytest.raises(ValueError, match="expected 11 opponents"):
        line_bounds((100, 60), (0, 0), (100, 60), rows, expected_opponents=11)
    assert line_bounds((100, 60), (0, 0), (100, 60), rows) == ((-150, -150), (-20, -20))


def test_scoring_a_recorded_block_reproduces_zero_delta_and_rejects_context_changes(tmp_path, monkeypatch, capsys):
    log = tmp_path / "games"
    monkeypatch.setattr(c2f, "GAME_LOG", log)
    monkeypatch.setattr(shadow.bt, "game_log_text", lambda: log.read_text())
    monkeypatch.setattr(shadow.calib, "completed_games", lambda: [8, 9])
    rows = []
    for rival in range(shadow.ev.N_OPP):
        for issuer, reviewer in [("alpha", str(rival)), (str(rival), "alpha")]:
            rows.append(dict(issuer=issuer, reviewer=reviewer, line_item_index=1, amount=0, accepted=True))
    monkeypatch.setattr(shadow.calib, "transactions", lambda g: rows)
    for game in (8, 9):
        items = [draw(1, 0, 0)]
        subs = c2f.price_items(items)
        c2f.record_role_quotes(items, subs)
        c2f.append_game_log(game, "submitted 1 line", .1, subs)
    monkeypatch.setattr(sys, "argv", ["backtest_role_shadow.py", "--from-game", "8", "--through", "9"])
    shadow.main()
    report = capsys.readouterr().out
    assert "0/2 games changed; actual net +0.00; gain [+0.00, +0.00]" in report
    assert report.count("modeled gain +0.00") == 6
    monkeypatch.setattr(c2f, "A_QUANTILE", .4)
    c2f.record_role_quotes(items, subs)
    c2f.append_game_log(9, "submitted 1 line", .1, subs)
    with pytest.raises(SystemExit) as stopped:
        shadow.main()
    assert stopped.value.code == 1 and "Pricing context changed" in capsys.readouterr().err
