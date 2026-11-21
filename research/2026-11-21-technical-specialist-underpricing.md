# Fixing specialist-service under-pricing (after game 34)

**Date:** 2026-11-21. **Type:** technical. **Depth:** quick (steps 1, 2, 5).

> **Assumptions:** the goal is a fix, deployable before the end of the competition, for lines where our pipeline prices specialist services (leak detection, damage assessment, measurement technicians, senior installers) 2-4x below t, without breaking lines where it is fair or high. Fair-play constraint: alpha's own transactions only, and no per-case threshold lookup (Navneet's decision). Builds on research/2026-11-21-technical-llm-price-bias-correction.md (and its german-price-references note) and research/2026-11-21-technical-model-choice-offpolicy.md.

## Problem statement (own data)

- **Game 34 (-9,685):** lines "Damage assessment and inspection" and "Indoor leak detection".
  - The base prompt's medians were 303 / 253.
  - The itemise (RND) prompt's medians were 89-155 / 107-143, with calc "1 hour inspection x EUR 65 + 35" and "flat rate EUR 100 net".
  - The ensemble's geometric mean gave a 158 / 145. Our own transactions prove t >= 511 / 520.
- **The same shape in game 20** (-3,890; t >= 481 / 707 vs a 205 / 326) and **game 21** (leak pinpointing t >= 449 vs a 142).
- **The itemise prompt hard-codes** "skilled trade labour 55-75 EUR/h; one attendance/vehicle/call-out charge is a flat 30-50 EUR".
- **Counter-cases where raising the price was wrong:** device diagnostics (game 33 L4), thermal camera hire (games 16, 25, 32), and ordinary repair or painter hours (g21 L4/L6/L8, g32 L14).

## Methodology

Three parallel web-research axes, notes in `research/2026-11-21-technical-specialist-underpricing/`:
1. German market rates for specialist services (Leckortung, Sachverständiger and Schadensgutachten fees, Messtechniker, Installateur-Meister hourly rates) vs general trade labour.
2. LLM numeric anchoring from prompt-supplied reference values, and how to give reference values without capping estimates.
3. Combining two estimators whose errors depend on the line type (gating or routing vs geometric-mean ensembles; conformal or group-wise calibration on small samples).

Synthesis against our own bounds follows below.

## Own-data check: estimator disagreement as a signal (games 16-34, alpha-only bounds)

Ensemble lines with a proven bound on t, grouped by the ratio of the base prompt's median to the itemise prompt's median:

| base / itemise | lines | t >= a (at or below t) | t < a (overshoot) |
|---|---|---|---|
| base >= 1.25x itemise | 28 | 22 (79%) | 6 |
| within 25% | 53 | 29 (55%) | 24 |
| itemise > base | 20 | 8 (40%) | 12 |

This suggests the direction of disagreement carries information. When the base prompt sits well above the itemise prompt, we were usually below t. Game 34 L1/L2, game 20 L1/L2 and game 21 L1-3 are all in that bucket. The 6 overshoots in the top bucket (g34 L5, g26 L9, g29 L2, g21 L6/L8, g25 L6) are repair and call-out lines, where leaning toward the base price would have hurt the issuer side.

## Axis notes (sub-agents)
- Estimator combination: research/2026-11-21-technical-specialist-underpricing/estimator-combination.md
- German specialist rates: research/2026-11-21-technical-specialist-underpricing/german-specialist-rates.md
- LLM anchoring and prompt design: research/2026-11-21-technical-specialist-underpricing/llm-anchoring-prompting.md

## Key findings

**The itemise prompt's labour figure is right for generic trades and wrong for specialists.** According to the Preisatlas Handwerk 2024 survey (534 firms), net averages are 65 EUR/h for masters and 56 EUR/h for journeymen (SHK 70 / 61), which matches the prompt's "55-75 EUR/h" (confidence High). Specialist services are priced differently:
- **Leak detection** is typically sold as a flat call-out of about 350-500 EUR net for a single-family home, about 120-170 EUR per on-site hour including equipment (company and price-guide sources, confidence Low).
- **Court expert rates** (JVEG Anlage 1, from June 2025) are 114 EUR/h for damage assessment and cause investigation (item 4.3) and 104 EUR/h for building services (item 4.2). That is a floor, since private rates are higher (confidence High, primary).
- **A consumer association's private expert rate** (VPB 2025) is about 155 EUR/h net, plus travel and meter fees, for a 2-3.5 h visit including the report.

