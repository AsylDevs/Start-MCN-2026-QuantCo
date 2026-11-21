import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import backtest as bt
import backtest_hourly_roles as score
import c2f
import hourly_review as hourly

INVOICE = "TRADE\nPlumbing\nFROM\nShop\nAMOUNT UNIT TOTAL\n1 Helper hours 5hrsINVOICE"


def sample(rate, covered=True):
    return dict(index=1, description="Helper hours", p10=55, median=70, p90=85, p_ok=.95,
                covered=covered, related=True, reason="Covered work",
                calc=f"5 hours x EUR {rate} net x 1.19")


def run(mixed, monkeypatch, tmp_path):
    monkeypatch.setattr(c2f, "load_case", lambda _: dict(invoice=INVOICE, policy=""))
    monkeypatch.setattr(c2f, "ask_llm", lambda *args: [mixed])
    monkeypatch.setattr(c2f, "SUPER_ENS", True)
    monkeypatch.setattr(c2f, "SPLIT", False)
    monkeypatch.setattr(c2f, "GAME_LOG", tmp_path / "log")
    subs = c2f.analyse(tmp_path)
    reference = c2f.clean(c2f.price_items([mixed]))
    assert c2f.clean(subs) == reference
    c2f.append_game_log(40, "submitted 1 line", .2, subs)
    block = dict(bt.final_log_blocks(c2f.GAME_LOG.read_text()))[40]
    return score.metadata(block, "hourly roles"), reference


def test_permutations_same_final_preserve_each_response_and_score_fallback(monkeypatch, tmp_path):
    def arm(samples):
        return c2f.aggregate([[x] for x in samples])[0]
    primary = [sample(40), sample(60)]
    gemini = arm([sample(80)])
    primary[0]["calc"] += " " * 130
    def mixed(reverse=False, fallback=False):
        lu = arm(primary[::-1] if reverse else primary)
        arms = {"lu_i": lu}
        if not fallback:
            arms["g4_i"] = gemini
        if reverse:
            arms = dict(reversed(list(arms.items())))
        return {**(lu if fallback else gemini), "_super": arms}
    a, public = run(mixed(), monkeypatch, tmp_path)
    b, again = run(mixed(True), monkeypatch, tmp_path)
    assert a == b and public == again
    row = a["lines"]["1"]
    assert row["candidate"] == [386.75, 386.75]  # equal arm votes: 5*65*1.19
    assert a["availability"] == "both providers" and a["family"] == "plumbing"
    assert len(row["evidence"]["lu_i"]) == 2
    assert {s["net_hourly_rate"] for s in row["evidence"]["lu_i"]} == {40, 60}
    assert max(len(s["calc"]) for s in row["evidence"]["lu_i"]) > 120
    partial, _ = run(mixed(fallback=True), monkeypatch, tmp_path)
    assert partial["availability"] == "provider fallback" and partial["lines"]["1"]["candidate"] == [297.5, 297.5]


def test_dissent_missing_samples_and_unparseable_formulas(monkeypatch, tmp_path):
    pos = c2f.aggregate([[sample(60)]])[0]
    for other, status in ((c2f.aggregate([[sample(60, False)]])[0], "veto"),
                          (sample(60), "missing sample archive")):
        recorded, _ = run({**pos, "_super": {"lu_i": pos, "g4_i": other}}, monkeypatch, tmp_path)
        row = recorded["lines"]["1"]
        assert row["status"] == status and row["candidate"] == row["reference"]
    broken = sample(40)
    broken["calc"] = "5 hours x EUR 40 net x 1.19 = 9999 EUR"
    arm = c2f.aggregate([[broken]])[0]
    recorded, _ = run({**arm, "_super": {"lu_i": arm}}, monkeypatch, tmp_path)
    assert recorded["lines"]["1"]["evidence"]["lu_i"][0]["status"] == "inconsistent calculation"


def test_operational_report_uses_all_roles_and_drops_whole_family():
    rows = []
    for n in range(11):
        rows.extend([dict(issuer="alpha", reviewer=str(n), accepted=False, amount=150, line_item_index=1),
                     dict(issuer=str(n), reviewer="alpha", accepted=False, amount=300, line_item_index=1)])
    old = {1: (100, 100, 110)}
    def game(g, family, mode, candidate):
        rec = dict(family=family, availability=mode, lines={1: dict(reference=[100, 100], candidate=candidate)})
        return score.score_game(g, rec, old, rows)
    full = game(2, "pipe", "both providers", [200, 200])
    fallback = game(3, "pipe", "provider fallback", [200, 200])
    noop = game(4, "paint", "both providers", [100, 100])
    report = score.report([full, fallback, noop])
    assert full["gain"] == {"issuer": [1650, 1650], "insurer": [1100, 1100], "combined": [2750, 2750]}
    assert report["overall"]["games"] == 3 and report["providers"]["provider fallback"]["games"] == 1
    assert report["without_best_family"]["combined"] == dict(removed="pipe", games=1, gain=[0, 0])
    with pytest.raises(ValueError, match="incomplete"):
        score.score_game(2, dict(lines={}), old, rows[:-1])


def test_restriction_in_disagreeing_response_blocks_full_gross(monkeypatch, tmp_path):
    restricted = sample(50)
    restricted["reason"] = "Scaled rateably under EUR 500 sub-limit."
    arm = c2f.aggregate([[sample(50)], [restricted]])[0]
    result, _ = run({**arm, "_super": {"lu_i": arm}}, monkeypatch, tmp_path)
    row = result["lines"]["1"]
    assert row["status"] == "veto" and row["candidate"] == row["reference"]


def test_replay_uses_last_successful_final_and_refuses_missing_marker(monkeypatch, tmp_path):
    arm = c2f.aggregate([[sample(55)]])[0]
    run({**arm, "_super": {"lu_i": arm}}, monkeypatch, tmp_path)
    log = c2f.GAME_LOG.read_text()
    live = bt.live_submissions(log)[40][1]
    rows = [r for n in range(11) for r in [
        dict(issuer="alpha", reviewer=str(n), line_item_index=1, accepted=True, amount=live[0]),
        dict(issuer=str(n), reviewer="alpha", line_item_index=1, accepted=True, amount=0)]]
    output = tmp_path / "report.json"
    monkeypatch.setattr(bt, "game_log_text", lambda: c2f.GAME_LOG.read_text())
    monkeypatch.setattr(score.calib, "completed_games", lambda: [40])
    monkeypatch.setattr(score.calib, "transactions", lambda g: rows)
    monkeypatch.setattr(sys, "argv", ["score", "--from-game", "40", "--through", "40", "--output", str(output)])
    score.main()
    assert json.loads(output.read_text())["providers"]["provider fallback"]["games"] == 1
    c2f.append_game_log(40, "submitted 1 line", .3, c2f.price_items([arm]))
    with pytest.raises(SystemExit):
        score.main()
