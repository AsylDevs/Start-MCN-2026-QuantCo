"""Classify invoice evidence once, then select insurer limits in the repair shadow."""
from datetime import datetime, timezone
import hashlib
import json
import time

import c2f
from hourly_review import invoice_hours
from service_shadow import ROW

VERSION = "repair-fields-v1"
PROMPT = """Classify every numbered invoice row using the claim, invoice and policy.
Return JSON {"items":[{"index":1,"kind":"labour","scope":"supported","quantity":"consistent",
"overlaps_with":null,"evidence":"a verbatim excerpt from the damage description"}]}.
kind is labour (trade hours), material, fee, or other. scope is supported, excluded or unclear.
quantity is consistent, conflict or unknown. Consistent means the account supports the billed quantity
or attendance, conflict means a material discrepancy, unknown means insufficient evidence. For each row
check earlier rows for overlapping work, including hours bundled into a package. overlaps_with is the
index of a plausible earlier overlapping charge, otherwise null. A repeated title alone cannot prove
fraud. If independent tasks are unclear use scope unclear. Evidence must be a short, verbatim excerpt
from the damage description supporting this assessment; use an empty string if unavailable. Do not price.
"""


def classify(case):
    started = time.monotonic()
    blocks = [section.partition("INVOICE")[0] for section in case["invoice"].split("AMOUNT UNIT TOTAL")[1:]]
    ids = [int(m[1]) for block in blocks for m in ROW.finditer(block)]
    if not ids or sorted(ids) != list(range(1, len(ids) + 1)):
        raise ValueError("incomplete invoice")
    hours = invoice_hours(case["invoice"], set(ids))
    # A later identical worker title on this contractor's invoice is ambiguous even
    # if the classifier misses the overlap. A different contractor starts a new group.
    repeated = set()
    for block in blocks:
        seen = set()
        for m in ROW.finditer(block):
            i = int(m[1])
            if i in hours:
                label = hours[i][0]
                if label in seen:
                    repeated.add(i)
                seen.add(label)
    rows = c2f.ask_llm_once(case, 0, PROMPT)
    if len(rows) != len(ids) or {r["index"] for r in rows} != set(ids):
        raise ValueError("classification and invoice indices differ")
    narrative = " ".join(case["description"].split()).casefold()
    fields = {}
    for r in rows:
        i, prior = r["index"], r["overlaps_with"]
        if (type(i) is not int or r["kind"] not in ("labour", "material", "fee", "other")
                or r["scope"] not in ("supported", "excluded", "unclear")
                or r["quantity"] not in ("consistent", "conflict", "unknown")
                or not isinstance(r["evidence"], str)
                or (prior is not None and (type(prior) is not int or not 1 <= prior < i))):
            raise ValueError("invalid classification")
        quote = " ".join(r["evidence"].split()).casefold()
        grounded = bool(quote and quote in narrative)
        eligible = (i in hours and i not in repeated and r["kind"] == "labour" and r["scope"] == "supported"
                    and r["quantity"] == "consistent" and prior is None and grounded)
        fields[str(i)] = dict(**r, billed_hours=float(hours[i][1]) if i in hours else None,
                              repeated_title=i in repeated, grounded=grounded, eligible=eligible)
    return dict(version=VERSION, model=c2f.MODEL, prompt=PROMPT, fields=fields,
                elapsed_s=round(time.monotonic() - started, 3), recorded_at=datetime.now(timezone.utc).isoformat())


def route(candidate, control, classification):
    if classification["version"] != VERSION or classification["model"] != candidate["config"]["model"]:
        raise ValueError("classification model or version mismatch")
    if (candidate["treatment"] != "candidate" or control["treatment"] != "control"
            or any(candidate[k] != control[k] for k in ("version", "game", "config", "samples", "files"))
            or any(candidate[k] != classification[k] for k in ("game", "files"))):
        raise ValueError("unmatched case, treatment or pricing configuration")
    limits = {q["index"]: q["acceptance_limit"] for q in candidate["quotes"]}
    ids = {int(i) for i in classification["fields"]}
    if (limits.keys() != ids or {q["index"] for q in control["quotes"]} != ids
            or len(candidate["quotes"]) != len(ids) or len(control["quotes"]) != len(ids)):
        raise ValueError("unmatched quote indices")
    quotes = []
    for q in control["quotes"]:
        i = q["index"]
        limit = q["acceptance_limit"]
        if classification["fields"][str(i)]["eligible"]:
            limit = max(limit, limits[i])
        quotes.append({**q, "acceptance_limit": limit})
    parents = {name: hashlib.sha256(json.dumps(record, sort_keys=True, allow_nan=False).encode()).hexdigest()
               for name, record in (("candidate", candidate), ("control", control), ("classification", classification))}
    meta = {k: candidate[k] for k in ("game", "version", "files", "samples", "config")}
    return dict(meta, treatment=VERSION, parents=parents, quotes=quotes,
                recorded_at=datetime.now(timezone.utc).isoformat())


def material_history(game, case, classification, priors):
    """List exact invoice-row comparables and earlier fair rejected bills, without modifying quotes."""
    def keys(invoice):
        keys_by_line = {}
        for page in invoice.split("INVOICE NO.")[1:]:
            trade = page.partition("TRADE")[2].partition("FROM")[0].strip().casefold()
            if not trade:
                continue
            table = page.partition("AMOUNT UNIT TOTAL")[2].partition("INVOICE")[0]
            matches = list(ROW.finditer(table))
            for pos, match in enumerate(matches):
                end = matches[pos + 1].start() if pos + 1 < len(matches) else len(table)
                # Preserve the full specification, quantity and unit. No fuzzy substitutions.
                row = " ".join(table[match.end():end].casefold().split())
                keys_by_line[int(match[1])] = (trade, row)
        return keys_by_line

    targets = {i: key for i, key in keys(case["invoice"]).items()
               if classification["fields"][str(i)]["kind"] == "material"
               and classification["fields"][str(i)]["quantity"] in ("conflict", "unknown")}
    evidence = {i: [] for i in targets}
    for prior_game, invoice, rows in priors:
        if prior_game >= game:
            raise ValueError("comparables must predate the target game")
        for line, key in keys(invoice).items():
            if key not in targets.values():
                continue
            fair_bills = [r["amount"] / 1.5 for r in rows if r["line_item_index"] == line
                          and "alpha" in (r["reviewer"], r["issuer"]) and not r["accepted"] and r["amount"] > 0]
            for i, wanted in targets.items():
                if wanted == key:
                    evidence[i].append(dict(game=prior_game, line=line,
                                            fair_lower=round(max(fair_bills), 6) if fair_bills else None))
    return evidence
