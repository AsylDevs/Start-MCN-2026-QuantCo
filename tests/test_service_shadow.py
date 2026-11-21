import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import backtest_service as replay
import c2f
from docs.research.results_through_game_30 import game
from service_shadow import annotate, service_fees


def invoice(trade, rows):
    return f"2026TRADE\n{trade}\nFROM\ntrade firm\nITEMS\nPOS. DESCRIPTION AMOUNT UNIT TOTAL\n{rows}INVOICE\n"


def test_shadow_uses_contractor_scope_and_survives_logging(tmp_path, monkeypatch):
    text = invoice("Damage Assessment", "1 Damage assessment and inspection 1flat rate")
    text += invoice("Leak Detection", "2 Indoor leak detection 1flat rate\n3 Measurement technician 2.5 hrs\n4 Vehicle costs 1hrs")
    text += invoice("Plumbing", "5 Vehicle costs 1flat rate")
    assert service_fees(text) == {1: 240, 2: 156.5}
    subs = [dict(index=i, charge_price=25, acceptance_limit=b, _desc="test", _note="reason")
            for i, b in [(1, 100), (2, 180), (3, 0)]]
    original = c2f.clean(subs)
    annotate(subs, text)
    assert c2f.clean(subs) == original
    path = tmp_path / "GAME_LOG.md"
    monkeypatch.setattr(c2f, "GAME_LOG", path)
    c2f.append_game_log(1, "submitted 3 lines", 4, subs)
    assert replay.recorded_limits(path.read_text()) == {1: {1: 240}}
    c2f.append_game_log(1, "submitted 3 lines", 5, original_with_note(original))
    assert replay.recorded_limits(path.read_text()) == {}   # unmeasured later final supersedes shadow


def original_with_note(subs):
    return [{**s, "_desc": "item", "_note": "reason"} for s in subs]


def test_scope_requires_one_explicit_flat_service():
    assert service_fees(invoice("Leak Detection", "2 Indoor leak detection incl. measurement technician\nand vehicle1flat rate")) == {2: 400}
    for rows in ["1 Thermal imaging camera (leak detection) 1flat rate", "1 Indoor leak detection 11flat rate",
                 "1 Indoor leak detection and repair 1flat rate", "1 Leak detection call-out 1pcs",
                 "1 Indoor leak detection 1flat rate\n2 Unspecified equipment 1pcs"]:
        assert not service_fees(invoice("Leak Detection", rows))
    assert not service_fees(invoice("Electronics Retail", "1 Damage assessment and inspection 1flat rate"))
    assert replay.proposed_limit(0, 240) == 0


def test_reviewer_gain_includes_hidden_bill_exposure_only_if_above_known_fair_range():
    def row(issuer, paid, accepted=False):
        return dict(line_item_index=1, issuer=issuer, reviewer="other" if issuer == "alpha" else "alpha",
                    amount=paid, accepted=accepted)
    rows = [row("other", 150), row("other", 0), row("other", 20, True), row("alpha", 180)]
    assert replay.net_gain(rows, 1, 120, 85, 100) == (50, 50)
    assert replay.net_gain(rows, 1, 120, 85, 160) == (-110, 50)
    assert replay.net_gain(rows, 1, 120, 85, 85) == (0, 0)


def test_scorecard_counts_zero_income_positive_charge_and_excess_only_once():
    rows = [dict(line_item_index=i, issuer="alpha", reviewer="other", amount=0, accepted=(i == 2)) for i in (1, 2)]
    rows.append(dict(line_item_index=1, issuer="other", reviewer="alpha", amount=90, accepted=False))
    s = game(rows, {1: (50, 55, 70), 2: (0, 0, 0)})
    assert (s["priced"], s["own_acc"], s["own_rej0"]) == (1, 0, 1)
    assert (s["net"], s["paid"], s["excess"]) == (-90, 90, 30)


def test_specialist_base_uses_logged_component_only_on_eligible_covered_line(tmp_path, monkeypatch):
    from service_shadow import BASE_VERSION
    from backtest_service import logged_base_limits
    invoice_text = invoice("Leak Detection", "1 Indoor leak detection 1flat rate\n2 Measurement technician 2.5 hrs")
    items = [dict(index=idx, charge_price=45, acceptance_limit=50, _base_limit=200,
                  _desc="item", _note="reason [ens base med 230, a/b 150/200.0] [calib k_a 1.2]")
             for idx in (1, 2)]
    original = c2f.clean(items)
    annotate(items, invoice_text)
    assert c2f.clean(items) == original
    assert [s["_specialist_base_b"] for s in items] == [200, 50]
    monkeypatch.setattr(c2f, "GAME_LOG", tmp_path / "games")
    c2f.append_game_log(34, "submitted 2 lines", 2, items)
    text = c2f.GAME_LOG.read_text()
    assert replay.recorded_limits(text, BASE_VERSION) == {34: {1: 200}}
    assert logged_base_limits(text.splitlines(), {1}) == {1: 200}
