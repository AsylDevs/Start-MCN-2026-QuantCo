import copy
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import backtest as bt
import backtest_scoped as replay
import c2f
import scoped_pricing as pricing

CLAUSE = "5.1(f) locating the leak, incl. technician   EUR 1,000 per insured event"
INVOICE = "TRADE\nLeak Detection\nFROM\nFirm\nAMOUNT UNIT TOTAL\n1 Indoor leak detection 1flat rate\nINVOICE"


def test_median_uses_current_invoice_and_respects_coverage_and_explicit_caps():
    assert pricing.scopes(INVOICE, CLAUSE)[1] == ("leak detection", 1000, [])
    assert pricing.scopes(INVOICE, "")[1] == ("leak detection", None, [])
    assert pricing.scopes(INVOICE, CLAUSE + "\n" + CLAUSE)[1] == ("leak detection", 0, [])
    assert pricing.scopes(INVOICE.replace("Indoor leak detection", "Camera hire"), CLAUSE) == {}
    assert pricing.scopes(INVOICE + "\n" + INVOICE.replace("1 Indoor", "2 Indoor"), CLAUSE)[1][1] == 0
    bundled = INVOICE.replace("\nINVOICE", "\n2 Measurement technician 2.5 hrs\nINVOICE")
    _, cap, siblings = pricing.scopes(bundled, CLAUSE)[1]
    assert pricing.available(cap, siblings, {2: (250, 300)}) == 700
    assert pricing.available(cap, siblings, {}) == 0
    assert pricing.quote((150, 180), (240, 290, 333), 1000, 2000) == (333, 333)
    assert pricing.quote((150, 180), (240, 290, 333), 0, 2000) == (150, 180)
    assert pricing.quote((0, 0), (240, 290, 333), 1000, 2000) == (0, 0)
    assert pricing.quote((150, 180), (0, 0, 333), None, 2000) == (150, 180)
    assert pricing.quote((150, 180), (700, 900, 1300), 1000, 2000) == (1000, 1000)
    assert pricing.quote((150, 180), (700, 900, 1300), None, 800) == (800, 800)


def test_normal_runner_records_primary_provider_and_both_shadows_without_changing_payload(tmp_path, monkeypatch):
    monkeypatch.setattr(c2f, "SUPER_ENS", True)
    monkeypatch.setattr(c2f, "GAME_LOG", tmp_path / "games")
    monkeypatch.setattr(c2f, "load_case", lambda root: {"policy": CLAUSE, "invoice": INVOICE})

    def item(m):
        return dict(index=1, description="Indoor leak detection", median=m, p10=.8*m,
                    p90=1.2*m, p_ok=1, covered=True, related=True)

    mixed = {**item(210), "_super": {"g4_i": item(210), "lu_i": item(110), "lu_b": item(550)}}
    failed_gemini = {"index": 2, "_super": {"lu_i": item(110)}}
    assert c2f.provider_coverage([mixed, failed_gemini]) == dict(lines=2, gemini=1, primary=2, both=1)
    monkeypatch.setattr(c2f, "ask_llm", lambda *args: [mixed])
    plain = c2f.price_items([mixed])
    subs = c2f.analyse(tmp_path)
    assert c2f.clean(subs) == c2f.clean(plain)
    primary = c2f._price_line({**item(550), "_src": "base"}, 1)
    expected = (primary["charge_price"], primary["acceptance_limit"])
    assert subs[0]["_scope_base"] == (*expected, primary["_med"])
    assert subs[0]["_scope_quote"] == (primary["_med"], primary["_med"])
    shape = c2f.role_quotes([{**item(110), "_base": {**item(550), "_src": "base"}}], plain)
    assert c2f.role_quotes([mixed], plain) == shape
    c2f.append_game_log(2, "submitted 1 line", 1, subs)
    rec = replay.marker(dict(bt.final_log_blocks(c2f.GAME_LOG.read_text()))[2])
    assert tuple(rec[1][1]["base"]) == (*expected, primary["_med"])
    assert rec[1][1]["combined"] == list(subs[0]["_scope_role_quote"])
    monkeypatch.setattr(c2f, "SPECIALIST_MEDIAN", True)
    selected = c2f.analyse(tmp_path)
    assert c2f.clean(selected)[0]["charge_price"] == primary["_med"]
    assert selected[0]["_scope_ref"] == (plain[0]["charge_price"], plain[0]["acceptance_limit"])
    assert c2f.run_cfg()["specialist_policy"] == pricing.VERSION
    del mixed["_super"]["lu_b"]
    fallback = c2f.analyse(tmp_path)[0]
    assert fallback["_scope_base"] is None
    assert fallback["_scope_quote"] == fallback["_role_shadow"] == (fallback["charge_price"], fallback["acceptance_limit"])


