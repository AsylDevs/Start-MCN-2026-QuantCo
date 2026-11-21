"""Insurer-only shadow quotes from explicit invoice quantities and model calculations."""
import re
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP

from service_shadow import ROW

ALLOWED = "hourly-calculated-v1"
BILLED = "hourly-billed-v1"
NUMBER = r"[0-9]{1,7}(?:[.,][0-9]{1,4})?"
HOUR = r"(?:hours?|hrs?|h)"
WORK = re.compile(r"\b(?:labou?r|technician|helper|installer|plumber|electrician|painter|carpenter|fitter|engineer|worker|mechanic)\b", re.I)
NON_LABOR = re.compile(r"\b(?:hire|rental|equipment|machine|device|materials?|vehicle|dryer)\b", re.I)
QUANTITY = re.compile(rf"(.+?)\s*({NUMBER})\s*{HOUR}", re.I)
CALC = re.compile(
    rf"({NUMBER})\s*(?:skilled\s+)?{HOUR}\s*[x×*]\s*(?:EUR|€)?\s*({NUMBER})\s*(?:EUR|€)?"
    rf"(?:\s*/\s*{HOUR})?\s+net(?:\s*/\s*{HOUR})?(?:\s*=\s*(?:EUR|€)?\s*({NUMBER})(?:\s*net)?)?"
    rf"(?:,\s*then|;)?\s*[x×*]\s*(1[.,]19)(?:\s+VAT)?(?:\s*=\s*(?:EUR|€)?\s*({NUMBER})\s*(?:EUR|€)?(?:\s*gross)?)?\.?\s*",
    re.I,
)
RESTRICTION = re.compile(r"\b(?:duplicat\w*|excluded|deductible|sublimit|cap(?:ped)?|shared limit|already billed|not covered)\b", re.I)


def decimal(value):
    return Decimal(value.replace(",", "."))


def money(value):
    return float(value.quantize(Decimal(".01"), rounding=ROUND_HALF_UP))


def invoice_hours(invoice, submitted_indices):
    """Identify labor by description and hour unit inside contractor tables, preserving row indices."""
    result, indices = {}, set()
    for tail in invoice.split("AMOUNT UNIT TOTAL")[1:]:
        body = tail.partition("INVOICE")[0]
        matches = list(ROW.finditer(body))
        seen = Counter()
        group_rows = {}
        for pos, match in enumerate(matches):
            index = int(match[1])
            if index in indices:
                raise ValueError(f"duplicate invoice index {index}")
            indices.add(index)
            end = matches[pos + 1].start() if pos + 1 < len(matches) else len(body)
            row = " ".join(body[match.end():end].split())
            qty = QUANTITY.fullmatch(row)
            if qty and WORK.search(qty[1]) and not NON_LABOR.search(qty[1]) and decimal(qty[2]) > 0:
                label = qty[1].strip().casefold()
                seen[label] += 1
                group_rows[index] = (label, decimal(qty[2]))
        for index, (label, hours) in group_rows.items():
            result[index] = (label, hours, seen[label] > 1)
    if not indices or indices != submitted_indices:
        raise ValueError("invoice table and submitted indices differ")
    return result


def calculation(calc, billed=None):
    """Verify the full expression, including any supplied subtotals, before using it."""
    parsed = CALC.fullmatch(calc.strip())
    if not parsed:
        return {"status": "unverified calculation"}
    allowed, rate, subtotal, vat, total = parsed.groups()
    allowed, rate, vat = map(decimal, (allowed, rate, vat))
    net = allowed * rate
    valid = (allowed > 0 and (billed is None or allowed <= billed) and rate > 0
             and (subtotal is None or abs(net - decimal(subtotal)) <= Decimal(".01"))
             and (total is None or abs(net * vat - decimal(total)) <= Decimal(".01")))
    return dict(allowed_hours=float(allowed), net_hourly_rate=float(rate), calculated_gross=money(net * vat),
                status="verified" if valid else "inconsistent calculation")


