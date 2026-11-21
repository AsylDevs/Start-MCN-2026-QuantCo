# Closed-loop price-level calibration (after game 20)

Data: alpha's own transactions only (team rule), games 1-20. Code: `calib.py`. Evaluator: `backtest_ev.py --sens`.

## Problem: the price level drifts, and we corrected it by hand a game late

| games | priced lines | our a above t | t vs our a on fair lines (median lower bound) | 1.5x penalties for rejecting fair rival bills |
|---|---|---|---|---|
| 1-12 | 24 | 58% | t >= 1.3a | 8.6k |
| 16-20 | 19 | 11% | t >= 2.0a (t >= 1.7b) | 29.7k |

- The sign of the error flipped when the itemise prompt went live (game 13). Since game 16 we have been under-pricing: 0 overshoots in games 17-20, and in game 20 we rejected 8 of 11 rival bills on both priced lines (t >= 481 vs our b 254, t >= 707 vs b 381).
- Coverage calls are not the problem: in 20 games we never paid a penalty on a line we zeroed.
- Specific causes seen in the cases: the 50% surge-protector reduction (t was 1.26-2.07x our halved median on all 5 surge lines in games 17 and 19), low itemise anchors (call-out, insulation, disposal at 1.4-1.9x in game 18) and the luna base-arm shrink `K_OTHER_BASE` 0.7. Opus prices higher than luna at k = 1 (a replayed +12k better on games 1-20), but live is back on luna since game 21. Either way, this change makes the level self-correct from here on.

## Method

Per priced line, e = log(t / x1), x1 = what the pipeline would submit uncalibrated, e ~ N(mu, s). Bounds from our own
transactions: our bill paid 1.5a gives t >= a; our bill rejected at 0 gives t < a; a rival bill we rejected and paid 1.5x on gives t >= x.
mu is the MAP estimate (interval-censored likelihood) over the last W games, with a prior N(mu0, prior_sd) whose mean
makes k = 1, so with no data nothing changes. Then:

- a = k_a x a1 with P(t < a) = 0.30 (the charge quantile we already use; the a rule is near-flat around it given how rivals accept fair vs inflated bills).
- b = k_b x b1 with P(t < b) = 1/3 (accept iff P(t >= x) >= 2/3: rejecting a fair bill costs 1.5x, accepting an inflated one 1x).
- log k = mu + s * Phi^-1(P), fitted separately against the a1 and b1 references; clamped to [0.6, 2.5].

The reference for past games is the replay of the current config at k = 1 (`backtest/deployed.json`), so the fit
measures the bias of the config we are about to run, not of whatever was live then.

## Evidence (sequential replay, no lookahead: game g uses only games before g)

Totals over games 1-20 (game 1 is not replayable and scores the same for both), EUR, base / narrow / wide prior on t:

| config | k = 1 | calibrated | delta |
|---|---|---|---|
| **gpt-5.6-luna (live, the model we run)** | +38.3k / +42.9k / +34.9k | +42.8k / +50.1k / +39.0k | **+4.5k / +7.3k / +4.1k** |
| claude-opus-5-5 (cross-check only) | +50.6k / +57.2k / +44.4k | +57.7k / +64.9k / +52.0k | +7.1k / +7.7k / +7.6k |

- luna: better in 9-12 of 18 games depending on the prior, worst single game -931 (base/wide) or -2,513 (narrow); +2.8k of the gain is in games 16-20.
- The method has no model-specific part. Opus is shown only to check that the gain is not an artefact of one model's errors.
- Fitted now for the live config (luna, RND ensemble, B_Q_LARGE 0.50; games 10-21, 48 lines): **k_a 1.26, k_b 1.13**. With Opus as the reference (games 9-20): k_a 1.20, k_b 1.08.
- Game 21 is not in the replays: it has no cached LLM sample, and this check ran without API keys. `switch.py` on the bot adds it.

### Choosing the settings (and the overfitting risk)

The defaults (s 0.6, window 12, prior sd 0.15) come from a 27-cell grid on the same games. The prior width
decides it: with prior sd 0.5 the factor swings too far and loses up to 17k under the narrow prior. With sd 0.15, 8 of 9
(s, window) cells beat k = 1 on both models under all three priors. The default is the centre of that region, and all
its neighbours (s 0.45/0.75, window 8/20) also win everywhere, so the result does not hinge on one tuned point.
Still, 19 games is a small sample, and the bounds come from what was live then (an approximation for the replayed config).

## Limits

- Bounds are mostly one-sided (t >= x). How far above the bound t really is cannot be read from our data; that is why
  the prior is tight and `backtest_ev.py` is run under three priors.
- It corrects the overall level, not line types: per-type multipliers failed cross-validation (see `gap-to-leaders.md` on `rnd-pricing-v2`).
- A new model (e.g. a gpt-6 luna) starts at k = 1 until `switch.py` replays past games with it (one set of LLM calls per
  replayable game, cached afterwards), or until it has played some games live.
- After a model or setting switch, the factor is right only once `switch.py` has refreshed `backtest/deployed.json`
  (calib checks the full `cfg`). Until then it falls back to live games of that model, which may have run other settings.