def test_all_settled_games_and_chronological_pooled_control():
    games = replay.load_fixture(replay.FIXTURE)
    actual, intervals, _, _, changed = replay.replay_cash(games)
    assert [(g, len(rows)) for g, rows in changed.items() if rows] == [(20, 2), (27, 1), (34, 2)]
    assert sum(actual.values()) == pytest.approx(8135.065)
    assert sum(n for g, n in actual.items() if g <= 38) == pytest.approx(15_211.795)
    assert len(games[39]) == 15 and not changed[39]
    assert intervals[38]["specialist median"] == [0., 0.]
    assert sum(v["service-base-v1"][0] for v in intervals.values()) == pytest.approx(3672.13)
    assert sum(v["specialist median"][0] for v in intervals.values()) == pytest.approx(17760.07, abs=.006)
    assert sum(v["pooled type floor"][0] for v in intervals.values()) == pytest.approx(16378.73, abs=.006)
    assert all(v["pooled type floor"] == v["base quotes"] for g, v in intervals.items() if g <= 27)
    past = {g: lines for g, lines in games.items() if g <= 34}
    assert replay.replay_cash(past)[1][34] == intervals[34]
    broken = copy.deepcopy(games[20])
    broken[1]["matches"].pop()
    with pytest.raises(ValueError, match="incomplete"):
        replay.unpack(broken)


def test_cache_provenance_and_concurrent_writes(tmp_path, monkeypatch):
    settings = dict(vars(c2f))
    settings.update(SUPER_ENS=False, SPLIT=False)
    ordinary = SimpleNamespace(**settings)
    old = bt.cache_key(2, ordinary)
    settings["SUPER_ENS"] = True
    mixed = bt.cache_key(2, SimpleNamespace(**settings))
    settings["GEMINI_THINK"] += 1
    assert len({old, mixed, bt.cache_key(2, SimpleNamespace(**settings))}) == 3
    assert not bt.samples_match_mode([{"_super": {}}], False)
    assert not bt.samples_match_mode([{"_super": {"lu_b": {"index": 1}}}], True)
    assert bt.samples_match_mode([{"index": 1, "_super": {"lu_b": {"index": 1}, "g4_i": {"index": 1}}}], True)
    assert not bt.samples_match_mode([{"index": 1, "_super": {"lu_b": {"index": 2}, "g4_i": {"index": 1}}}], True)
    assert bt.comparison_config({"model": "luna", "super_ens": False}) == {"model": "luna"}
    cache = tmp_path / "cache.json"
    monkeypatch.setattr(bt, "CACHE", cache)
    with ThreadPoolExecutor(4) as threads:
        list(threads.map(lambda i: bt.store_draw(str(i), [{"index": i}]), range(12)))
    assert len(json.loads(cache.read_text())) == 12 and bt.store_draw("1", [{"index": 99}]) == [{"index": 1}]


def test_prospective_scoring_uses_final_successful_record_and_requires_every_game(tmp_path, monkeypatch, capsys):
    from backtest_scoped import score_recorded
    monkeypatch.setattr(c2f, "GAME_LOG", tmp_path / "games")
    monkeypatch.setattr(bt, "game_log_text", lambda: c2f.GAME_LOG.read_text())
    monkeypatch.setattr(bt, "OVERRIDE", {})
    monkeypatch.setattr(replay.calib, "completed_games", lambda: [8, 9])
    rows = replay.unpack({1: {"matches": [[True, 0, True, 0] for _ in range(11)]}})
    monkeypatch.setattr(replay.calib, "transactions", lambda g: rows)
    s = {"index": 1, "charge_price": 0, "acceptance_limit": 0, "_med": 0, "_desc": "excluded", "_note": "",
         "_scope_context": "test",
         "_role_shadow": (0, 0), "_role_context": "role-test"}
    for g in (8, 9):
        c2f.append_game_log(g, "submitted 1 line", .1, [s])
    score_recorded(8, 9, combined=True)
    assert "0 changed lines" in capsys.readouterr().out
    c2f.append_game_log(9, "submitted 1 line", .1, [{k: v for k, v in s.items() if not k.startswith("_scope")}])
    with pytest.raises(ValueError, match="missing settlement or final"):
        score_recorded(8, 9)


