"""Calibration checks (no network). Run: python3 -m pytest tests -q"""
import datetime as dt
import importlib.util
import math
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
import calib  # noqa: E402

spec = importlib.util.spec_from_file_location("c2f", ROOT / "c2f.py")
c2f = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c2f)


def test_no_data_means_k_is_one():
    k_a, k_b, *_ = calib.factors([], [])
    assert abs(k_a - 1) < 1e-9 and abs(k_b - 1) < 1e-9


def test_t_above_our_prices_raises_k():
    obs = [(math.log(2.0), math.inf)] * 10  # t >= 2 x reference on 10 lines
    k_a, k_b, *_ = calib.factors(obs, obs)
    assert k_a > 1.05 and k_b > 1.05
    assert k_a <= calib.K_MAX


def test_t_below_our_prices_lowers_k():
    obs = [(-math.inf, math.log(0.7))] * 10  # t < 0.7 x reference on 10 lines
    k_a, k_b, *_ = calib.factors(obs, obs)
    assert k_a < 0.95 and k_b < 0.95
    assert k_a >= calib.K_MIN


def test_apply_keeps_a_below_b_and_zero_lines_zero():
    assert calib.apply(0.0, 0.0, 1.5, 1.2) == (0.0, 0.0)
    a, b = calib.apply(100.0, 105.0, 1.3, 1.1)
    assert a <= b == 115.5


def test_bounds_from_own_transactions():
    tx = [{"issuer": "alpha", "reviewer": "x", "line_item_index": 1, "accepted": False, "amount": 150.0},   # 1.5a: t >= a
          {"issuer": "y", "reviewer": "alpha", "line_item_index": 1, "accepted": False, "amount": 300.0},   # t >= 200
          {"issuer": "alpha", "reviewer": "z", "line_item_index": 2, "accepted": False, "amount": 0.0},     # t < a
          {"issuer": "alpha", "reviewer": "z", "line_item_index": 3, "accepted": True, "amount": 40.0}]     # no info
    b = calib.bounds(tx, {1: (100.0, 110.0), 2: (80.0, 90.0), 3: (40.0, 50.0)})
    assert b == {1: (200.0, math.inf), 2: (0.0, 80.0)}


def test_live_log_reads_k_used(tmp_path):
    p = tmp_path / "GAME_LOG.md"
    p.write_text("# Game log\n\n## Game 5 - 2026-11-21 13:00:00 UTC\n"
                 "- status: **submitted 2 lines**, elapsed 9.0s, model `claude-opus-5-5`, A=q0.30, B_Q=0.40, "
                 "calib k_a=1.200 k_b=1.100\n- lines: 2\n\n| idx | a | b | median | p_ok | item | reason |\n"
                 "|---|---|---|---|---|---|---|\n| 1 | 120.00 | 132.00 | 150 | 0.9 | x | y |\n| 2 | 0.00 | 0.00 | 0 | 0.0 | x | y |\n")
    e = calib.live_log(p)[5]
    assert e["model"] == "claude-opus-5-5" and e["k_a"] == 1.2 and e["k_b"] == 1.1
    assert e["lines"][1] == (120.0, 132.0)


def test_price_items_applies_calib_factors():
    it = {"index": 1, "covered": True, "related": True, "p_ok": 1.0, "p10": 90, "median": 150, "p90": 220}
    base = c2f.price_items([dict(it)])[0]
    c2f.CALIB_K = (1.2, 1.1)
    try:
        s = c2f.price_items([dict(it)])[0]
    finally:
        c2f.CALIB_K = (1.0, 1.0)
    assert s["acceptance_limit"] == round(base["acceptance_limit"] * 1.1, 2)
    assert s["charge_price"] == min(round(base["charge_price"] * 1.2, 2), s["acceptance_limit"])


def test_refresh_never_inside_a_game_window():
    now = dt.datetime(2026, 11, 21, 18, 0, tzinfo=dt.timezone.utc)
    st = {"t": 0.0, "thread": None}
    games = [{"id": 30, "start_time": (now - dt.timedelta(seconds=40)).isoformat()},
             {"id": 29, "start_time": (now - dt.timedelta(seconds=840)).isoformat()}]
    c2f.maybe_refresh_calib(games, {29, 30}, now, st)
    assert st["thread"] is None


