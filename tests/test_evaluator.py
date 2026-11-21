"""Evaluator (backtest.py / backtest_ev.py) checks, no network. Run: python3 -m pytest tests -q"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import backtest as bt  # noqa: E402
import backtest_ev as ev  # noqa: E402


def line(zone, acc, lo=100.0, hi=math.inf):
    return {"lo": lo, "hi": hi, "known": [], "unk": 0, "live_b": 0.0, "zone": zone, "acc": acc,
            "fair_acc": acc if zone == "fair" else ev.FAIR_ACC, "over_acc": acc if zone == "over" else ev.OVER_ACC}


def test_opp_rates_fall_back_until_enough_lines():
    data = {1: {1: line("fair", 9)}, 2: {1: line("over", 8)}}
    assert ev.opp_rates(data, 3) == (ev.FAIR_ACC, ev.OVER_ACC)  # 1 line per zone < RATE_MIN


def test_opp_rates_use_only_past_games_in_window():
    data = {g: {L: line("fair", 7) for L in range(ev.RATE_MIN)} for g in range(1, 4)}
    data[4] = {L: line("fair", 1) for L in range(ev.RATE_MIN)}  # the scored game itself must not leak in
    assert ev.opp_rates(data, 4)[0] == 7
    data[0] = {L: line("fair", 11) for L in range(ev.RATE_MIN)}
    assert ev.opp_rates(data, 4, window=2)[0] == 7  # games 2-3 only


def test_fill_rates_keeps_a_lines_own_observed_count():
    data = {g: {L: line("over", 6) for L in range(ev.RATE_MIN)} for g in range(1, 3)}
    data[3] = {1: line("fair", 9), 2: line(None, 0)}
    ev.fill_rates(data)
    assert data[3][1]["fair_acc"] == 9 and data[3][1]["over_acc"] == 6   # own fair count kept, over estimated
    assert data[3][2]["over_acc"] == 6 and data[3][2]["fair_acc"] == ev.FAIR_ACC


def test_overcharge_costs_less_when_opponents_accept_more():
    d = line(None, 0, lo=0.0, hi=100.0)   # proven a > t at 100
    d["over_acc"] = ev.OVER_ACC
    low = ev.line_ev(150.0, 0.0, d, "base")
    d["over_acc"] = 6.0
    assert ev.line_ev(150.0, 0.0, d, "base") > low


def test_scenarios_are_three_tuples_with_wider_base_cap():
    assert all(len(v) == 3 for v in ev.PRIORS.values())
    assert ev.PRIORS["base"][0] >= 2.0


def test_vm_log_entry_overrides_repo_entry(monkeypatch, tmp_path):
    row = "| 1 | {a} | {b} | 100 | 0.9 | item | reason |"
    repo = f"## Game 7 - x\n- status: **submitted 1 lines**\n{row.format(a=50, b=60)}\n"
    vm = f"## Game 7 - y\n- status: **submitted 1 lines**\n{row.format(a=70, b=80)}\n## Game 8 - z\n- status: **submitted 1 lines**\n{row.format(a=1, b=2)}\n"
    (tmp_path / "GAME_LOG.md").write_text(repo)
    monkeypatch.setattr(bt, "ROOT", tmp_path)
    monkeypatch.setattr(bt, "vm_file", lambda name: vm if name == "GAME_LOG.md" else "")
    monkeypatch.setattr(bt, "OVERRIDE", {})
    live = bt.live_submissions()
    assert live[7][1][:2] == (70.0, 80.0) and live[8][1][:2] == (1.0, 2.0)
    monkeypatch.setenv("C2F_NO_VM_LOGS", "1")
    assert 8 not in bt.live_submissions()


def test_coverage_warning_lists_missing_games(capsys):
    assert bt.coverage_warning({1: {}, 3: {}}, {0, 1, 2, 3, 4}) == [2, 4]
    assert "WARNING" in capsys.readouterr().out


def test_stress_keeps_real_issuer_receipts_and_caps_higher_quotes():
    d = dict(live_a=100, live_income=270, over_acc=3, zone="over", observed_cap=90, cap_min=90)
    assert ev.issuer_income(100, 15, d, True) == 270
    assert ev.issuer_income(200, 15, d, True) == 135  # 1.5 acceptors x capped EUR 90
    assert ev.issuer_income(200, 15, d, False) == 600
    d.update(observed_cap=None, cap_min=110)
    assert ev.issuer_income(200, 15, d, True) == 165


def test_holdout_needs_full_coverage_and_survives_removal_of_best_game():
    assert ev.holdout_verdict([5], [[5, 0]], 3) == "INCOMPLETE HOLDOUT"
    assert ev.holdout_verdict([5], [[8, -3, 1]], 3).startswith("FRAGILE")
    assert ev.holdout_verdict([5], [[8, 3, -1]], 3) == "WINS"
