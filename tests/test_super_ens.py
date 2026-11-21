"""C2F_SUPER_ENS (cross-provider super-ensemble) pricing checks, no network. Run: python3 -m pytest tests -q"""
import importlib.util
import os
from pathlib import Path

SRC = Path(__file__).parent.parent / "c2f.py"


def load(**env):
    old = {k: os.environ.get(k) for k in env}
    os.environ.update(env)
    try:
        spec = importlib.util.spec_from_file_location(f"c2f_se_{abs(hash(tuple(sorted(env.items()))))}", SRC)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m
    finally:
        for k, v in old.items():
            os.environ.pop(k) if v is None else os.environ.__setitem__(k, v)


def arm(med, covered=True, p_ok=0.97):
    return {"index": 1, "description": "Repair of door frame", "covered": covered, "related": covered, "p_ok": p_ok,
            "p10": med * 0.8, "median": med, "p90": med * 1.3, "reason": "t"}


def test_default_is_off():
    assert load().SUPER_ENS is False


def test_covered_line_gets_a_below_b_and_positive_prices():
    m = load()
    it = {**arm(400.0), "_super": {"g4_i": arm(420.0), "g4_b": arm(410.0), "lu_i": arm(380.0), "lu_b": arm(450.0)}}
    s = m.price_items([it])[0]
    assert 0 < s["charge_price"] <= s["acceptance_limit"]


def test_excluded_line_stays_zero():
    m = load()
    z = arm(0.0, covered=False, p_ok=0.01)
    it = {**z, "_super": {"g4_i": z, "g4_b": z, "lu_i": z, "lu_b": z}}
    s = m.price_items([it])[0]
    assert s["charge_price"] == 0 and s["acceptance_limit"] == 0


def test_split_coverage_vote_keeps_b_positive_but_cautious():
    m = load()
    cov, exc = arm(300.0), arm(0.0, covered=False, p_ok=0.02)
    it = {**cov, "_super": {"g4_i": cov, "g4_b": cov, "lu_i": exc, "lu_b": exc}}  # weight 0.60 covered
    s = m.price_items([it])[0]
    assert s["acceptance_limit"] > 0 and s["charge_price"] > 0
