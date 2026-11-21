# Why we trail the leaders, and what is left to try (after game 18)

Data: public standings, per-game nets and per-team Performance summaries (aggregate counts only), plus alpha's own
transactions. No other team's transaction rows (team rule). Evaluator: `backtest_ev.py`, which reproduces our real
leaderboard net exactly on our live submissions (games 1-18, +20,661).

## The gap

| | leader | alpha |
|---|---|---|
| Income (issuer) | 135.8k | 105.1k |
| Costs (insurer) | 64.5k | 84.5k |
| Fraudulent bills accepted | 37 | 107 |
| Wrongful-rejection penalties | 75 | 84 |
| Share of own bills accepted | 18% | 76% |
| Losing games | 0 of 18 | 6 of 18 |

- **We zero 54 of 100 lines.** The issuer side cannot lose money (a rejected overcharge pays 0), so a zeroed line
  forgoes income whenever an insurer misclassifies it. The leader's 18% acceptance share suggests it charges on almost
  every line. Our a-gate (charge when coverage is doubtful) never fired in 18 games, so we have no own data on this.
- **Our priced bills:** 48% accepted, 21% rejected but fair (paid 1.5a), 31% rejected as over t (paid 0).
- **Insurer side:** the extra cost is paid fraud, not penalties. Lowering b globally does not fix it (below).
- **Config churn:** six model switches in 18 games, each on about one game of evidence.

## What the evaluation says (current live config replayed on games 2-18)

- The current config scores +41.3k (base prior) against +20.7k live, but almost all of it is in games 2-11.
  Games 12-17 are about break-even (-715, -490, -666, +406, -468, -43): the settings were tuned on the early games.
- **By line type:** device and repair/other lines carry the profit (+23.6k, +11.3k). Travel and small materials
  are about break-even. Labour lines cost 12.6k on the insurer side against 13.8k income.
- **Per-type a/b multipliers do not survive cross-validation.** Leave-one-game-out: +4.3k (base prior), +7.8k
  (wide), **-16.0k (narrow)**. Seven types x two knobs on 45 lines fits noise. Not shipped.
- **Global a/b multipliers:** (1.0, 1.0) is as good as any setting across the three priors; every shift wins
  under one prior and loses under another. The pricing rules are not the bottleneck; the estimates are.
- **Repeated items do not share t** ("Vehicle costs": t < 31 in game 11, t >= 68 in game 18), so a past-line
  memory would mislead as often as it helps.
- **Raising b** cannot be settled from own data: its value depends on the amounts of rival bills we rejected at 0,
  which we never see (the result swings from +3.8k to -10k with that assumption).

## Controlled model comparison (same prompts and settings, `backtest_ev.py`)

Totals cover games 1-18; game 1 is not replayable and scores -3.4k (0/0) for every model, so differences are unaffected.

| model (ensemble, effort low) | base | narrow | wide | games 12-18, base |
|---|---|---|---|---|
| gpt-5.6-luna (live) | **+37.9k** | **+43.5k** | **+34.0k** | -0.3k |
| gpt-5.6-terra | +37.5k | +42.9k | +31.1k | +1.4k |
| gpt-6.2-sol | +13.3k | +8.0k | +12.8k | -1.0k |

- Terra is a wash (slightly better on recent games, worse on early ones). Sol is far worse: it prices more
  conservatively and undercharges device lines, which carry most of our profit. **Keep luna.** A stronger model is
  not automatically a better t estimator here.
- Found while running this: the combined/ensemble call sent a temperature to `gpt-6.*` models, which reject it, so
  every call would have failed live. Fixed (`gpt-6` now counts as a reasoning model).

## Levers left

1. Better estimates from prompts (not model swaps: see the comparison above), compared on all replayable games with
   `backtest_ev.py --sens`.
2. Charge on every line (`C2F_CHARGE_ALL=1`): zero money risk, value unmeasured, measure from own transactions.
   Pitch trade-off: deliberately billing for items we think are excluded is within the rules but should be stated
   openly in the write-up.
3. Freeze the config for at least 5 games between changes.
