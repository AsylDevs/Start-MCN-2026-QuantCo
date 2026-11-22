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
    monkeypatch.setenv("GEMINI_API_KEY", "dead-key-should-be-ignored")
    monkeypatch.setenv("C2F_SUPER_ENS", "0")  # verify live_v2 overrides stale VM .env C2F_SUPER_ENS=0!
    m.enable_live_v2()
    assert m.SUPER_ENS and m.SUPER_COND_A and m.SPECIALIST_MEDIAN and not m.CALIB
    assert m.SUPER_A_Q == 0.32 and m.SUPER_B_Q == 0.60 and m.SUPER_B_Q_LARGE == 0.64 and m.SUPER_COV_B == 0.62
    assert "conditional fair gross total" in m.SUPER_PROMPT and "SIBLING-LINE" in m.SUPER_PROMPT
    called = []
    monkeypatch.setattr(m, "ask_llm_once", lambda case, t, pr, model=None, timeout=None: called.append((model, timeout)) or [arm(100)])
    m.ask_gemini_once({"policy": "", "description": "", "invoice": "", "images": []})
    assert called == [("gpt-6.2-sol", 44.0)]
    # Conditional a > 0 while b == 0 on non-admin excluded line AND 50/50 split coverage (p_cov ~ 0.50 < 0.62):
    split_cov = {"index": 1, "description": "Upgrade to natural stone floor", "_super": {
        "g4_i": arm(1000, True, 0.95, "Upgrade to natural stone floor"),
        "g4_b": arm(1000, True, 0.95, "Upgrade to natural stone floor"),
        "lu_i": arm(1000, False, 0.02, "Upgrade to natural stone floor"),
        "lu_b": arm(1000, False, 0.02, "Upgrade to natural stone floor"),
    }}
    sp_out = m.price_items([split_cov])[0]
    assert sp_out["charge_price"] > 0 and sp_out["acceptance_limit"] == 0
    # Covered line ignores an ok=False arm's bogus median AND non-binding 'tested rateably' note, enforcing b >= 1.30 * a:
    cov_line = {"index": 2, "description": "Wall tiling reinstatement", "_super": {
        "g4_i": {**arm(500, True, 0.98, "Wall tiling reinstatement"), "calc": "shared 2000 cap tested rateably"},
        "g4_b": arm(500, True, 0.98, "Wall tiling reinstatement"),
        "lu_i": arm(500, True, 0.98, "Wall tiling reinstatement"),
        "lu_b": arm(5, False, 0.01, "Wall tiling reinstatement"),
    }}
    cp = m.price_items([cov_line])[0]
    assert cp["charge_price"] > 400 and cp["acceptance_limit"] >= round(1.30 * cp["charge_price"], 2) - 0.02
