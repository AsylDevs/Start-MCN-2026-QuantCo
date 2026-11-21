# Decisions per game

Every decision taken for a game (settings, per-line pricing choices, manual overrides, resubmits, code/model changes). Auto entries come from `c2f.py`; manual decisions are added under the game with the reason. Never delete entries.

## Game 0 (test game)
- Dry runs only (nothing stored). Used to validate decrypt, parsing, LLM output and pricing. Model `gpt-4o`, 1 sample. Line 4 (annual boiler service) zeroed as excluded maintenance.

## Game 1 (electronics surge)
- 13:00:03 auto: `gpt-4o`, 1 sample, a=q0.30, b=q0.33. Line 1 got p_ok=0.5 so pricing collapsed to a=b=0; line 2 (diagnostic + call-out) 0/0 (excluded).
- Decision (manual, 13:00:22): fix by flooring p_ok at 0.9 when the model says covered AND related, because the zero was an artefact of an uncalibrated p_ok. Restarted daemon.
- Side effect: the restarted daemon replayed game 1 at 13:00:21 (a=3792.79, b=3959.56). Decision: resubmit by hand at 13:00:32 (last write wins): line 1 a=2215.16, b=2257.28, line 2 0/0. Later added a startup check so the daemon skips games already in GAME_LOG.md.
- Post-game analysis (manual policy read): 2.3.3 caps appliances at EUR 5,000 incl. VAT and halves the payout when no surge protection is established; likely t <= 2,500 for line 1; line 2 t = 0 (7.1.8(d)/(e)). Our final submission (2215/2257) is consistent with that.

## Game 2 (laptop)
- 13:13:19 auto: `gpt-5.5`, effort low, 3 samples (temp 0 / 0.5 / 0.5), median p10/p90 aggregation. Line 3 (pre-existing scuff) zeroed; others priced a=q0.30 b=q0.33. No manual intervention.

## Process / system decisions (applied to all later games)
- 12:46 HARD RULES set: log every game (GAME_LOG.md), record every case key (KEYS.md), log every decision (this file); all in CLAUDE.md and agent memory.
- b = q0.33 of t (reject iff P(a<=t) < 2/3), a = q0.30 capped at b. Unverified against real t; revisit with leaderboard data.
- 13:05 prompt now lists payout mechanics (shared sub-limits, percentage reductions, no-improvement, call-out rules); aggregation uses median p10/p90 (the widest range dragged game 1 line 1 to a=652).
- Models: 4o (game 0-1) -> `gpt-5.5` at 13:12 (applies the halving rule, 14-22s) -> `gpt-5.6-luna` at 13:16 (7.9s, got game 1 line 2 right). Reason: policy-clause reasoning quality.

