# Post game 18: why games 16-18 underpriced, and what the backtest says (alpha-only data)

**Data:** alpha's own transactions only (games 1-19, via the dashboard's own-team proxy), `GAME_LOG.md` and `backtest/llm_cache.json` at `6e398ab`. `backtest.py` scoring and pricing code unchanged; the run was offline (truth from our own rows, cache-only LLM). It reproduces the deployed baseline exactly: low +62,686 / mid +98,945, overshoots 6/45, wrongful-reject pen 3,254, fraud-accept 701.

## What went wrong live
Every covered line in games 17 and 18 was a fair bill priced far below a proven lower bound on t (9-11 of 11 insurers paid us, so we were under almost every limit). The acceptance limit hung off the same low median, so we wrongly rejected 17 fair bills in game 17 (5.9k paid at 1.5x) and 29 in game 18 (8.1k).

## Main cause: the model switch, not the pricing rules
Games 17 and 18 were played on `claude-opus-5-5` and `claude-sonnet-5-5`, which have no entries in the backtest cache, so neither was backtested. The luna pipeline that is live again (since 16:49 UTC) prices the same cases much closer to t:

| line | live a / b | luna replay a / b | t at least |
|---|---|---|---|
| G17 L1 TV | 260 / 286 | 403 / 546 | 518 |
| G17 L4 plug and lead | 8 / 10 | 19 / 21 | 28 |
| G18 L1 copper pipe repair | 97 / 111 | 158 / 200 | 221 |
| G18 L2 labour | 724 / 796 | 925 / 1,136 | 966 |
| G18 L3 re-insulation | 35 / 45 | 98 / 109 | 107 |
| G18 L5 waste disposal | 21 / 27 | 33 / 43 | 57 |

The luna limits would also have accepted most of the fair bills we rejected (e.g. 518 on G17 L1, 858/966 on G18 L2, 107 on G18 L3).

## Pricing-rule candidates (games 2-18, 45 priced lines, mid proxy vs deployed)
| candidate | low / mid | overshoots | pen | verdict |
|---|---|---|---|---|
| deployed (luna, A_Q 0.30, B_Q 0.40, B_Q_LARGE 0.60, K_OTHER_BASE 0.70) | +62.7k / +98.9k | 6 | 3,254 | baseline |
| K_OTHER_BASE 1.0 (drop the 0.70 shrink) | +43.7k / +96.6k | 8 | 879 | worse |
| K_OTHER_BASE 0.85 | +55.4k / +101.9k | 6 | 1,884 | +2.9k mid (+3%), below the 5% bar; low proxy -7.3k |
| TV/speaker/receiver treated as devices | +56.2k / +96.7k | 7 | 2,964 | worse |
| B_Q (small lines) 0.50 | +62.7k / +98.9k | 6 | 3,254 | no effect (small-line guard dominates) |
| A_Q 0.40 | +33.7k / +91.0k | 6 | 3,116 | worse |
| K 0.85 + B_Q 0.50 | +55.4k / +101.9k | 6 | 1,830 | same as K 0.85 |

## Recommendation
- Keep the deployed config (luna + B_Q_LARGE 0.60). No pricing-rule change clears the switching bar.
- Do not switch models mid-tournament without backtesting the new model first: the cache only covers luna, so a model switch is an untested change to the price level of every line.
- Watch K_OTHER_BASE 0.85 (+3% mid, fewer penalties); re-test once there are 60+ priced lines.
- Gaps: tiny sample, proxy is lower-bound style, fraud-accept is unmeasurable from our own rows; replay shows 2 zero-line false positives (G17 L11, L12) that live zeroed.
