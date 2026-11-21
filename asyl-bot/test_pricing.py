import math

from bot import to_prices
from pricing import LineBelief, acceptance_limit, optimal_charge, price_line


def test_invalid_line_is_rejected_and_not_charged():
    p = price_line(LineBelief(1, mid=500, low=350, high=700, p_valid=0.2))
    assert p.charge_price == 0 and p.acceptance_limit == 0


def test_certain_line_accepts_up_to_mid_and_charges_below():
    p = price_line(LineBelief(1, mid=500, low=400, high=625, p_valid=1.0))
    # q = 1/3 quantile, a little under the median
    assert 400 < p.acceptance_limit < 500
    assert 350 < p.charge_price < 500


def test_acceptance_falls_as_validity_doubt_rises():
    hi = acceptance_limit(1000, 0.3, 0.99)
    lo = acceptance_limit(1000, 0.3, 0.8)
    assert hi > lo > 0
    assert acceptance_limit(1000, 0.3, 0.66) == 0


def test_reject_threshold_matches_one_third_rule():
    # at b, P(fraud) should be exactly 1/3
    from statistics import NormalDist

    mid, s, pv = 800.0, 0.25, 0.9
    b = acceptance_limit(mid, s, pv)
    p_t_below_b = NormalDist().cdf(math.log(b / mid) / s)
    assert abs((1 - pv) + pv * p_t_below_b - 1 / 3) < 1e-6


def test_optimal_charge_scales_and_shrinks_with_uncertainty():
    assert math.isclose(optimal_charge(200, 0.3) * 5, optimal_charge(1000, 0.3), rel_tol=1e-9)
    assert optimal_charge(1000, 0.1) > optimal_charge(1000, 0.5)


def test_to_prices_uses_gross_line_total():
    a = {
        "case_summary": "",
        "vat_rate": 19,  # model said 19 instead of 0.19
        "lines": [
            {
                "index": 1, "description": "Laminat", "quantity": 18, "unit": "m2", "reasoning": "",
                "covered_prob": 1, "related_prob": 1,
                "unit_net_low": 40, "unit_net_mid": 50, "unit_net_high": 62,
            }
        ],
    }
    prices, table = to_prices(a)
    assert math.isclose(table[0]["gross_mid"], 18 * 50 * 1.19, abs_tol=0.01)
    assert prices[0]["index"] == 1 and prices[0]["acceptance_limit"] > 0
