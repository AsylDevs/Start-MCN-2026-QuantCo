"""Turn an LLM's belief about each invoice line into the two numbers we submit.

Model of the secret fair value t for one line:
  * with probability p_valid the line is covered AND related, and t ~ LogNormal(ln(mid), sigma)
  * otherwise t = 0 (excluded / unrelated)

Insurer (acceptance limit b)
  Accepting a charge a costs a. Rejecting costs 1.5a if the charge was fair (a <= t),
  0 if it was fraud. So reject exactly when P(fraud | a) > 1/3, i.e.
      (1 - p_valid) + p_valid * P(t < a) > 1/3.
  The largest a we still accept is the q-quantile of t with q = (p_valid - 2/3) / p_valid.
  If p_valid <= 2/3, every positive charge is more likely than 1/3 to be fraud: b = 0.

Handyman (charge price a)
  If a <= t we are paid at least a (1.5a when the insurer wrongly rejects).
  If a > t we get nothing unless the insurer slips. So we maximise a * P(t >= a),
  which is independent of p_valid. In honest mode, lines we believe are invalid get a = 0.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from statistics import NormalDist

N = NormalDist()
Z90 = 1.2815515655446004  # z-score of the 90th percentile
MIN_SIGMA = 0.08
MAX_SIGMA = 1.2
DEFAULT_SIGMA = 0.35


@dataclass
class LineBelief:
    index: int
    mid: float  # median of the gross line total we believe the expert accepts
    low: float  # ~10th percentile
    high: float  # ~90th percentile
    p_valid: float  # P(covered and related)


@dataclass
class LinePrice:
    index: int
    charge_price: float
    acceptance_limit: float


def sigma_from_range(mid: float, low: float, high: float) -> float:
    if mid <= 0:
        return DEFAULT_SIGMA
    candidates = []
    if high > mid:
        candidates.append(math.log(high / mid) / Z90)
    if 0 < low < mid:
        candidates.append(math.log(mid / low) / Z90)
    if not candidates:
        return DEFAULT_SIGMA
    s = sum(candidates) / len(candidates)
    return min(MAX_SIGMA, max(MIN_SIGMA, s))


def optimal_charge(mid: float, sigma: float) -> float:
    """argmax_a a * P(t >= a) for t ~ LogNormal(ln mid, sigma)."""
    if mid <= 0:
        return 0.0
    best_z, best_v = 0.0, -1.0
    for i in range(801):
        z = -4.0 + i * 0.005
        v = math.exp(sigma * z) * (1.0 - N.cdf(z))
        if v > best_v:
            best_z, best_v = z, v
    return mid * math.exp(sigma * best_z)


def acceptance_limit(mid: float, sigma: float, p_valid: float) -> float:
    if mid <= 0 or p_valid <= 2.0 / 3.0:
        return 0.0
    q = (p_valid - 2.0 / 3.0) / p_valid
    q = min(max(q, 1e-6), 1 - 1e-6)
    return mid * math.exp(sigma * N.inv_cdf(q))


def price_line(belief: LineBelief, honest: bool = True, valid_cutoff: float = 0.5) -> LinePrice:
    p = min(1.0, max(0.0, belief.p_valid))
    sigma = sigma_from_range(belief.mid, belief.low, belief.high)
    a = optimal_charge(belief.mid, sigma)
    if honest and p < valid_cutoff:
        a = 0.0
    b = acceptance_limit(belief.mid, sigma, p)
    return LinePrice(belief.index, round(a, 2), round(b, 2))
