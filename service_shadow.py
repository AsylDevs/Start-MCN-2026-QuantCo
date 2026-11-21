"""Shadow insurer limits for flat-rate building assessments and indoor leak detection.

v1 assumptions (gross EUR): docs/research/price-anchors.md. The EUR 400 indoor
package includes travel and technician time. EUR 240 assumes two expert hours
at EUR 120/h. These are hypotheses for a prospective test, not observed prices.
"""
import re

VERSION = "service-v1"
BASE_VERSION = "service-base-v1"
ROW = re.compile(r"^(\d+) (?=[A-Z])", re.M)
ASSESSMENT = re.compile(r"(?:building )?damage assessment(?: and inspection)?", re.I)
LEAK = re.compile(
    r"(?:indoor leak detection|leak detection and moisture measurement(?: for [\w -]+)?)"
    r"(?:,? incl\.? (?:measurement technician|technician labour)(?: and (?:vehicle|call-out))?)?", re.I,
)
MIXED = re.compile(r"\b(?:camera|hire|repair|drying|replacement|opening)\b", re.I)


def eligible_services(invoice):
    """Yield each eligible fee, trade and the other lines on the contractor invoice."""
    for section in re.split(r"TRADE[ \t]*\n", invoice)[1:]:
        trade = section.partition("\nFROM")[0].strip().lower()
        if trade not in {"damage assessment", "leak detection"}:
            continue
        body = section.partition("AMOUNT UNIT TOTAL")[2].partition("INVOICE")[0]
        matches = list(ROW.finditer(body))
        rows = [(int(m[1]), " ".join(body[m.end():matches[i + 1].start() if i + 1 < len(matches) else None].split()))
                for i, m in enumerate(matches)]
        # A package must occur once on this contractor invoice. Allocate separately
        # billed technician time and travel only within that invoice.
        targets = []
        extras = 0.0
        for idx, row in rows:
            flat = re.fullmatch(r"(.+?)(?<![\d.])1\s*flat rate", row, re.I)
            if flat and trade == "damage assessment" and ASSESSMENT.fullmatch(flat[1].strip()):
                targets.append((idx, 240.0))
            elif flat and trade == "leak detection" and LEAK.fullmatch(flat[1].strip()) and not MIXED.search(flat[1]):
                targets.append((idx, 400.0))
            elif hours := re.fullmatch(r"(?:measurement|service) technician(?: hours)?\s+(\d+(?:\.\d+)?)\s*hrs?", row, re.I):
                extras += float(hours[1]) * 83.0
            elif re.fullmatch(r"Vehicle costs\s+1\s*(?:hrs?|pcs|flat rate)", row, re.I):
                extras += 36.0
            else:
                break
        else:
            if len(targets) == 1:
                idx, fee = targets[0]
                yield idx, max(0.0, fee - extras), trade, [i for i, _ in rows if i != idx]


def service_fees(invoice):
    return {idx: fee for idx, fee, _, _ in eligible_services(invoice)}


def proposed_limit(live_b, fee):
    return max(live_b, fee) if live_b > 0 else live_b


def annotate(subs, invoice):
    """Attach the shadow quote to the private log fields, before outcomes exist."""
    fees = service_fees(invoice)
    for s in subs:
        b = s["acceptance_limit"]
        shadow = proposed_limit(b, fees.get(s["index"], 0))
        s["_service_shadow_b"] = shadow
        base_b = s.get("_base_limit", b) if s["index"] in fees else b
        s["_specialist_base_b"] = proposed_limit(b, base_b)
