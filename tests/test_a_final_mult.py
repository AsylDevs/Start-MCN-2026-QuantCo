"""C2F_A_FINAL_MULT: final charge multiplier after the ensemble combine. No network. Run: python -m pytest tests -q"""
from test_rnd import load, item


def _price(m, it):
    return m.price_items([it])[0]


def test_x115_raises_a_by_15_percent_but_never_above_b():
    base, new = load(C2F_RND="0", C2F_CALIB="0", C2F_A_FINAL_MULT="1.0"), load(C2F_RND="0", C2F_CALIB="0", C2F_A_FINAL_MULT="1.15")
    assert new.A_FINAL_MULT == 1.15
    it = item(200, 300, 450)
    s0, s1 = _price(base, it), _price(new, it)
    assert s1["acceptance_limit"] == s0["acceptance_limit"]  # b is untouched
    assert s1["charge_price"] == round(min(s0["charge_price"] * 1.15, s0["acceptance_limit"]), 2)
    assert s1["charge_price"] <= s1["acceptance_limit"]


def test_cap_at_b_when_multiplier_overshoots():
    m = load(C2F_RND="0", C2F_A_FINAL_MULT="3.0")
    s = _price(m, item(200, 300, 450))
    assert s["charge_price"] == s["acceptance_limit"] > 0


def test_excluded_line_stays_zero():
    m = load(C2F_RND="0", C2F_A_FINAL_MULT="1.15")
    s = _price(m, item(0, 0, 0, covered=False, related=False, p_ok=0.0))
    assert s["charge_price"] == 0 and s["acceptance_limit"] == 0


def test_multiplier_one_is_a_no_op():
    a = _price(load(C2F_RND="0", C2F_A_FINAL_MULT="1.0"), item(50, 80, 140))
    b = _price(load(C2F_RND="0", C2F_A_FINAL_MULT="1"), item(50, 80, 140))
    assert a["charge_price"] == b["charge_price"] and a["acceptance_limit"] == b["acceptance_limit"]


def test_default_value_without_env():
    import os
    os.environ.pop("C2F_A_FINAL_MULT", None)
    import importlib.util
    from pathlib import Path
    spec = importlib.util.spec_from_file_location("c2f_default_mult", Path(__file__).parent.parent / "c2f.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.A_FINAL_MULT == 1.0  # off by default: calib.py k_a does this job live
