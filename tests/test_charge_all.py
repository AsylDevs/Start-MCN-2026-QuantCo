"""C2F_CHARGE_ALL checks (no network). Run: python3 -m pytest tests -q"""
import importlib.util
import os
from pathlib import Path

SRC = Path(__file__).parent.parent / "c2f.py"


def load(**env):
    old = {k: os.environ.get(k) for k in env}
    os.environ.update(env)
    try:
        spec = importlib.util.spec_from_file_location(f"c2f_ca_{abs(hash(tuple(sorted(env.items()))))}", SRC)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m
    finally:
        for k, v in old.items():
            os.environ.pop(k) if v is None else os.environ.__setitem__(k, v)


def item(med, covered=True, **kw):
    return {"index": 1, "covered": covered, "related": True, "p_ok": 1.0 if covered else 0.02,
            "p10": med * 0.8, "median": med if covered else 0, "p90": med * 1.25, "description": "Shipping", **kw}


def test_off_by_default_and_excluded_line_stays_zero():
    m = load(C2F_CHARGE_ALL="0")
    assert not m.CHARGE_ALL and "charge-all" not in m.ENSEMBLE_SIG
    s = m.price_items([{**item(0, covered=False), "_market": 80.0}])[0]
    assert s["charge_price"] == 0 and s["acceptance_limit"] == 0


def test_excluded_line_is_charged_but_never_accepted():
    m = load(C2F_CHARGE_ALL="1")
    s = m.price_items([{**item(0, covered=False), "_market": 80.0}])[0]
    assert s["charge_price"] == 56.0 and s["acceptance_limit"] == 0
    assert m.clean([s]) == [{"index": 1, "charge_price": 56.0, "acceptance_limit": 0.0}]


def test_covered_lines_are_untouched():
    on, off = load(C2F_CHARGE_ALL="1"), load(C2F_CHARGE_ALL="0")
    it = {**item(300), "_market": 900.0}
    assert on.price_items([it]) [0]["charge_price"] == off.price_items([it])[0]["charge_price"] > 0


def test_ensemble_excluded_by_one_arm_gets_charged():
    m = load(C2F_CHARGE_ALL="1", C2F_RND="1")
    merged = m.merge_ensemble([item(300)], [{**item(0, covered=False), "_src": "base"}])
    s = m.price_items(m.attach_market(merged, [{"index": 1, "median": 200}]))[0]
    assert s["acceptance_limit"] == 0 and s["charge_price"] == 140.0


def test_attach_market_ignores_junk():
    m = load(C2F_CHARGE_ALL="1")
    out = m.attach_market([{"index": 1}, {"index": 2}], [{"index": 1, "median": None}, {"index": "x"}, {"index": 2, "median": 50}])
    assert "_market" not in out[0] and out[1]["_market"] == 50.0


def test_cache_key_changes_with_charge_all():
    assert "charge-all" in load(C2F_CHARGE_ALL="1", C2F_RND="1").ENSEMBLE_SIG
