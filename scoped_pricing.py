"""Shadow quotes for payable, single-package damage assessments and leak detection."""
import hashlib
import json
import math
import re

from service_shadow import eligible_services

VERSION = "specialist-median-v1"
SCHEDULE = {"damage assessment": "inspecting and assessing", "leak detection": "locating the leak"}
EUROS = re.compile(r"\bEUR\s+((?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d{2})?)(?![\d.,])", re.I)


def scopes(invoice, policy):
    """Identify the service type and its explicit schedule limit on the current invoice."""
    result = {}
    trades = [trade.strip().casefold() for trade in re.findall(r"TRADE[ \t]*\n([^\n]+)", invoice)]
    for idx, _, trade, siblings in eligible_services(invoice):
        clauses = [line for line in policy.splitlines() if SCHEDULE[trade] in line.casefold() and EUROS.search(line)]
        limit = None
        if clauses:
            amounts = EUROS.findall(clauses[0])
            # If several provisions or amounts could apply, leave the submitted prices alone.
            limit = 0.0
            if len(clauses) == 1 and len(amounts) == 1 and trades.count(trade) == 1:
                limit = float(amounts[0].replace(",", ""))
        if idx in result:
            raise ValueError(f"duplicate specialist invoice index {idx}")
        result[idx] = (trade, limit, siblings)
    return result


def available(limit, siblings, prices):
    """Reserve the higher quote on each sibling sharing this event allowance."""
    if limit is None:
        return None
    if any(i not in prices for i in siblings):
        return 0.0
    return max(0.0, limit - sum(max(prices[i]) for i in siblings))


def quote(incumbent, base, limit, max_price, use_median=True):
    a, b = incumbent
    if min(a, b) <= 0 or not base or any(v is None or not math.isfinite(v) or v <= 0 for v in base):
        return a, b
    base_a, base_b, median = base
    anchor = median if use_median else 0
    ceiling = max_price if limit is None else min(limit, max_price)
    return (round(max(a, min(ceiling, max(base_a, anchor))), 2),
            round(max(b, min(ceiling, max(base_b, anchor))), 2))


def annotate(subs, case, config, max_price):
    eligible = scopes(case["invoice"], case["policy"])
    context = hashlib.sha256(json.dumps([VERSION, config], sort_keys=True).encode()).hexdigest()
    incumbents = {s["index"]: (s["charge_price"], s["acceptance_limit"]) for s in subs}
    roles = {s["index"]: s["_role_shadow"] for s in subs if "_role_shadow" in s}
    for s in subs:
        s["_scope_context"] = context
        if s["index"] in eligible:
            _, cap, siblings = eligible[s["index"]]
            old = incumbents[s["index"]]
            limit = available(cap, siblings, incumbents)
            s["_scope_ref"] = old
            s["_scope_quote"] = quote(old, s.get("_scope_base"), limit, max_price)
            if "_role_shadow" in s:
                role_limit = available(cap, siblings, roles)
                s["_scope_role_quote"] = quote(s["_role_shadow"], s.get("_scope_base"), role_limit, max_price)
