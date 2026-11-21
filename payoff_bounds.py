"""Conservative bounds on a paired change in leaderboard payoff from alpha's own rows.

Both policies face the same hidden line threshold, payment cap and opponent quotes.
No fitted distribution, opponent identities or invented bill amounts.
"""
from math import inf


def possible_limits(low, high, prices):
    """Representative limits in [low, high), including the acceptance equality boundary."""
    return [low, *(p for p in prices if low <= p < high)]


def issuer_bounds(prices, live_a, accepted, rejected, lo, hi, min_cap, known_cap):
    old, new = prices
    if old == new:
        return 0.0, 0.0
    # Opponent b must agree with their observed decision at our live charge.
    groups = [(accepted, possible_limits(live_a, inf, prices))]
    if rejected:
        if live_a <= 0:
            raise ValueError("a zero charge cannot be rejected")
        groups.append((rejected, possible_limits(0.0, live_a, prices)))
    low, high = inf, -inf
    # Fairness of the two charges changes only at these boundaries. Within
    # each region its smallest t permits the widest cap range (c >= 4t).
    for t in possible_limits(lo, hi, prices):
        cap_floor = max(min_cap, 4 * t)
        if known_cap is not None and known_cap < cap_floor - 1e-7:
            continue
        caps = [known_cap] if known_cap is not None else possible_limits(cap_floor, inf, prices)
        for cap in caps:
            def income(a, limit):
                if a <= limit:
                    return min(a, cap)
                return 1.5 * a if a <= t else 0.0
            lower = upper = 0.0
            for n, limits in groups:
                diffs = [income(new, limit) - income(old, limit) for limit in limits]
                lower += n * min(diffs)
                upper += n * max(diffs)
            low, high = min(low, lower), max(high, upper)
    if low > high:
        raise ValueError("logged charge and settlement have incompatible cap/threshold bounds")
    return low, high


def reviewer_bounds(limits, live_b, rows, lo, hi, min_cap, known_cap):
    old, new = limits
    if old == new:
        return 0.0, 0.0
    left, right = sorted(limits)
    low = high = 0.0
    # Consider raising b first. Only raw bills in (left, right] switch.
    for r in rows:
        paid = r["amount"]
        if not r["accepted"]:
            if paid > 0:
                bill = round(paid / 1.5, 9)
                if left < bill <= right:
                    low += bill / 2
                    high += bill / 2
            elif right > max(live_b, left, lo):
                low -= min(right, known_cap if known_cap is not None else right)
            continue
        if paid == 0:
            continue
        # An accepted payment is a lower bound on the raw bill. If a cap
        # could bind, a greater raw bill up to live_b also fits the record.
        outcomes = []
        if left < paid <= right:
            if paid < hi:
                outcomes.append(paid / 2)  # potentially fair
            if paid > lo:
                outcomes.append(-paid)     # potentially inflated
        else:
            outcomes.append(0.0)
        could_be_capped = (paid >= min_cap and paid >= 4 * lo and
                           (known_cap is None or paid == known_cap) and live_b > paid)
        if could_be_capped:
            if min(live_b, right) > max(paid, left):
                outcomes.append(-paid)
            if live_b > right or paid < left:
                outcomes.append(0.0)
        low += min(outcomes)
        high += max(outcomes)
    return (low, high) if old < new else (-high, -low)


def line_bounds(old, new, live, rows, team="alpha", expected_opponents=None):
    """Return issuer delta and insurer savings intervals. Summing them is conservative."""
    live_a, live_b = live[:2]
    issuer = [r for r in rows if r["issuer"] == team]
    reviewer = [r for r in rows if r["reviewer"] == team]
    if not issuer or len(issuer) != len(reviewer) or len(issuer) + len(reviewer) != len(rows):
        raise ValueError("expected a complete line of own-team transactions in both roles")
    if expected_opponents is not None and len(issuer) != expected_opponents:
        raise ValueError(f"expected {expected_opponents} opponents on line, found {len(issuer)}")
    reviewers = {r["reviewer"] for r in issuer}
    if len(reviewers) != len(issuer) or reviewers != {r["issuer"] for r in reviewer}:
        raise ValueError("duplicate or unmatched opponent on line")
    accepted = [r["amount"] for r in issuer if r["accepted"]]
    min_cap = max((r["amount"] for r in rows if r["accepted"]), default=0)
    known_cap = min((x for x in accepted if x < live_a), default=None)
    lo = max((round(r["amount"] / 1.5, 9) for r in reviewer if not r["accepted"]), default=0.0)
    if any(not r["accepted"] and r["amount"] > 0 for r in issuer):
        lo = max(lo, live_a)
    hi = live_a if any(not r["accepted"] and r["amount"] == 0 for r in issuer) else inf
    if lo >= hi:
        raise ValueError("settlements conflict with final logged charge")
    return (issuer_bounds((old[0], new[0]), live_a, len(accepted), len(issuer) - len(accepted), lo, hi, min_cap, known_cap),
            reviewer_bounds((old[1], new[1]), live_b, reviewer, lo, hi, min_cap, known_cap))
