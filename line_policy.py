"""Frozen line-type policy from the games 2–23 fit in research/pricing-benchmark/run.py."""

VERSION = "role-v1"

LINE_TYPES = [  # first match wins; keyword lists are lower-case substrings of the invoice line text
    ("travel", ("vehicle", "travel", "call-out", "callout", "attendance", "return visit", "anfahrt")),
    ("disposal", ("disposal", "haul", "skip", "waste")),
    ("diagnostics", ("diagnos", "inspection", "report", "fault", "thermal", "leak detection", "leak location", "check")),
    ("labour", ("hour", "labour", "labor", "installer", "fitter", "sundries")),
    ("device", ("laptop", "notebook", "tv", "speaker", "receiver", "amplifier", "router", "phone", "console", "monitor",
                "printer", "camera", "electronics", "appliance", "dvd")),
    ("materials", ("material", "hose", "valve", "plug", "cable", "lead", "consumable", "fitting", "glass", "pane")),
]


def line_type(text):
    t = (text or "").lower()
    for name, keys in LINE_TYPES:
        if any(k in t for k in keys):
            return name
    return "repair/other"


def quote(item, submitted, quantile, max_price):
    """Use the frozen fit, with the same one-euro component floor and order constraint as training."""
    a0, b0 = submitted["charge_price"], submitted["acceptance_limit"]
    if not (a0 > 0 and b0 > 0):
        return a0, b0
    base = item.get("_base", item)
    base_higher = max(base.get("median", 0), 1) >= max(item.get("median", 0), 1)
    kind = line_type(item.get("description"))

    def blend(q, weight):
        x = max(1, quantile(item, q))
        y = max(1, quantile(base, q))
        return x ** (1 - weight) * y ** weight

    if kind == "device":
        a, b = .7 * blend(.8, 0), blend(.3 if base_higher else .15, 0)
    elif kind == "diagnostics":
        a, b = .7 * blend(.2, 1), .7 * blend(.3, 1)
    elif kind == "disposal":
        a, b = blend(.4, 0), blend(.6, 0)
    elif kind == "labour":
        a, b = .7 * blend(.9, 1), blend(.6 if base_higher else .15, 1)
    elif kind == "materials":
        a, b = 1.325 * a0, .7 * blend(.3, .5)
    elif kind == "travel":
        a, b = 2.15 * a0, blend(.9, 1)
    else:
        a, b = .85 * blend(.8, .25), blend(.45 if base_higher else .75, .3)
    return round(min(a, b, max_price), 2), round(min(b, max_price), 2)


def quotes(items, submitted, quantile, max_price):
    indexed = {item["index"]: item for item in items}
    if len(indexed) != len(items) or set(indexed) != {s["index"] for s in submitted}:
        raise ValueError("unmatched or duplicate line index")
    return {s["index"]: quote(indexed[s["index"]], s, quantile, max_price) for s in submitted}
