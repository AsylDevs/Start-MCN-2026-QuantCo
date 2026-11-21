"""Offline tests for the split pipeline (classification + policy-free pricing + mechanics in code). No network."""
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("c2f", Path(__file__).parent.parent / "c2f.py")
c2f = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c2f)


def cls(idx, covered=True, related=True, limit=None, group=None, factor=1.0, p_ok=None):
    if p_ok is None:
        p_ok = 0.95 if (covered and related) else 0.02
    return {"index": idx, "description": f"line {idx}", "covered": covered, "related": related, "p_ok": p_ok,
            "limit_eur": limit, "limit_group": group, "payout_factor": factor, "reason": "c"}


def price(idx, p10, med, p90):
    return {"index": idx, "description": f"line {idx}", "p10": p10, "median": med, "p90": p90, "reason": "p"}


def test_sub_limit_caps_price_instead_of_anchoring():
    # game-1 style: market price of the electronics is ~1,000-3,000 but the policy limit is 5,000 -> no cap binding;
    # with a binding limit the shared total is scaled down in code.
    items = c2f.merge_stages([cls(1, limit=1500, group="electronics"), cls(2, limit=1500, group="electronics")],
                             [[price(1, 800, 1000, 1400), price(2, 800, 1000, 1400)]])
    assert abs(sum(i["median"] for i in items) - 1500) < 1e-6  # shared limit
    assert all(i["_mech"] for i in items)


def test_payout_factor_halves_price_and_flags_mech():
    it = c2f.merge_stages([cls(1, factor=0.5)], [[price(1, 80, 100, 130)]])[0]
    assert abs(it["median"] - 50) < 1e-6 and it["_mech"]


def test_mech_line_gets_lower_a_than_plain_line():
    plain = c2f.price_items(c2f.merge_stages([cls(1)], [[price(1, 90, 100, 130)]]))[0]
    mech = c2f.price_items(c2f.merge_stages([cls(1, factor=1.0, limit=100, group="g")], [[price(1, 90, 150, 200)]]))[0]
    assert mech["charge_price"] < plain["charge_price"] * 1.2 * 0.9 + 1  # shrink applied on the capped line
    assert mech["charge_price"] <= mech["acceptance_limit"]


def test_excluded_line_is_zero_even_with_a_market_price():
    s = c2f.price_items(c2f.merge_stages([cls(1, covered=False)], [[price(1, 90, 100, 130)]]))[0]
    assert s["charge_price"] == 0 and s["acceptance_limit"] == 0


def test_unsure_coverage_gets_a_but_zero_b():
    s = c2f.price_items(c2f.merge_stages([cls(1, covered=False, p_ok=0.3)], [[price(1, 90, 100, 130)]]))[0]
    assert s["acceptance_limit"] == 0 and 0 < s["charge_price"] < 100


def test_contradictory_flag_with_high_p_ok_stays_zero():
    s = c2f.price_items(c2f.merge_stages([cls(1, covered=False, p_ok=0.95)], [[price(1, 90, 100, 130)]]))[0]
    assert s["charge_price"] == 0 and s["acceptance_limit"] == 0


def test_garbage_samples_never_crash_or_emit_nan():
    junk = [{"index": 1, "median": None, "p10": None, "p90": None}, {"index": 0, "median": 50},
            {"index": 2, "median": float("nan"), "p10": "x", "p90": float("inf")}, {"index": 1, "median": -5}]
    items = c2f.merge_stages([cls(1), cls(2)], [[price(1, 90, 100, 130), price(2, 40, 50, 70)], junk])
    out = c2f.clean(c2f.price_items(items))
    import math
    assert all(math.isfinite(o["charge_price"]) and o["charge_price"] >= 0 and o["index"] >= 1 for o in out)


def test_restart_retries_failed_and_phase1_only_games():
    log = ("## Game 7 - t\n- status: **FAILED**\n## Game 8 (dry run) - t\n- status: **dry run**\n"
           "## Game 9 - t\n- status: **PHASE-1 fast submit 3 lines**\n## Game 10 - t\n- status: **submitted 3 lines**\n")
    assert c2f.played_games(log) == {10}


def test_missing_price_line_is_flagged_not_crashing():
    items = c2f.merge_stages([cls(1), cls(2)], [[price(1, 90, 100, 130)]])
    assert items[1]["median"] == 0 and "MISSING PRICE" in items[1]["reason"]


def test_b_default_not_below_median_minus_sigma():
    s = c2f.price_items(c2f.merge_stages([cls(1)], [[price(1, 90, 100, 130)]]))[0]
    assert s["acceptance_limit"] >= s["charge_price"]
    # b near the (K_OTHER-biased) median at the current B_Q default (0.40), not the old 1/3 quantile
    assert s["acceptance_limit"] >= 0.9 * 100 * c2f.K_OTHER


def test_split_pipeline_runs_with_mocked_llm(monkeypatch=None):
    c2f.classify_once = lambda case: [cls(1), cls(2, covered=False)]
    c2f.price_once = lambda case, t=0.0: [price(1, 90, 100, 130), price(2, 40, 50, 70)]
    c2f.N_SAMPLES = 2
    got = []
    out = c2f.ask_llm_split({}, on_first=got.append)
    subs = c2f.price_items(out)
    assert subs[0]["charge_price"] > 0 and subs[1]["charge_price"] == 0
    assert got  # phase-1 fast submit fired once both stages had a result


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f()
    print("ok")
