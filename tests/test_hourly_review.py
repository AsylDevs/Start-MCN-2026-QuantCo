from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import backtest
import c2f
import hourly_review as hourly
from backtest_service import recorded_limits


def invoice(*rows):
    return "ITEMS\nAMOUNT UNIT TOTAL\n" + "\n".join(rows) + "INVOICE"


def sub(index, calc, reason="Covered repair.", a=160, b=180):
    return dict(index=index, charge_price=a, acceptance_limit=b, _desc="Labor", _med=200,
                _note=f"{reason} calc: {calc} [super arms=['lu_i'] med=200]")


def test_quantity_allocation_and_duplicate_scope():
    case = invoice("1 Service technician hours 9hrs", "2 Service technician hours 9hrs")
    case += invoice("3 Service technician hours 9hrs", "4 Helper equipment hire 4hrs")
    subs = [sub(i, "3 hours x €70 net x 1.19") for i in range(1, 5)]
    got = hourly.review(case, subs, 1500)
    assert set(got) == {1, 2, 3}
    assert got[1]["allowed_hours"] == 3 and got[1]["billed_hours"] == 9
    assert got[1]["repeated"] and got[1]["billed"] == got[2]["calculated"] == 249.90
    assert got[3]["billed"] == 749.70 and not got[3]["repeated"]


@pytest.mark.parametrize("calc,reason,b", [
    ("2 hrs x €90 net x 1.19 = 500 EUR", "Covered", 20),
    ("2 hrs x €90 net x 1.19 less 50% deductible", "Covered", 20),
    ("3 hrs x €90 net x 1.19", "Covered", 20),
    ("2 hrs x €90 net x 1.19", "Duplicate attendance", 20),
    ("2 hrs x €90 net x 1.19", "Excluded", 0),
    ("2 hrs x USD 90 net x 1.19", "Covered", 20),
    ("", "Partially covered", 20),
])
def test_abstention(calc, reason, b):
    record = hourly.review(invoice("1 Helper hours 2hrs"), [sub(1, calc, reason, b=b)], 1500)[1]
    assert record["calculated"] == record["billed"] == b


def test_runner_and_recorded_replay(tmp_path, monkeypatch):
    items = [dict(index=1, description="Helper hours", covered=True, related=True,
                  p_ok=1, p10=150, median=200, p90=250,
                  reason="Covered. calc: 5.75 hrs x 45.00 EUR/h net = 258.75 x 1.19 = 307.91 EUR")]
    case = dict(invoice=invoice("1 Helper hours 5.75hrs"), policy="")
    monkeypatch.setattr(c2f, "load_case", lambda root: case)
    monkeypatch.setattr(c2f, "ask_llm", lambda *a: items)
    monkeypatch.setattr(c2f, "GAME_LOG", tmp_path / "log")
    subs = c2f.analyse(tmp_path)
    assert c2f.clean(subs) == c2f.clean(c2f.price_items(items))
    assert subs[0]["_hourly_review"][1]["calculated"] == 307.91
    c2f.append_game_log(1, "submitted 1 line", 1, subs)
    text = c2f.GAME_LOG.read_text()
    assert recorded_limits(text, hourly.ALLOWED) == {1: {1: 307.91}}
    assert 1 in dict(backtest.final_log_blocks(text))
    with pytest.raises(ValueError):
        hourly.review(invoice("1 Helper hours 2hrs", "1 Helper hours 4hrs"), subs, 1000)
    with pytest.raises(ValueError):
        hourly.review("invalid table", subs, 1000)


@pytest.mark.parametrize("calc", [
    "1 skilled hour × €65 net × 1.19 = €77.35 gross.",
    "1 h x EUR 65 net/hour = EUR 65 net; x 1.19 VAT",
])
def test_equivalent_hourly_formulas(calc):
    record = hourly.review(invoice("1 Skilled worker hours 1hrs"), [sub(1, calc, a=50, b=60)], 1000)[1]
    assert record["calculated"] == 77.35
