"""C2F_RND (itemise R&D pricing) checks, no network. Run: python3 -m pytest tests -q"""
import importlib.util
import os
from pathlib import Path

SRC = Path(__file__).parent.parent / "c2f.py"


def load(**env):
    """Fresh c2f module with the given env vars set at import time (settings are read on import)."""
    old = {k: os.environ.get(k) for k in env}
    os.environ.update(env)
    try:
        spec = importlib.util.spec_from_file_location(f"c2f_{abs(hash(tuple(sorted(env.items()))))}", SRC)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m
    finally:
        for k, v in old.items():
            os.environ.pop(k) if v is None else os.environ.__setitem__(k, v)


def item(p10, med, p90, **kw):
    return {"index": 1, "covered": True, "related": True, "p_ok": 1.0, "p10": p10, "median": med, "p90": p90,
            "description": "Disposal of glass", **kw}


def test_default_is_unchanged():
    m = load(C2F_RND="0")
    assert not m.RND and "PRICING METHOD" not in m.PROMPT and m.K_OTHER == 0.7 and m.RND_SMALL_B_MULT == 1.0


def test_rnd_patches_prompt_and_disables_k_other():
    m = load(C2F_RND="1")
    assert m.RND and "PRICING METHOD" in m.PROMPT and '"calc"' in m.PROMPT
    assert m.PROMPT.index("PRICING METHOD") < m.PROMPT.index("Respond with JSON only:")
    assert m.K_OTHER == 1.0  # bias fixed in the prompt, not corrected twice


def test_rnd_env_override_still_wins():
    assert load(C2F_RND="1", C2F_K_OTHER="0.8").K_OTHER == 0.8


def test_small_line_b_guard():
    m = load(C2F_RND="1")
    s = m.price_items([item(30, 40, 55)])[0]
    assert s["acceptance_limit"] >= 1.3 * s["charge_price"] - 0.01 > 0
    big = m.price_items([item(300, 400, 550)])[0]  # above RND_SMALL_EUR: no guard, b near the median
    assert big["acceptance_limit"] < 1.3 * big["charge_price"]


def test_small_line_b_guard_holds_after_ensemble_combine():
    """Final (a, b) after the geometric mean of the two arms must still satisfy b >= 1.3 x a on small lines."""
    m = load(C2F_RND="1")
    it = item(30, 40, 55, _src="itemise", _base=item(80, 120, 160, _src="base"))
    s = m.price_items([it])[0]
    assert s["charge_price"] > 0
    assert s["acceptance_limit"] >= 1.3 * s["charge_price"] - 0.01


def test_rnd_excluded_line_stays_zero():
    m = load(C2F_RND="1")
    s = m.price_items([item(0, 0, 0, covered=False, p_ok=0.0)])[0]
    assert s["charge_price"] == 0 and s["acceptance_limit"] == 0


def test_mult_mode():
    m = load(C2F_A_MODE="mult", C2F_K_OTHER="1.0")
    s = m.price_items([item(300, 500, 800)])[0]
    assert abs(s["charge_price"] - 385) < 0.01 and abs(s["acceptance_limit"] - 450) < 0.01
    z = m.price_items([item(300, 500, 800, related=False)])[0]
    assert z["acceptance_limit"] == 0


def test_calc_goes_into_reason_without_pipes():
    m = load(C2F_RND="1")
    out = m.aggregate([[{"index": 1, "covered": True, "related": True, "p_ok": 1, "median": 50, "p10": 40,
                         "p90": 60, "reason": "r", "calc": "1 h x 60 | +10 mat x1.19"}]])
    assert "calc: 1 h x 60 / +10" in out[0]["reason"]


def test_ensemble_is_rnd_default_and_itemise_mode_turns_it_off():
    assert load(C2F_RND="1").ENSEMBLE and not load(C2F_RND="1", C2F_RND_MODE="itemise").ENSEMBLE
    assert not load(C2F_RND="0").ENSEMBLE and load(C2F_RND="0").ENSEMBLE_SIG == ""


def test_ensemble_price_is_geomean_of_both_pipelines():
    m = load(C2F_RND="1", C2F_K_OTHER_BASE="0.7")  # pinned: the default is 1.0 for claude-* models
    it_item = item(300, 400, 550, description="Repair of door frame")
    base_item = {**item(300, 400, 550, description="Repair of door frame"), "_src": "base"}
    a1, b1 = (lambda s: (s["charge_price"], s["acceptance_limit"]))(m._price_line(it_item, 1))
    a2, b2 = (lambda s: (s["charge_price"], s["acceptance_limit"]))(m._price_line(base_item, 1))
    assert a2 < a1  # base pipeline keeps the 0.7 multiplier on non-device lines
    s = m.price_items(m.merge_ensemble([it_item], [base_item]))[0]
    assert abs(s["charge_price"] - (a1 * a2) ** 0.5) < 0.02 and abs(s["acceptance_limit"] - (b1 * b2) ** 0.5) < 0.02
    assert s["charge_price"] <= s["acceptance_limit"]


def test_ensemble_zero_if_either_pipeline_excludes():
    m = load(C2F_RND="1")
    s = m.price_items(m.merge_ensemble([item(300, 400, 550)], [item(0, 0, 0, covered=False, p_ok=0.0)]))[0]
    assert s["charge_price"] == 0 and s["acceptance_limit"] == 0


def test_ensemble_falls_back_to_base_when_itemise_failed():
    m = load(C2F_RND="1")
    items = m.merge_ensemble([], [item(300, 400, 550, description="Repair")])
    assert items[0]["_src"] == "base" and "_base" not in items[0]
    assert m.price_items(items)[0]["charge_price"] > 0


def test_inspect_type_floor():
    m = load(OPENAI_MODEL="gpt-5.6-luna", C2F_K_INSPECT="1.5")
    it = {"description": "Leak detection call-out", "median": 100.0, "p10": 80.0, "p90": 120.0, "_src": "base"}
    out = m._bias(it)
    assert abs(out["median"] - 100.0 * m.K_OTHER_BASE * 1.5) < 1e-9
    rep = dict(it, description="Repair of the confirmed leak incl. leak detection")
    assert abs(m._bias(rep)["median"] - 100.0 * m.K_OTHER_BASE) < 1e-9  # mixed repair line: no floor
    off = load(OPENAI_MODEL="gpt-5.6-luna", C2F_K_INSPECT="1.0")
    assert abs(off._bias(it)["median"] - 100.0 * off.K_OTHER_BASE) < 1e-9
