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
        parsed = CALC.fullmatch(calc)
        if not parsed:
            row["status"] = "unverified calculation"
            continue
        allowed, rate, subtotal, vat, total = parsed.groups()
        allowed, rate, vat = map(decimal, (allowed, rate, vat))
        net = allowed * rate
        gross = money(net * vat)
        row.update(allowed_hours=float(allowed), net_hourly_rate=float(rate), calculated_gross=gross)
        if not (0 < allowed <= billed and rate > 0) or (
            subtotal and abs(net - decimal(subtotal)) > Decimal(".01")
        ) or (total and abs(net * vat - decimal(total)) > Decimal(".01")):
            row["status"] = "inconsistent calculation"
        elif min(old, sub["charge_price"]) <= 0 or RESTRICTION.search(reason):
            row["status"] = "coverage or policy restriction"
        else:
            row["status"] = "verified"
            row["calculated"] = max(old, min(max_price, gross))
            # Repeated worker lines could represent overlapping labor. Retain the model's allocation.
            billed_total = gross if repeated else money(billed * rate * vat)
            row["billed"] = max(old, min(max_price, billed_total))
    return records
