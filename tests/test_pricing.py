"""Pricing-rule checks (no network). Run: python3 -m pytest tests -q  (or python3 tests/test_pricing.py)"""
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("c2f", Path(__file__).parent.parent / "c2f.py")
c2f = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c2f)


def item(p10, med, p90, **kw):
    return {"index": 1, "covered": True, "related": True, "p_ok": 1.0, "p10": p10, "median": med, "p90": p90, **kw}


def test_excluded_line_is_zero():
    s = c2f.price_items([item(0, 0, 0, covered=False, p_ok=0.0)])[0]
    assert s["charge_price"] == 0 and s["acceptance_limit"] == 0


def test_a_below_median_and_not_above_b():
    s = c2f.price_items([item(90, 150, 220)])[0]
    assert 0 < s["charge_price"] <= s["acceptance_limit"]
    assert s["charge_price"] < 150


def test_a_gets_closer_to_median_when_belief_is_tight():
    tight = c2f.optimal_a(item(140, 150, 160))
    loose = c2f.optimal_a(item(90, 150, 220))
    assert tight > loose  # more certainty -> charge closer to the median


def test_values_finite_nonnegative():
    for s in c2f.price_items([item(10, 20, 400), item(1, 1, 1)]):
        assert s["charge_price"] >= 0 and s["acceptance_limit"] >= 0


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f()
    print("ok")
