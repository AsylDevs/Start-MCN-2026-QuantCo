"""Collect repair-pricing shadow quotes from released case files, or score saved quotes."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import gzip
import hashlib
import json
import math
import os
from pathlib import Path
import tempfile
import time

import c2f
from service_shadow import ROW

VERSION = "standard-repair-v1"
COMMON = """Read each invoice line independently, including helper labour and every zero-worthy line.
For damaged pre-loss components with a standard-equivalent clause, price the standard equivalent.
Separate a change in grade/unit rate from a change in the quantity required. Start with billed quantities
and hours. Reduce only for evidenced excess, a new installation, unrelated or duplicate work, or actual
policy mechanics. Check repeated labour on the same contractor invoice for overlap without assuming
identical job titles prove duplication. An unpictured helper or a small visible leak alone does not
establish fewer hours. Respect actual scope, exclusions, shared caps, tax and deductibles.
"""
METHODS = {
    "base": """Reconstruct the standard-grade repair at invoice quantities, including support labour.
Assess which items had a pre-loss equivalent and which were genuinely added. Explain the basis of each zero.""",
    "itemise": """Audit deductions line by line. In calc give billed quantity, allowed quantity,
standard net unit rate, tax and resulting gross amount (or explain a policy cap).
In reason identify the invoice line, policy clause or case detail supporting each deduction.
Use uncertainty in the quantiles when the allocation is ambiguous. Check shared costs across lines.""",
}


def prompts():
    marker = "Respond with JSON only:"
    return {arm: c2f.PROMPT_BASE.replace(marker, COMMON + method + "\n" + marker).replace(
        '"reason":"<=20 words"', '"calc":"brief build-up","reason":"specific evidence or no deduction"')
            for arm, method in METHODS.items()}


def indices(invoice):
    rows = []
    for section in invoice.split("AMOUNT UNIT TOTAL")[1:]:
        rows.extend(int(m[1]) for m in ROW.finditer(section.partition("INVOICE")[0]))
    if not rows or sorted(rows) != list(range(1, len(rows) + 1)):
        raise ValueError("missing, repeated or unrecognised invoice indices")
    return set(rows)


def validate(items, expected, require_calc=True):
    if len(items) != len(expected) or {x["index"] for x in items} != expected:
        raise ValueError("draw and invoice indices differ")
    text_fields = ("description", "reason", "calc") if require_calc else ("description", "reason")
    for x in items:
        if (type(x["index"]) is not int or any(type(x[k]) is not bool for k in ("covered", "related"))
                or any(not isinstance(x[k], str) or not x[k].strip() for k in text_fields)):
            raise ValueError("invalid classification or missing calculation")
        values = [x[k] for k in ("p_ok", "p10", "median", "p90")]
        if any(type(v) not in (int, float) or not math.isfinite(v) for v in values):
            raise ValueError("invalid numeric belief")
        p, low, mid, high = values
        if not (0 <= p <= 1 and 0 <= low <= mid <= high):
            raise ValueError("unordered or out-of-range belief")


def case_hashes(root, case):
    files = [case["invoice_pdf"], c2f.find(root, "description.txt"), c2f.find(root, "policy.txt"), *case["images"]]
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}


def collect(game, root, samples, control=False):
    started = time.monotonic()
    case = c2f.load_case(root)
    if not (case["description"].strip() and case["policy"].strip()):
        raise ValueError("incomplete case documents")
    ids = indices(case["invoice"])
    instructions = {"base": c2f.PROMPT_BASE, "itemise": c2f.PROMPT} if control else prompts()
    with ThreadPoolExecutor(max_workers=2 * samples) as pool:
        futures = {arm: [pool.submit(c2f.ask_llm_once, case, 0, prompt) for _ in range(samples)]
                   for arm, prompt in instructions.items()}
        draws = {arm: [f.result() for f in group] for arm, group in futures.items()}
    for arm, group in draws.items():
        for items in group:
            validate(items, ids, require_calc=not control or arm == "itemise")
    merged = c2f.merge_ensemble(c2f.aggregate(draws["itemise"]), c2f.aggregate(draws["base"]))
    return dict(version=VERSION, treatment="control" if control else "candidate", game=game, recorded_at=datetime.now(timezone.utc).isoformat(),
                elapsed_s=round(time.monotonic() - started, 3), config=c2f.run_cfg(), prompts=instructions, samples=samples, draws=draws,
                files=case_hashes(root, case),
                quotes=c2f.clean(c2f.price_items(merged)))


def save(path, record):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, mode="w", delete=False) as tmp:
        staged = Path(tmp.name)
        try:
            json.dump(record, tmp, allow_nan=False)
            tmp.flush()
            os.link(staged, path)  # publish a complete record, never replace an earlier draw
        finally:
            staged.unlink()


def score(record, live, rows, reference=None):
    from backtest_ev import N_OPP
    from payoff_bounds import line_bounds
    quotes = record["quotes"]
    ids = {q["index"] for q in quotes}
    if len(quotes) != len(ids) or ids != set(live) or ids != {r["line_item_index"] for r in rows}:
        raise ValueError("candidate, live and settlement indices differ")
    baseline = live
    if reference is not None:
        if reference.get("treatment") != "control" or any(
                reference[k] != record[k] for k in ("version", "game", "config", "samples", "files")):
            raise ValueError("control and candidate must use the same case and pricing configuration")
        baseline = {q["index"]: (q["charge_price"], q["acceptance_limit"]) for q in reference["quotes"]}
        if len(reference["quotes"]) != len(ids) or baseline.keys() != ids:
            raise ValueError("control and candidate indices differ")
    issuer, insurer = [0., 0.], [0., 0.]
    for q in quotes:
        i = q["index"]
        new = q["charge_price"], q["acceptance_limit"]
        old, submitted = baseline[i][:2], live[i][:2]
        if any(type(v) not in (float, int) or not math.isfinite(v) or v < 0
               for v in (*old, *new, *submitted)):
            raise ValueError("invalid quote")
        a, b = line_bounds(old, new, submitted, [r for r in rows if r["line_item_index"] == i],
                           expected_opponents=N_OPP)
        for role, delta in ((issuer, a), (insurer, b)):
            for j in (0, 1):
                role[j] += delta[j]
    return issuer, insurer, [x + y for x, y in zip(issuer, insurer)]


def print_bounds(game, bounds):
    print(game, *("[" + ", ".join(f"{v:+.2f}" for v in pair) + "]" for pair in bounds),
          "(issuer, insurer, both)")


def frozen(path):
    from backtest_scoped import unpack
    with gzip.open(path, "rt") as f:
        games = json.load(f)
    for baseline in ("live", "control"):
        print(f"Compared with {baseline}")
        totals = [[0., 0.] for _ in range(3)]
        for game, data in games.items():
            lines = {int(i): line for i, line in data["lines"].items()}
            live = {i: row["live"] for i, row in lines.items()}
            bounds = score(data["candidate"], live, unpack(lines),
                           data["control"] if baseline == "control" else None)
            print_bounds(game, bounds)
            for total, pair in zip(totals, bounds):
                total[0] += pair[0]
                total[1] += pair[1]
        print_bounds("Total", totals)
    for game, data in games.items():
        if "classification" in data:
            from repair_fields import route
            result = route(data["candidate"], data["control"], data["classification"])
            lines = {int(i): line for i, line in data["lines"].items()}
            live = {i: row["live"] for i, row in lines.items()}
            for label, reference in (("live", None), ("same-model control", data["control"])):
                print_bounds(f"{game} classified vs {label}", score(result, live, unpack(lines), reference))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="command", required=True)
    draw = sub.add_parser("collect")
    draw.add_argument("game", type=int)
    draw.add_argument("case_dir", type=Path)
    draw.add_argument("output", type=Path)
    draw.add_argument("--samples", type=int, choices=(1, 2, 3), default=3)
    draw.add_argument("--control", action="store_true", help="use incumbent prompts with the same model configuration")
    fields = sub.add_parser("classify", help="extract typed case evidence without pricing or settlements")
    fields.add_argument("game", type=int)
    fields.add_argument("case_dir", type=Path)
    fields.add_argument("output", type=Path)
    selection = sub.add_parser("route", help="apply classified fields to matched, saved price draws")
    for name in ("candidate", "control", "classification", "output"):
        selection.add_argument(name, type=Path)
    history = sub.add_parser("materials", help="inspect matching rows from earlier released cases")
    history.add_argument("classification", type=Path)
    history.add_argument("case_dir", type=Path)
    history.add_argument("--prior", nargs=2, action="append", metavar=("GAME", "CASE_DIR"), required=True)
    compare = sub.add_parser("score")
    compare.add_argument("records", type=Path, nargs="+")
    compare.add_argument("--control-dir", type=Path, help="compare against GAME.json control draws in this directory")
    archive = sub.add_parser("frozen", help="re-score the recorded experiment offline")
    archive.add_argument("path", type=Path, nargs="?", default=Path(__file__).parent /
                         "research/standard-repair/four-games.json.gz")
    args = cli.parse_args()
    if args.command in ("collect", "classify"):
        if args.output.exists():
            cli.error("output already exists")
        if (c2f.MODEL not in ("gpt-6.2-sol", "gpt-5.6-luna") or not c2f.ENSEMBLE or c2f.SPLIT or c2f.SUPER_ENS
                or os.environ.get("C2F_OPENAI_FALLBACK_MODEL")):
            cli.error("select gpt-6.2-sol or gpt-5.6-luna for the single-model base + itemise ensemble and unset C2F_OPENAI_FALLBACK_MODEL for this process")
        if args.game < 1:
            cli.error("expected a positive game ID")
        if args.command == "collect":
            save(args.output, collect(args.game, args.case_dir, args.samples, args.control))
        else:
            from repair_fields import classify
            case = c2f.load_case(args.case_dir)
            save(args.output, dict(classify(case), game=args.game, files=case_hashes(args.case_dir, case)))
    elif args.command == "materials":
        import calib
        from repair_fields import material_history
        fields = json.loads(args.classification.read_text())
        case = c2f.load_case(args.case_dir)
        if fields["files"] != case_hashes(args.case_dir, case):
            cli.error("classification does not match current case")
        prior_cases = [(int(g), Path(d)) for g, d in args.prior]
        if any(not 0 < g < fields["game"] for g, _ in prior_cases):
            cli.error("prior cases must precede the classified game")
        priors = [(g, c2f.load_case(d)["invoice"], calib.transactions(g)) for g, d in prior_cases]
        print(json.dumps(material_history(fields["game"], case, fields, priors), indent=2))
    elif args.command == "route":
        from repair_fields import route
        save(args.output, route(*(json.loads(p.read_text()) for p in
                                  (args.candidate, args.control, args.classification))))
    elif args.command == "frozen":
        frozen(args.path)
    else:
        import backtest as bt
        import calib
        live = bt.live_submissions()
        for path in args.records:
            record = json.loads(path.read_text())
            game = record["game"]
            if record["version"] != VERSION:
                cli.error("incompatible record")
            control = json.loads((args.control_dir / f"{game}.json").read_text()) if args.control_dir else None
            bounds = score(record, live[game], calib.transactions(game), control)
            print_bounds(game, bounds)


if __name__ == "__main__":
    main()