## Game 1 (dry run) - auto decisions 13:18:14 UTC
- settings: model `gpt-5.6-luna`, effort `low`, samples 3, temp 0.5, a=q0.30, b=q0.33, outcome: dry run, not submitted
- line 1 (Surge-damaged home electronics (speaker syste): priced a=586.86 b=604.85; model median 700.0, p_ok 0.9766666666666667
- line 2 (Diagnostic surge-failure report and technicia): zeroed (not covered/related or too uncertain); model median 0.0, p_ok 0.0033333333333333335

## Game 1 (dry run) - auto decisions 13:23:34 UTC
- settings: model `gpt-5.6-luna`, effort `low`, samples 3, temp 0.5, a=q0.30, b=q0.33, outcome: dry run, not submitted
- line 1 (Surge-damaged home electronics (speaker syste): priced a=946.30 b=946.30; model median 1250.0, p_ok 0.9733333333333333
- line 2 (Diagnostic surge-failure report and technicia): zeroed (not covered/related or too uncertain); model median 0.0, p_ok 0.0

## Manual decision - merged PR #2 (policy rules) - 2026-11-21
- Charge price `a` rule changed from fixed 0.30 quantile to `argmax a*P(t>=a)` (`optimal_a`, capped at b and median). `C2F_A_MODE=quantile` restores the old rule. Why: overshooting t earns nothing from rejecting opponents; theory puts a at ~0.75-0.8x median. b unchanged (1/3 quantile).
- Evidence is theoretical plus a game 1 dry run (no leaderboard data yet): tests/test_pricing.py passes. Revisit once leaderboard payoffs show whether a is too low.
- Merged PR #2 on GitHub and pulled main into navneet-pipeline (kept gpt-5.6-luna and DECISIONS.md).

## Manual decision - revert a-rule default to quantile - 2026-11-21
- `C2F_A_MODE` default changed from `optimal` back to `quantile` (a = q0.30 capped at b). `C2F_A_MODE=optimal` still enables PR #2's rule.
- Why: leaderboard transactions for games 1-2 show true t above our median on every covered line (game 2 line 1 t >= 808 vs median 700, line 2 t >= 342 vs 320), so a < t already and a lower a (about 0.77x median) only loses money (~100 EUR/opponent on line 1).
- Caveat: only 2 finished games. Consider raising C2F_A_Q toward 0.5 as medians run low; revisit as more results arrive.

## Game 3 - auto decisions 13:26:51 UTC
- settings: model `gpt-5.6-luna`, effort `low`, samples 3, temp 0.5, a=q0.30, b=q0.33, outcome: submitted 6 lines
- line 1 (Hole drilling): zeroed (not covered/related or too uncertain); model median 0.0, p_ok 0.016666666666666666
- line 2 (Installation of the new glass into the frame): zeroed (not covered/related or too uncertain); model median 0.0, p_ok 0.016666666666666666
- line 3 (Made-to-measure replacement glass pane): zeroed (not covered/related or too uncertain); model median 0.0, p_ok 0.016666666666666666
- line 4 (Repair of dented and gouged solid-wood door f): priced a=328.51 b=341.41; model median 416.5, p_ok 0.94
- line 5 (Repair and refinish of scratched and chipped ): priced a=187.99 b=196.57; model median 250.0, p_ok 0.9066666666666666
- line 6 (Vehicle costs): priced a=56.06 b=58.21; model median 71.4, p_ok 0.8233333333333334

## Game 3 (dry run) - auto decisions 13:37:38 UTC
- settings: model `gpt-5.6-luna`, effort `low`, samples 3, temp 0.5, a=q0.30, b=q0.33, outcome: dry run, not submitted
- line 1 (Hole drilling): zeroed (not covered/related or too uncertain); model median 0.0, p_ok 0.0
- line 2 (Installation of the new glass into the frame): zeroed (not covered/related or too uncertain); model median 0.0, p_ok 0.0
- line 3 (Made-to-measure replacement glass pane): zeroed (not covered/related or too uncertain); model median 0.0, p_ok 0.0
- line 4 (Repair of dented and gouged solid-wood door f): priced a=286.77 b=296.98; model median 357.0, p_ok 0.9266666666666666
- line 5 (Repair and refinish of scratched and chipped ): priced a=180.01 b=188.01; model median 238.0, p_ok 0.8966666666666667
- line 6 (Vehicle costs): priced a=36.75 b=38.31; model median 48.0, p_ok 0.76

## Manual decisions - post game 3 analysis, before game 4 - 2026-11-21 13:38 UTC
- Phase-1 fast submit: the first finished LLM sample is submitted immediately, the 3-sample aggregate overwrites it (deadline 47s). Why: a failed/slow LLM call previously left a=b=0 on every line. Daemon no longer marks a game done until play() succeeds; retries until age 50s. Daemon runs under `caffeinate`.
- Prompt: extract numeric anchors from description.txt and keep line totals consistent (game 2 laptop: medians 700/320 vs t >= 808/342).
- Sigma floor 0.05 -> 0.25 (`C2F_SIGMA_FLOOR`): observed per-line error about +/-25-30%. a/b rules unchanged (quantile). Evidence: research/2026-11-21-technical-c2f-gap-analysis.md (only 7 informative lines; revisit with more games).

## Game 4 - auto decisions 13:40:10 UTC
- settings: model `gpt-5.6-luna`, effort `low`, samples 3, temp 0.5, a=q0.30, b=q0.33, outcome: phase-1 fast submit (1 sample)
- line 1 (Recover stolen bicycle from secured location,): priced a=187.67 b=192.79; model median 220.0, p_ok 0.97
- line 2 (Repair theft damage to bicycle (frame and bra): priced a=212.09 b=217.82; model median 250.0, p_ok 0.94
- line 3 (Labour and sundries): priced a=21.62 b=22.75; model median 30.0, p_ok 0.72

## Game 4 - auto decisions 13:40:11 UTC
- settings: model `gpt-5.6-luna`, effort `low`, samples 3, temp 0.5, a=q0.30, b=q0.33, outcome: submitted 3 lines
- line 1 (Recover stolen bicycle from secured location,): priced a=186.91 b=192.09; model median 220.0, p_ok 0.9633333333333333
- line 2 (Repair theft damage to bicycle (frame and bra): priced a=227.62 b=233.94; model median 270.0, p_ok 0.9299999999999999
- line 3 (Labour and sundries): priced a=41.30 b=42.55; model median 50.0, p_ok 0.74

## Manual decision - split pricing pipeline (PR vasiliy-dev-pricing-split) - 2026-11-21
- Pipeline now runs 1 classification call (with policy: covered/related/p_ok + sub-limit, shared-limit group, payout factor) and N policy-free pricing calls in parallel; sub-limits and payout reductions are applied in code (`apply_mechanics`: shared limit scales all lines of a group, payout factor multiplies). `C2F_SPLIT=0` restores the old combined call. Models are separate env vars: `C2F_CLASS_MODEL`, `C2F_PRICE_MODEL` (both default to `OPENAI_MODEL`, so no model change by default).
- Why: overshoots of t came from sub-limit anchoring (game 1 line 1) and mixed policy+price reasoning; classification showed no observed errors over 15 lines, pricing caused nearly all identifiable loss (analysis of games 1-5).
- a: lines shaped by policy mechanics (`_mech`) get a x `C2F_MECH_A_SHRINK` (0.85). Global a rule unchanged (quantile 0.30), because games 1-2 showed our medians below t on plain covered lines.
- b: `C2F_B_Q` default 1/3 -> 0.5 (b about at the median). Why: 11 wrongful rejections (1.5x each) over games 1-5. Judgment call, not yet validated; revisit with more results.
- Not validated against the LLM or the API (offline tests only): dry-run games 0-4 and compare a/b before relying on it.

## Manual decision - reliability fixes + offline benchmarks (PR #3, pipeline-review findings) - 2026-11-21
- `aggregate` now ignores null/NaN/negative/non-numeric numbers and items with index < 1 (a single bad sample used to crash the round or put NaN in the PUT); `clean()` guarantees finite, non-negative, unique positive indices; lines are capped at `C2F_MAX_LINE_EUR` (250000) against unit typos.
- Daemon: games count as played only if the log section has `**submitted` (failed, dry-run and phase-1-only entries are retried after a restart); one daemon per machine via flock (`runs/daemon.lock`). Still run exactly ONE machine (laptop XOR VM).
- LLM deadline is anchored to the game start (`54 s - age`, min 12 s) instead of the time play() was entered; photos are downscaled to 1024 px JPEG (Pillow) and sent only in the classification call; a line-count mismatch vs the invoice parser is logged as a warning.
- a-gate: lines flagged not covered but with P(covered) in [0.15, 2/3) get a > 0 (x0.6) with b = 0. Why: simulator shows zeroing a truly covered line costs about 928/line vs about 88 for pricing an excluded one. Contradictory output (flag false, p_ok >= 2/3) stays zero.
- `bench/` + `.github/workflows/gate.yml`: offline gate (fuzz, invariants, simulator regression, line counts) and the payoff simulator. Findings: median accuracy dominates (a 35% bias is worth ~100% of net, rule choices 1-5%); b=median is a small average win; a rule choice is within 1-5% when calibrated.
- Not validated with a real LLM or API call.
