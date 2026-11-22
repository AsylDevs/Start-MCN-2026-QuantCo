import pytest

import review_limit_shadow as shadow


def test_review_audit_preserves_charges_and_requires_source_evidence(monkeypatch):
    case = {"policy": "Wristwatch insured at EUR 18,000.", "invoice": "", "description": ""}
    live = {i: (5., 10., 12.) for i in range(1, 5)}
    proposal = dict(gross_cents=1800000, source="policy", evidence=case["policy"], reason="Scheduled value")
    rows = [dict(proposal, index=1), dict(proposal, index=2, evidence="Invented provision"),
            dict(proposal, index=3, gross_cents=None), dict(proposal, index=4, gross_cents=500)]
    monkeypatch.setattr(shadow.c2f, "ask_llm_once", lambda *args, **kwargs: rows)
    result = shadow.audit(case, live)
    assert {i: quote[:2] for i, quote in result.items()} == {
        1: (5., 18000.), 2: (5., 10.), 3: (5., 10.), 4: (5., 10.)}
    rows.pop()
    with pytest.raises(ValueError, match="indices differ"):
        shadow.audit(case, live)