Our own bounds agree independently: game 34's "Indoor leak detection" and "Damage assessment and inspection" were t >= 520 / 511 gross, game 20's t >= 707 / 481. That is the external range, not a number fitted to our cases.

**The mechanism is anchoring.** Lou & Sun (arXiv:2412.06593) found GPT-4-class models moved toward a prompt anchor in 151 of 162 comparisons. Expert-framed anchors were strongest, and chain-of-thought or "ignore the hint" instructions did not remove the effect. Only bracketing anchors (two values spanning the truth) helped (confidence High, with Nguyen 2024 agreeing). This suggests the single "55-75 EUR/h, call-out 30-50 EUR, 1-3 h" block acts as a cap for anything the model maps onto labour hours. A labour x rate template also has no slots for equipment, report or minimum charge, which is where specialist services get their value (inference, confidence Low).

**Combining the two estimators.** The forecast-combination literature (Smith & Wallis 2009; Armstrong 2001) favours equal weights over fitted per-type weights at our sample sizes. Disagreement between estimators is a real but understated uncertainty signal (Zarnowitz & Lambros 1987). With our cost asymmetry (rejecting a fair bill costs 1.5x, accepting an inflated one about 1x), the acceptance limit belongs at a higher quantile, and more so when the two prompts disagree. Our own data supports that direction: when the base prompt was at least 1.25x the itemise prompt, 22 of 28 lines had t >= a.

## Strategic recommendations (ranked)

1. **Fix the itemise prompt at the source: tiered, bracketing reference ranges instead of one labour anchor.** In step 2 of `ITEMISE_BLOCK`:
   - first classify each line as generic trade, specialist technician, expert assessment, or equipment hire;
   - then use that tier's range:
     - generic trade 55-75 EUR/h net;
     - leak detection with equipment a flat 300-600 EUR net per call-out;
     - expert damage assessment 100-160 EUR/h net, 2-4 h including the report;
     - measurement technician 90-140 EUR/h net plus equipment;
   - and add a component checklist (labour, call-out, equipment, report, minimum charge).

   Rationale: this targets the mechanism, and the ranges come from public market sources, not from our transactions. Cost: a full re-sample replay of the itemise half (about 33 games x 3 samples), then the PR #13 evaluator holdout plus the eval gate, then Navneet's yes.
2. **Interim, cached and cheap: a b-only disagreement rule.** When the base prompt's median is at least 1.25x the itemise prompt's, set the acceptance limit to max(ensemble b, base-prompt b) and leave a unchanged. Rationale: the costly leak (12.2k in game 34) is on the b side, and changing only b avoids the issuer-side overshoots that the top bucket also contains (6 of 28). Validate with the evaluator holdout and gate before deploying. The cost to watch is accepting more inflated bills on those lines.
3. **Keep K_INSPECT at 1.0.** Its regex mixes specialist services (under-priced) with device diagnostics and equipment hire (over-priced). The tiered prompt replaces it.
4. **Validation discipline.** Fix each rule before testing, score with leave-one-case-family-out where possible, and confirm on the next 5-10 live games (forking-paths risk from motivating cases).

## Risks and uncertainties
- The leak-detection price ranges rest on company and price-guide pages (Low). The JVEG and VPB figures are firmer.
- The anchoring-as-cap mechanism is inferred; no LLM study tests reference ranges as caps on price estimates.
- The b-only rule's 79% figure comes from 28 lines, several from the same case families (games 20, 21, 34).
- A prompt change re-rolls every line's estimate, so it can break lines that are currently fair. That's why the full replay and gate are required.

## Next steps
- Run recommendation 2 now in the evaluator (cached, no spend).
- Prepare recommendation 1 as a draft PR and run the re-sample replay on Navneet's yes (LLM spend).
