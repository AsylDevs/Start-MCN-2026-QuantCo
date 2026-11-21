# Competitor patterns and a proposal for improving line-item decisions

**Status:** research proposition for another agent to evaluate; not an implementation decision.

**Reference point:** project `origin/main` at `f85c062b7525de575c82ac2750bd964d522dafcf` (2026-11-21). The active worktree may be on a different commit. Tournament figures below are from the project’s own historical analysis and game log, not a claim about standings after that snapshot.

## Summary

The project already has policy-aware classification, itemized pricing, an expected-value evaluator, and closed-loop calibration. The remaining weakness is that fair-value estimates still come from a small number of noisy LLM samples, with limited external price evidence. Competitors with stronger estimating systems ground line decisions in repair operations, parts and labor data, insurer rules, and evidence linked to each conclusion.

**Proposition:** keep the current LLM as the fast case reader, but require it to produce a structured, evidence-backed repair calculation. Add deterministic consistency checks and use observed tournament outcomes to calibrate the model’s price distribution and decision thresholds. Evaluate the changes chronologically on held-out games before deployment.

## What our data says

- The repo’s post-game-18 comparison shows our costs as insurer at €84.5k versus the leader’s €64.5k; we accepted 107 fraudulent bills versus 37. Our own-bill acceptance share was 76%, against 18% for the leader. This indicates material losses on both sides of the game, not a single isolated threshold problem. See [`docs/research/gap-to-leaders.md`](../docs/research/gap-to-leaders.md).
- Our error direction changed over time. The current-main calibration analysis reports that we priced above fair value on 58% of priced lines in games 1–12, but only 11% in games 16–20; later, low acceptance limits caused substantial wrongful-rejection penalties. A fixed global adjustment risks correcting yesterday’s bias. See [`docs/research/price-level-calibration.md`](https://github.com/Larsters/Start-MCN-2026-QuantCo/blob/f85c062b7525de575c82ac2750bd964d522dafcf/docs/research/price-level-calibration.md).
- In game 22, the laptop repair’s three sample medians were €549, €850, and €960. The submitted charge was €593.51 and exceeded the threshold inferred from our transactions; the game lost €1,244 on only two lines. See [`GAME_LOG.md`](../GAME_LOG.md#L1002).
- The game-18 analysis found that per-type multipliers did not generalize in leave-one-game-out evaluation. The small dataset makes category-specific tuning easy to overfit. See [`docs/research/gap-to-leaders.md`](../docs/research/gap-to-leaders.md).

## Relevant competitor approaches

### CCC Intelligent Solutions: line-level estimates grounded in repair data

CCC says its estimating product predicts repair-versus-replace, remove-and-install operations, and labor hours from qualified damage photos, configured to insurer rules. It also describes using historical claims data, supplier connections, parts pricing, and OEM repair procedures. This is much closer to a repair-cost model than asking an LLM for one unconstrained total.

- [CCC claims estimating](https://www.cccis.com/insurance-carriers/apd/claims-estimating)
- [CCC 2024 Form 10-K](https://www.sec.gov/Archives/edgar/data/1818201/000095017025026848/cccs-20241231.htm)

**Transfer:** represent each estimate as components (scope, quantity, parts/materials, labor operations and hours, rates, tax) and apply applicable policy rules after estimating cost. We do not have CCC’s proprietary historical data; the useful lesson is the structure and grounding, not the claim that our estimates can match its accuracy.

### Tractable: damage assessment with confidence and a separate decision

Tractable describes photo-based damage assessment that includes certainty scores reflecting image quality and damage severity, and makes clear that assessment is not itself the final claim decision.

- [Tractable](https://tractable.ai/)
- [Tractable repairer product terms](https://tractable.ai/wp-content/uploads/2025/10/Repairer-Product-TC-20250220.pdf)

**Transfer:** retain separate outputs for (1) what damage and work are supported, (2) the gross fair-cost distribution, and (3) coverage and the resulting game actions. Use uncertainty in the action layer, instead of treating three sample answers as a reliable interval by default.

### Lemonade: automate routine work and route exceptions

Lemonade’s 2025 Form 10-K describes AI handling first notice of loss and automating a portion of claims, while routing claims outside its authority or with concerns to human specialists.

- [Lemonade 2025 Form 10-K](https://www.lemonade.com/investor-relations-bo/wp-content/uploads/docs/LMND-2025-Form-10-K_FINAL.pdf)

**Transfer:** the tournament has no human-review path, so use disagreement or missing evidence as an exception signal for more conservative choices, additional fast checks, or an explicit no-bet/zero action where appropriate. Do not interpret the company’s human escalation workflow as directly available here.

### YC companies: cross-check facts and attach evidence

Hesper AI describes agents that read claim documents, verify facts, check coverage, and deliver an audit-ready file with evidence behind flags. Rote describes using technical repair data to support repair-shop estimates and disputes. These are company descriptions and should be treated as product claims, not independent evidence of performance.

- [Hesper AI on Y Combinator](https://www.ycombinator.com/companies/hesper-ai)
- [Rote on Y Combinator](https://www.ycombinator.com/companies/rote)

**Transfer:** require a source for each consequential intermediate fact: policy clause, damaged component, quantity, referenced part or price anchor, and duplicate/overlap finding. Keep the explanation short but make it traceable to the case evidence.

## Proposed work for the next agent

1. **Audit the current-main pipeline and its calibration boundary.** Confirm which model/config the live runner uses, whether it matches the calibration replay, and how the system behaves on a cold-start or model switch. The game-22 log records `gpt-6-luna`, while current-main calibration evidence is based on other model/config combinations; do not assume those factors transfer.
2. **Prototype a structured estimate contract.** For each line, emit supported scope, quantity, included/excluded components, unit/parts basis, labor hours and rate, VAT, gross total, source/evidence, and uncertainty. Have deterministic code validate arithmetic, policy caps, duplicates, quantities, and gross-versus-net handling.
3. **Measure disagreement as uncertainty.** Record per-sample component calculations and compare their dispersion with resolved outcome bounds. Do not label the raw sample range as a calibrated confidence interval. Fit/calibrate intervals only with chronological or leave-game-out data, and respect that tournament outcomes often provide censored bounds on fair value rather than its exact value.
4. **Score the action, not only price error.** Evaluate issuer charge `a` and insurer limit `b` against the actual payoff rule, using the existing `backtest_ev.py` sensitivity and multiple assumptions for unobserved rival bills. Keep the model/calibration config fixed during each evaluation.
5. **Run a small, reversible pilot.** Compare the existing pipeline against the structured estimate plus validators on cached cases. Report per-game net, issuer income, insurer costs, wrongful-rejection penalties, fraudulent bills accepted, over-threshold charges, estimate disagreement, latency, and failure rate. Deploy only if the improvement survives walk-forward evaluation and does not depend on one prior or one game.

## Research caveats

- Public product pages describe vendor capabilities; they do not establish a head-to-head benchmark against this tournament system.
- Enterprise competitors benefit from proprietary claim histories, repair networks, and operations data unavailable to this team.
- Our observed outcomes give partial bounds on the hidden fair value `t`; they are not a clean labeled dataset of exact prices.
- The project already has itemized pricing and closed-loop calibration in current main. The proposal is to strengthen the estimate inputs, uncertainty measurement, and validation discipline, not to replace those components without evidence.

## Review and recommended order (2026-11-21, after game 23)

**Verdict:** worth doing in a slimmed form. The facts above check out against the repo. The proposal is a research agenda, though, and its biggest items are either already built or need data we don't have. The backing research is [`2026-11-21-technical-claims-line-item-pricing.md`](2026-11-21-technical-claims-line-item-pricing.md), with notes in the folder of the same name.

**Take:**
- **Disagreement as an action signal (proposal item 3).** When sample medians spread widely (game 22: 549 / 850 / 960), shade the charge `a` harder, or shrink toward the conservative base-prompt estimate: in log space, weight `w = s²/(s²+τ²)` on the conservative estimate, with τ fitted on past lines. This fits with the idea logged at 18:06 UTC (raise `b` toward the highest sample median when medians are more than 2x apart): wider uncertainty means a lower `a` and a more tolerant `b`.
- **Cheap deterministic validators (part of item 2).** Check VAT and gross vs net, duplicate call-out or vehicle lines, and hours x rate arithmetic. Cap implied rates above about 90 EUR/h gross (150 for emergency call-outs), using German survey rates of 66.68–77.52 EUR/h gross on average and SHK master about 83 net. These are code-level guards, not prompt text.
- **Walk-forward evaluation and scoring the action (items 4 and 5).** Agreed. Keep the model and calibration config fixed during each comparison.

**Skip or defer:**
- **The full structured estimate contract with per-fact evidence (item 2).** The prompts already itemise (`calc:` lines like "2.5 h x EUR 65 + EUR 550 parts x 1.19"). Game 22 was not an arithmetic error: the model assumed EUR 550 of laptop parts. A validator cannot catch that without a parts price reference, which we don't have.
- **More competitor-pattern work.** Vendors price from proprietary catalogues; the transferable lessons (decompose, anchor, robust central tendency, treat uncertainty as an action signal) are already listed.

**Do first, in this order:**
1. **Audit the live calibration (item 1, the most urgent point here).** The VM runs `gpt-6-luna` with `calib.py`'s closed-loop factors (k_a 0.914, k_b 0.869 at game 23, fitted on n_a = 7 lines from other model configs). Check whether these factors help or hurt for gpt-6-luna before building anything new. That needs a one-off gpt-6-luna fill of the backtest LLM cache.
2. **Fix the price level.** Charge about 0.70 x a debiased log-space aggregate instead of the 0.30 quantile of the LLM's own interval. The report's fit puts t's median at about 0.76 x our logged median (22 of 39 priced lines overshot). Tune the factor per estimator: in the single-call PoC (`poc_dumb.py`, not on main), raw one-shot prices sat at a median 0.75x of the proven lower bound of t, so a haircut fitted on the pipeline's medians does not transfer.
3. **Set `b` at the 1/3 quantile of the same calibrated belief** (1.5x wrongful-reject penalty), with no separate large-line rule. History cuts both ways here (too lenient in games 7, 9 and 22, too strict in 16–20), so gate it on `backtest_ev.py --by-type`.
4. **Then the disagreement rule and the validators above.**

Each step: `backtest.py`, then `backtest_ev.py --sens backtest/deployed.json backtest/last.json`. It must win under all three t-priors without adding overshoots, and deploy only via `switch.py`. Note that the VM tracks `main` and auto-restarts between games, so a merge to main is a deploy.

## Backtest results (supersede the order above), 2026-11-21 ~18:40 UTC

Setup: games 2–23 replayed from cached LLM output for each model with main's pipeline. `calib.py backtest` adds no-lookahead calibration, and `backtest_ev.py --sens` scores EUR expected value under three t-priors (base / narrow / wide).

| Variant (22 games) | base | narrow | wide |
|---|---|---|---|
| gpt-5.6-luna, no calib | +41.3k | +46.8k | +37.4k |
| **gpt-5.6-luna + calib** | **+48.1k** | **+56.1k** | **+44.0k** |
| gpt-6-luna, no calib | +33.0k | +32.8k | +29.1k |
| gpt-6-luna + calib | +43.9k | +48.0k | +39.3k |
| gpt-6-luna + calib, disagreement weights (invvar, τ 0.2) | +44.3k | +48.5k | +39.7k |
| gpt-5.6-luna + calib, disagreement weights (invvar, τ 0.2) | +46.9k | +54.1k | +43.2k |
| gpt-6-luna + calib, no large-line b rule | +41.1k | +44.6k | +37.1k |

What this changes:
- **Price level: the report's "charge 0.70 × median" is contradicted for the current pipeline.** Calibration fitted on replays pushes prices up, not down: k_a 1.26–1.50 by games 20–23. The report's bias fit pooled older pipeline versions that overpriced (games 1–16). Not implemented.
- **Calibration is the lever, but only with a matching reference replay.** The VM (gpt-6-luna) had none: `deployed.json` is for gpt-5.6-luna, so `calib.py` fell back to 7 live lines and fitted k_a 0.914 / k_b 0.869, in the opposite direction from the replay evidence. With the per-model reference (this PR), the same fit gives k_a 1.462 / k_b 1.31 on 49 lines (games 12–23). For gpt-6-luna, calibration is worth +10.3k to +15.2k over 22 games.
- **Model: gpt-5.6-luna beats gpt-6-luna** by +4.2k / +8.1k / +4.7k with calibration, and by +8k to +14k without.
- **Disagreement weighting and dropping the large-line b rule** do not pass the gate (mixed or negative). Not shipped.
- **Calibration settings:** raising K_MAX from 1.5 to 1.8 or 2.2 is worth about +60; prior SD 0.25 instead of 0.15 is mixed. Kept as they are.
