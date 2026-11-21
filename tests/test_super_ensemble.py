"""Offline checks for the opt-in cross-provider pricing path."""
from test_rnd import load, item


def arm(median, covered=True, p_ok=0.95, description="Inspection of affected property"):
    return {**item(median * 0.75, median, median * 1.35, description=description),
            "covered": covered, "related": covered, "p_ok": p_ok}


def test_super_is_opt_in_and_keeps_normal_path_unchanged():
    normal = load(C2F_SUPER_ENS="0")
    super_m = load(C2F_SUPER_ENS="1")
    assert not normal.SUPER_ENS
    assert super_m.SUPER_ENS
    assert normal.run_cfg()["super_ens"] is False
    assert super_m.run_cfg()["super_ens"] is True


def test_super_zeroes_strong_exclusion():
    m = load(C2F_SUPER_ENS="1")
    it = {"index": 1, "description": "Unaffected administrative fee", "_super": {
        "g4_i": arm(100, False, 0.0, "Unaffected administrative fee"),
        "g4_b": arm(100, False, 0.0, "Unaffected administrative fee"),
        "lu_i": arm(100, False, 0.0, "Unaffected administrative fee"),
        "lu_b": arm(100, False, 0.0, "Unaffected administrative fee"),
    }}
    out = m.price_items([it])[0]
    assert out["charge_price"] == 0 and out["acceptance_limit"] == 0


def test_super_disagreement_widens_and_keeps_a_b_separable():
    m = load(C2F_SUPER_ENS="1")
    it = {"index": 1, "description": "Leak detection assessment", "_super": {
        "g4_i": arm(500), "g4_b": arm(450), "lu_i": arm(100), "lu_b": arm(90),
    }}
    out = m.price_items([it])[0]
    assert out["charge_price"] > 0 and out["acceptance_limit"] > 0
    assert out["acceptance_limit"] != out["charge_price"]
    assert "p_cov=" in out["_note"]


def test_super_excludes_camera_from_inspection_uplift():
    m = load(C2F_SUPER_ENS="1")
    base = {"index": 1, "description": "Thermal imaging camera equipment hire", "_super": {
        "g4_i": arm(200, description="Thermal imaging camera equipment hire"),
        "g4_b": arm(200, description="Thermal imaging camera equipment hire"),
        "lu_i": arm(200, description="Thermal imaging camera equipment hire"),
        "lu_b": arm(200, description="Thermal imaging camera equipment hire"),
    }}
    out = m.price_items([base])[0]
    assert out["charge_price"] > 0
    assert "p_cov=" in out["_note"]


def test_enable_live_v2_and_sol_fallback_without_gemini_key(monkeypatch):
    m = load(C2F_SUPER_ENS="0")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("C2F_SUPER_ENS", raising=False)
    monkeypatch.delenv("C2F_SUPER_COND_A", raising=False)
    monkeypatch.delenv("C2F_SPECIALIST_MEDIAN", raising=False)
    m.enable_live_v2()
    assert m.SUPER_ENS and m.SUPER_COND_A and m.SPECIALIST_MEDIAN
    assert "conditional fair gross total" in m.SUPER_PROMPT
    called = []
    monkeypatch.setattr(m, "ask_llm_once", lambda case, t, pr, model=None, timeout=None: called.append(model) or [arm(100)])
    m.ask_gemini_once({"policy": "", "description": "", "invoice": "", "images": []})
    assert called == ["gpt-6.2-sol"]
    # Conditional a > 0 while b == 0 on non-admin excluded line when SUPER_COND_A is enabled:
    excl = {"index": 1, "description": "Replacement AirTag tracker", "_super": {
        "g4_i": arm(35, False, 0.05, "Replacement AirTag tracker"),
        "lu_i": arm(35, False, 0.05, "Replacement AirTag tracker"),
    }}
    priced = m.price_items([excl])[0]
    assert priced["charge_price"] > 0 and priced["acceptance_limit"] == 0
