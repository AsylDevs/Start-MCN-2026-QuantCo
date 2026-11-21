import json

import pytest

import repair_shadow as shadow


def item(index):
    return dict(index=index, description="Helper labour", covered=True, related=True,
                p_ok=1, p10=50, median=60, p90=70, calc="1 h x rate", reason="supports repair")


def test_pair_reads_case_without_incumbent_and_preserves_exclusions(monkeypatch, tmp_path):
    (tmp_path / "description.txt").write_text("A repair and an added sensor")
    (tmp_path / "policy.txt").write_text("Repair payable")
    pdf = tmp_path / "invoices.pdf"
    pdf.touch()
    monkeypatch.setattr(shadow.c2f, "pdf_text", lambda p: "AMOUNT UNIT TOTAL\n1 Helper 1hrs\n2 Sensor 1pcs")
    def ask(case, temperature, prompt):
        assert set(case) == {"description", "policy", "invoice", "invoice_pdf", "images"}
        return [item(1), dict(item(2), covered=False, p_ok=0, p10=0, median=0, p90=0)]
    monkeypatch.setattr(shadow.c2f, "ask_llm_once", ask)
    result = shadow.collect(43, tmp_path, 2)
    assert set(result["prompts"].values()) == set(shadow.prompts().values())
    assert len(set(result["prompts"].values())) == 2
    assert all(len(draws) == 2 for draws in result["draws"].values())
    helper, sensor = result["quotes"]
    assert 0 < helper["charge_price"] <= helper["acceptance_limit"]
    assert sensor["charge_price"] == sensor["acceptance_limit"] == 0
    path = tmp_path / "record.json"
    shadow.save(path, result)
    with pytest.raises(FileExistsError):
        shadow.save(path, {})
    assert json.loads(path.read_text()) == result


@pytest.mark.parametrize("rows", [[item(1), item(1)], [item(1)], [item(1), dict(item(2), p10=90)],
                                   [item(1), dict(item(2), p_ok=float("nan"))]])
def test_reject_incomplete_or_malformed_draw(rows):
    with pytest.raises(ValueError):
        shadow.validate(rows, {1, 2})


def test_score_zero_incumbent_with_distinct_role_gains():
    rows = []
    for opponent in range(11):
        rows.extend([dict(line_item_index=1, issuer="alpha", reviewer=str(opponent), accepted=True, amount=0),
                     dict(line_item_index=1, issuer=str(opponent), reviewer="alpha", accepted=False, amount=150)])
    record = {"quotes": [dict(index=1, charge_price=80, acceptance_limit=100)]}
    issuer, insurer, both = shadow.score(record, {1: (0, 0, 0)}, rows)
    assert issuer == [880, 1320]
    assert insurer == [550, 550]
    assert both == [1430, 1870]
    with pytest.raises(ValueError):
        shadow.score(record, {1: (0, 0, 0)}, rows[:-2])


def test_reference_uses_live_quotes_to_interpret_settlements():
    rows = []
    for opponent in range(11):
        rows.extend([dict(line_item_index=1, issuer="alpha", reviewer=str(opponent), accepted=True, amount=0),
                     dict(line_item_index=1, issuer=str(opponent), reviewer="alpha", accepted=False, amount=150)])
    meta = dict(game=43, version=shadow.VERSION, config={}, samples=3, files={"invoices.pdf": "hash"})
    candidate = dict(meta, quotes=[dict(index=1, charge_price=80, acceptance_limit=100)])
    reference = dict(meta, treatment="control", quotes=[dict(index=1, charge_price=80, acceptance_limit=99)])
    assert shadow.score(candidate, {1: (0, 0)}, rows, reference) == ([0, 0], [550, 550], [550, 550])
    with pytest.raises(ValueError, match="same case"):
        shadow.score(candidate, {1: (0, 0)}, rows, dict(reference, files={}))


def test_frozen_experiment_covers_each_full_invoice(capsys):
    import gzip
    from pathlib import Path

    archive = Path(shadow.__file__).parent / "research/standard-repair/four-games.json.gz"
    with gzip.open(archive, "rt") as f:
        games = json.load(f)
    assert set(games) == {"21", "39", "40", "43"}
    for data in games.values():
        invoice = set(map(int, data["lines"]))
        for arm in ("candidate", "control"):
            record = data[arm]
            assert record["treatment"] == arm
            for method in ("base", "itemise"):
                samples = record["draws"][method]
                assert len(samples) == record["samples"] == 3
                for items in samples:
                    shadow.validate(items, invoice, require_calc=(arm == "candidate" or method == "itemise"))
    shadow.frozen(archive)
    assert capsys.readouterr().out.count("Total ") == 2