def review(invoice, subs, max_price):
    by_index = {s["index"]: s for s in subs}
    if len(by_index) != len(subs):
        raise ValueError("hourly rows and submission indices differ")
    hourly = invoice_hours(invoice, by_index.keys())
    records = {}
    for i, (label, billed, repeated) in hourly.items():
        sub = by_index[i]
        old = sub["acceptance_limit"]
        reason, _, calc = sub["_note"].partition(" calc: ")
        reason = reason.split(" [n=")[0]
        records[i] = row = dict(worker=label, billed_hours=float(billed), repeated=repeated,
                                reason=reason, reference=old, calculated=old, billed=old)
        # Strip only runner metadata. Additional policy arithmetic must remain visible to the verifier.
        calc = re.split(r" \[(?:super |ens base |calib )", calc)[0].strip()
        row.update(calculation(calc, billed))
        if row["status"] == "verified":
            if min(old, sub["charge_price"]) <= 0 or RESTRICTION.search(reason):
                row["status"] = "coverage or policy restriction"
                continue
            gross = row["calculated_gross"]
            row["calculated"] = max(old, min(max_price, gross))
            billed_total = gross if repeated else money(billed * decimal(str(row["net_hourly_rate"])) * Decimal("1.19"))
            row["billed"] = max(old, min(max_price, billed_total))
    return records


ROLE_VERSION = "hourly-roles-v1"
SAMPLE_RESTRICTION = re.compile(RESTRICTION.pattern + r"|\b(?:sub[- ]limit|apportion\w*|rateabl\w*|prorat\w*)\b", re.I)


def trade_family(invoice):
    """Coarse grouping fixed before outcomes. Repeated invoices from one trade count once."""
    trades = re.findall(r"TRADE[ \t]*\n([^\n]+)", invoice)
    return " + ".join(sorted({" ".join(t.casefold().split()) for t in trades})) or "unknown"


def role_record(items, subs, legacy, invoice, max_price, mode, models):
    """One vote per arm with verified arithmetic, regardless of its number of samples."""
    from statistics import median
    indexed = {x["index"]: x for x in items}
    prices = {s["index"]: s for s in subs}
    if len(indexed) != len(items) or indexed.keys() != prices.keys():
        raise ValueError("model evidence and submitted lines differ")
    lines = {}
    for i, old in legacy.items():
        item = indexed[i]
        sub = prices[i]
        a, b = sub["charge_price"], sub["acceptance_limit"]
        arms = item.get("_super")
        if arms is None:
            name = "base" if item.get("_src") == "base" else "item"
            arms = {name: item}
            if "_base" in item:
                arms["base"] = item["_base"]
        evidence, votes = {}, []
        veto = min(a, b) <= 0 or mode == "split"
        missing_samples = False
        for arm, response in sorted(arms.items()):
            samples, verified = [], []
            if not response.get("_samples"):
                missing_samples = True
            for raw in response.get("_samples", []):
                obs = {**raw, **calculation(raw["calc"], decimal(str(old["billed_hours"])))}
                samples.append(obs)
                if (raw["covered"] is False or raw["related"] is False
                        or SAMPLE_RESTRICTION.search(raw["reason"] + " " + raw["calc"])):
                    veto = True
                if raw["covered"] is True and raw["related"] is True and obs["status"] == "verified":
                    verified.append(obs["calculated_gross"])
            evidence[arm] = samples
            if verified:
                votes.append(median(verified))
        status = "verified"
        if missing_samples:
            status = "missing sample archive"
        elif veto:
            status = "veto"
        elif not votes:
            status = "no verified arithmetic"
        anchor = min(max_price, money(decimal(str(median(votes))))) if status == "verified" else 0
        lines[i] = dict(billed_hours=old["billed_hours"], worker=old["worker"], repeated=old["repeated"],
                        reference=[a, b], candidate=[max(a, anchor), max(b, anchor)], evidence=evidence,
                        status=status)
        if mode == "split":
            lines[i]["classification"] = item.get("_classification")
    availability = mode
    if mode == "mixed":
        def both(x):
            keys = x.get("_super", {}).keys()
            return bool(keys & {"g4_i", "g4_b"} and keys & {"lu_i", "lu_b"})
        availability = "both providers" if all(both(x) for x in items) else "provider fallback"
    return dict(version=ROLE_VERSION, family=trade_family(invoice), availability=availability,
                models=models, lines=lines)