def test_recorded_opt_in_compares_with_preselection_quotes(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(c2f, "GAME_LOG", tmp_path / "games")
    monkeypatch.setattr(bt, "game_log_text", lambda: c2f.GAME_LOG.read_text())
    monkeypatch.setattr(bt, "OVERRIDE", {})
    monkeypatch.setattr(replay.calib, "completed_games", lambda: [9])
    # Every rival rejects our fair 200 charge, and invoices our team 100.
    rows = replay.unpack({1: {"matches": [[False, 300, True, 100] for _ in range(11)]}})
    monkeypatch.setattr(replay.calib, "transactions", lambda g: rows)
    sub = dict(index=1, charge_price=200, acceptance_limit=200, _med=200, _desc="Assessment", _note="",
               _scope_context="trial", _scope_ref=(100, 200), _scope_quote=(200, 200))
    c2f.append_game_log(9, "submitted 1 line", .2, [sub])
    replay.score_recorded(9, 9)
    out = capsys.readouterr().out
    assert "1 changed lines" in out and "Issuer gain [1650.00, 2200.00]" in out


def test_draw_export_verifies_the_accepted_final_digest_and_ignores_overwritten_draws(tmp_path, monkeypatch):
    monkeypatch.setattr(c2f, "GAME_LOG", tmp_path / "games")
    folder = tmp_path / "draws"
    subs = c2f.price_items([{"index": 1, "median": 0}])
    for med in [10, 30]:
        inputs = [{"index": 1, "median": med}]
        digest = bt.archive_draw(folder, 9, inputs)
        subs[0]["_draw_digest"] = digest
        c2f.append_game_log(9, "submitted 1 line", .1, subs)
    log = c2f.GAME_LOG.read_text()
    assert replay.export_draws(log, folder, 9, 9) == {bt.cache_key(9): inputs}
    (folder / f"{digest}.json").write_text("{}")
    with pytest.raises(ValueError, match="invalid or duplicated"):
        replay.export_draws(log, folder, 9, 9)

@pytest.mark.parametrize("disk_failure", [False, True])
def test_play_archives_only_after_final_acceptance_and_still_logs_disk_failure(tmp_path, monkeypatch, disk_failure):
    monkeypatch.setattr(c2f, "GAME_LOG", tmp_path / "games")
    monkeypatch.setattr(c2f, "SUPER_ENS", True)
    monkeypatch.setattr(c2f, "SPLIT", False)
    monkeypatch.setattr(c2f, "LOG_DIR", tmp_path / "runs")
    for name in ("load_calib", "get_key", "find_case_zip", "decrypt", "log_run", "append_decisions"):
        monkeypatch.setattr(c2f, name, lambda *a, **kw: None)
    submitted = []
    monkeypatch.setattr(c2f, "submit", lambda g, payload: submitted.append(payload) or payload)
    draws = [{"index": 1, "median": 0}]
    subs = c2f.price_items(draws)

    def run_case(root, fast, deadline, final_inputs):
        fast(subs)
        final_inputs.extend(draws)
        return subs

    save = bt.archive_draw

    def archive(folder, game, items, pipeline):
        assert len(submitted) == 2 and items == draws
        if disk_failure:
            raise OSError("full")
        return save(folder, game, items, pipeline)

    monkeypatch.setattr(c2f, "analyse", run_case)
    monkeypatch.setattr(bt, "archive_draw", archive)
    c2f.play(9)
    log = c2f.GAME_LOG.read_text()
    blocks = dict(bt.final_log_blocks(log))
    assert 9 in blocks and "FAILED" not in log
    assert log.count("- provider coverage:") == 1
    assert log.count("- pricing draw:") == int(not disk_failure)
    if not disk_failure:
        assert replay.export_draws(log, c2f.LOG_DIR / "model-inputs", 9, 9) == {bt.cache_key(9): draws}