def test_stale_reference_replay_is_ignored(tmp_path, monkeypatch):
    ref = tmp_path / "deployed.json"
    ref.write_text('{"cfg": {"model": "m", "a_q": 0.2}, "lines": {"5": {"1": [100.0, 110.0]}}}')
    monkeypatch.setattr(calib, "REF", ref)
    log = {5: {"model": "m", "k_a": 1.25, "k_b": 1.1, "lines": {1: (125.0, 121.0)}}}
    assert calib.reference("m", log, {"model": "m", "a_q": 0.2})[5][1] == (100.0, 110.0)   # cfg matches: replay
    assert calib.reference("m", log, {"model": "m", "a_q": 0.3}) == {}                     # stale: no reference, k = 1


def test_load_ignores_factors_fitted_on_too_few_lines(tmp_path, monkeypatch):
    import json, calib
    p = tmp_path / "calib.json"
    p.write_text(json.dumps({"model": "m", "k_a": 0.914, "k_b": 0.869, "n_a": 7, "n_b": 7}))
    monkeypatch.setattr(calib, "STATE", p)
    monkeypatch.setattr(calib, "MIN_N", 20)
    assert calib.load("m")[:2] == (1.0, 1.0)  # too few lines: k stays 1
    p.write_text(json.dumps({"model": "m", "k_a": 1.2, "k_b": 1.1, "n_a": 48, "n_b": 48}))
    assert calib.load("m")[:2] == (1.2, 1.1)  # enough lines: factors apply
    assert calib.load("other")[:2] == (1.0, 1.0)  # another model: k = 1

def test_reference_falls_back_to_per_model_replay(tmp_path, monkeypatch):
    """A runner on a non-default model (VM on gpt-6-luna) uses backtest/deployed-<model>.json when the shared
    deployed.json is for another config, instead of the few live lines of its own."""
    import json
    shared, per_model = tmp_path / "deployed.json", tmp_path / "deployed-m6.json"
    shared.write_text(json.dumps({"cfg": {"model": "m5"}, "lines": {"5": {"1": [50.0, 55.0]}}}))
    per_model.write_text(json.dumps({"cfg": {"model": "m6"}, "lines": {"5": {"1": [100.0, 110.0]}}}))
    monkeypatch.setattr(calib, "REF", shared)
    monkeypatch.delenv("C2F_CALIB_REF", raising=False)
    assert calib.reference("m6", {}, {"model": "m6"})[5][1] == (100.0, 110.0)   # per-model file wins
    assert calib.reference("m5", {}, {"model": "m5"})[5][1] == (50.0, 55.0)     # shared file still first
    per_model.unlink()
    assert calib.reference("m6", {}, {"model": "m6"}) == {}                      # neither matches: no replay


def test_reference_without_matching_replay_is_empty_not_live_lines(tmp_path, monkeypatch):
    """No replay matches the config -> no observations (k = 1), even if live lines of the same model exist."""
    import json, calib
    ref = tmp_path / "deployed.json"
    ref.write_text(json.dumps({"cfg": {"model": "other", "k_other_base": 0.7}, "lines": {"5": {"1": [10.0, 12.0]}}}))
    monkeypatch.setattr(calib, "REF", ref)
    monkeypatch.delenv("C2F_CALIB_REF", raising=False)
    log = {7: {"model": "m", "k_a": 1.0, "k_b": 1.0, "lines": {1: (20.0, 25.0)}}}
    assert calib.reference("m", log, {"model": "m", "k_other_base": 0.85}) == {}
    # a matching replay is used and extended with later live games of the same model
    ref.write_text(json.dumps({"cfg": {"model": "m", "k_other_base": 0.85}, "lines": {"5": {"1": [10.0, 12.0]}}}))
    out = calib.reference("m", log, {"model": "m", "k_other_base": 0.85})
    assert set(out) == {5, 7} and out[7][1] == (20.0, 25.0)
