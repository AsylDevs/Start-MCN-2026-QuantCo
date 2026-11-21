import gzip
import json
from pathlib import Path

import pytest

import repair_fields as rf
import repair_shadow as shadow

INVOICE = """INVOICE NO. 1
TRADE
Plumbing
FROM Contractor 1
AMOUNT UNIT TOTAL
1 Technician labour 2hrs
2 Technician labour 1hrs
3 Copper pipe 6m
INVOICE NO. 2
TRADE
Plumbing
FROM Contractor 2
AMOUNT UNIT TOTAL
4 Technician labour 1hrs
"""


def test_evidence_and_contractor_boundaries(monkeypatch):
    rows = [dict(index=i, kind="labour", scope="supported", quantity="consistent", overlaps_with=None,
                 evidence="trade work") for i in range(1, 5)]
    monkeypatch.setattr(rf.c2f, "ask_llm_once", lambda *args: rows)
    case = dict(invoice=INVOICE, description="Trade work")
    fields = rf.classify(case)["fields"]
    assert [i for i, f in fields.items() if f["eligible"]] == ["1", "4"]
    assert fields["2"]["repeated_title"]
    rows[0]["evidence"] = "Invented evidence"
    rows[3]["overlaps_with"] = 1
    assert not any(f["eligible"] for f in rf.classify(case)["fields"].values())
    rows[3]["overlaps_with"] = 4
    with pytest.raises(ValueError, match="invalid classification"):
        rf.classify(case)


def test_comparables_use_earlier_games_matching_spec_and_units():
    fields = {"fields": {str(i): dict(kind="material" if i == 3 else "labour", quantity="conflict")
                         for i in range(1, 5)}}
    case = dict(invoice=INVOICE)
    row = dict(line_item_index=3, reviewer="rival", issuer="alpha", accepted=False, amount=30.)
    matches = rf.material_history(44, case, fields, [(40, INVOICE, [row]), (41, INVOICE.replace("6m", "6pcs"), [row])])
    assert matches == {3: [dict(game=40, line=3, fair_lower=20.)]}
    with pytest.raises(ValueError, match="predate"):
        rf.material_history(44, case, fields, [(44, INVOICE, [row])])


def test_frozen_luna_route_changes_only_selected_limits():
    path = Path(shadow.__file__).parent / "research/standard-repair/game44-luna.json.gz"
    with gzip.open(path, "rt") as f:
        data = json.load(f)["44"]
    c, ref, fields = data["candidate"], data["control"], data["classification"]
    result = rf.route(c, ref, fields)
    changes = []
    for old, new in zip(ref["quotes"], result["quotes"]):
        assert new["charge_price"] == old["charge_price"]
        if new != old:
            assert new["acceptance_limit"] > old["acceptance_limit"]
            changes.append(new["index"])
    assert changes == [9, 10]
    with pytest.raises(ValueError, match="mismatch"):
        rf.route(c, ref, dict(fields, model="different"))
    from backtest_scoped import unpack
    lines = {int(i): line for i, line in data["lines"].items()}
    _, insurer, _ = shadow.score(result, {i: l["live"] for i, l in lines.items()}, unpack(lines), ref)
    assert insurer == pytest.approx([1880.58, 1880.58], abs=0.01)
