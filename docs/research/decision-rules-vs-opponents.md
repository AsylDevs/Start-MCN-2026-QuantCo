# Decision rules (a, b) against the observed opponent pool

2026-11-21, after game 8. Research only: the live bot and its config are unchanged, and nothing was submitted.
Script: `docs/research/decision_rules_sim.py` (run `python3 -I decision_rules_sim.py <dir with tx_1..8.json>`, ~40 s).

## TL;DR

- **The rule is near a flat optimum. Estimation error caused the G7/G8 losses, not the quantile choice.** On 9 of 17 priced lines our a (0.74-0.89 x median) was above t. That puts the median of t/m near 0.8, so our median runs about 20% high on average.
- **Recommended rule: a = 0.77 x median and b = 0.90 x median, as fixed multiples that ignore the LLM sigma.** b equals the current q0.40 on average, so b stays where it is. a drops from ~0.82m to 0.77m.
- Expected gain: **+0.13m per line (about +65 EUR at the mean median of 497) if the transaction-only model holds, and +0.03m if the leaderboard's "55 accepted were fraud" is taken literally.** For scale, the current rule earns about 1.8m (~900 EUR) per line.
- Do not lower b, and do not set b below a. In-sample, b = 0.90-1.00m costs least under both readings of the data, because most incoming bills are fair and rejecting a fair bill costs 1.5x.
- The key uncertainty is **how far below our a was t on the overshoot lines**. If t sat just below a (world A), cutting a to ~0.75m would have saved most of G7/G8. If it sat far below, at 0.3-0.45m (world B, implied by the "55 wrong" stat), no a rule saves them. The two readings disagree on the sign of the in-sample gain: +4.3k in A and -2.1k in B over 17 lines.

## Data

- `lb/tx_1..8.json` (alpha's own transactions, 22-154 rows per game, all pages present), `perf_alpha.json` and `matrix.json`.
- Per-line m, p_ok, a and b for games 1-7 come from GAME_LOG.md on origin/navneet-pipeline. **G1-G4 ran A_Q 0.30 / B_Q 0.33. Only G5-G6 used 0.20 / 0.333**, so the "old" rule had just 2 lines of evidence.
- Game 8 is not logged. Our a comes from the accepted amounts (162.44, 52.6, 217.1, 175.2). m is backed out assuming an LLM sigma of 0.30 and p_ok 0.95 (m ≈ 1.21a). b is set to the largest incoming bill we accepted.
- The replayed net for "as submitted" reproduces the leaderboard exactly: 16,932 EUR, with income 49,695 and cost 32,763.

## Q1. Opponent behaviour (11 teams, 17 priced lines)

**Our bill at the reviewers.** When our a was fair (8 lines), an average of 4.4/11 reviewers accepted it. The other 6.6 paid 1.5a, so a fair line earns about 14.4a. When we overshot (9 lines), only **1.8/11 accepted** and paid anyway, so an overshoot earns about 1.8a, roughly 88% less.

| team | accepted our fair bill | accepted our overshoot | zero bills (priced lines) | their a / proven lower bound of t |
|---|---|---|---|---|
| 404 | 2/8 | 0/9 | 0/17 | 0.55-1.00 (bills right at t) |
| Asgardians | 0/8 | 0/9 | 12/17 | b = 0 type, rejects everything |
| CHOOMS | 4/8 | 3/9 | 8/17 | 0.62-0.98 |
| FDN | 5/8 | 2/9 | 1/17 | 0.02-1.00 |
| GemischtesHack | 0/8 | 1/9 | 11/17 | 0.42 |
| Humble Legends | 7/8 | 2/9 | 2/17 | 0.71-0.89 |
| Kiebler | 6/8 | **6/9** | 0/17 | 0.46-0.97 |
| Lumenauts | 2/8 | 0/9 | 10/17 | 0.60-1.00 |
| TRINNERS4WINNERS | 1/8 | 1/9 | 0/17 | 0.28-0.91 |
| chineseModels | 7/8 | 1/9 | 0/17 | 0.63-1.00 |
| vietgang | 1/8 | 0/9 | 11/17 | 0.32 (G8: 68 on every line) |

- **"Accept almost anything" is closer to 1-2 teams than 3.** Kiebler accepts most bills. CHOOMS, FDN and Humble accept now and then. Five teams never paid an overshoot.
- **Zero submitters have almost vanished.** Zero bills on priced lines fell from 45% in G1-G4 (50/110) to 27% in G5 and 3% in G6-G8 (2/66). As a result we now review about 10 non-zero bills per line instead of about 6, so b matters more than it did early on.
- **Opponent charges** (joint fit A): log(a_j/t) ~ N(-0.31, 0.59), so the median a_j is 0.73t and about 30% of bills are above t. On lines where t is proven, every observed opponent bill was at or below t, mostly at 0.55-1.0 of the bound. 404 bills right at t.
- **Opponent limits** (fit A): 48% behave like b = 0, and the rest have log(b_j/t) ~ N(-0.02, 0.46). The implied acceptance of our bill is 0.44, 0.34, 0.25, 0.17 and 0.09 at a/t = 0.6, 0.8, 1.0, 1.2 and 1.5.
- **Zero-priced lines (9):** opponents sent 57 non-zero bills, and all were rightly rejected at 0, with no 1.5a penalty. Our "not covered" calls have been right every time.

## Q2. Error model e = log(m/t)

- **Bounds only, censored MLE:** each line gives one bound near our a, i.e. near e ≈ +0.2: "t < a" on 9 lines and "t >= L" on 8. One threshold like that identifies a single quantile, not the spread. **The MLE of s runs off to 1.4-1.6, with a 95% profile set of s >= 0.4-1.0.** The one bound far from the threshold (G4L3 labour: t >= 2.6m) drives most of that. **The data does pin one quantile: P(t < 0.8m) ≈ 9/17 = 0.53 (95% CI 0.28-0.77)**, so the median of t/m is about 0.8 (mu ≈ +0.2). The earlier "rms 0.37, mean +0.05" used only the 8 lines where a bound crosses the median, which biases it.
- **Joint model:** this treats t as latent per line and fits it together with the opponents' charges and limits. Opponents' fair and rejected bills place t inside the bounds. **World A** (transactions only): mu = +0.115, s = 0.425. **World B** (A plus the leaderboard aggregate "55 accepted bills were wrong", fitted as an exact count convolution): mu = +0.41, s = 0.67.
- **Line type and size (world A, LR tests):**

  | split | mu by group | p |
  |---|---|---|
  | main vs ancillary (G1-7) | +0.07 / -0.06 | 0.32 |
  | main / ancillary / G8 lines | G8 = +0.45 | 0.19 |
  | m >= 300 vs < 300 | +0.03 / +0.17 | 0.52 |
  | G1-4 vs G5-8 | +0.01 / +0.27 | 0.23 |

  **There is no evidence for type- or size-specific rules.** If the late upward drift is real, it argues against raising a.
- **The LLM's own sigma (0.25-0.38, often at the 0.25 floor) is too narrow.** The calibrated s is 0.43 (A) or 0.67 (B). Because a quantile of the LLM interval inherits a miscalibrated spread, a fixed multiple of m is the more honest rule.

Per-line posterior of t/m (median), in A vs B, where the two worlds differ:

| line | G1L1 | G3L5 | G3L6 | G4L1 | G7L1 | G8L1 | G8L2 | G8L3 | G8L4 |
|---|---|---|---|---|---|---|---|---|---|
| A | 0.56 | 0.58 | 0.65 | 0.81 | 0.76 | 0.74 | 0.73 | 0.59 | 0.59 |
| B | 0.28 | 0.38 | 0.44 | 0.70 | 0.45 | 0.38 | 0.40 | 0.28 | 0.29 |

The fair lines agree in both worlds: G2 1.2-1.3, G3L4 0.84, G4L2 ~1.0, G4L3 2.75, G5 1.03 and G6 1.13. Expected accepted frauds come to 16.5 in A and 55 in B. In G7, A has 1.3 of the 9 accepted bills as fraud and B has 8.6.

**Which world?** On transactions alone, B's parameters fit 13.6 nats worse. A, in turn, makes the 55 count essentially impossible (67 nats). A's predicted net per line, 1.80m ≈ 895 EUR, also matches the realized 996 EUR better than B's 1.19m ≈ 590. One coincidence stands out: **55 is exactly the number of zero bills we accepted on priced lines, and 145 is exactly the non-zero bills we accepted plus the zero bills on zero lines.** The leaderboard may count "accepted a 0 on a covered line" as wrong. In that case the stat says nothing about t and A holds. Under the plain reading (wrong = a > t), B holds. A single public-leaderboard read would settle it: Asgardians (b = 0, so they accept only zero bills) should show reviewed_accepted_wrong = 0 under the plain reading. I did not make that call, because it reads another team's stats.

## Q3. EV of rules (11 opponents, per line, in units of m; 200k Monte Carlo draws, zero-bill share 3%)

| rule | a/m | b/m | A: issue | A: review | **A: net** | **B: net** | in-sample replay A | in-sample replay B |
|---|---|---|---|---|---|---|---|---|
| current q.30 / q.40 (a <= b) | 0.82 | 0.90 | 7.34 | -5.53 | **1.80** | **1.19** | 20,544 | 20,034 |
| G1-4 q.30 / q.33 | 0.82 | 0.85 | 7.34 | -5.52 | 1.81 | 1.29 | 19,813 | 19,273 |
| old q.20 / q.333 | 0.74 | 0.85 | 7.49 | -5.52 | 1.97 | 1.31 | 24,684 | 14,300 |
| argmax a*P(t>=a), LLM sigma / q.40 | 0.75 | 0.90 | 7.50 | -5.53 | 1.96 | 1.22 | 25,096 | 17,008 |
| calibrated: argmax(s) / q1/3(s) | 0.67 | 0.74 | 7.45 | -5.55 | 1.90 | 1.56 | - | - |
| **a = 0.77m / b = 0.90m (recommended)** | 0.77 | 0.90 | 7.47 | -5.53 | **1.94** | **1.22** | **24,823** | **17,906** |
| a = 0.75m / b = 0.80m | 0.75 | 0.80 | 7.50 | -5.53 | 1.97 | 1.40 | 22,974 | 14,781 |
| a = 0.80m / b = 0.70m (b < a) | 0.80 | 0.70 | 7.41 | -5.59 | 1.82 | 1.54 | - | - |
| EV-optimal for the world | 0.74 / 0.76 | 0.84 / 0.44 | | | 1.99 | 1.76 | 24,320 | 19,212 |

The replay columns give net EUR over the 17 priced lines, with "as submitted" at 16,932. The replay draws t, the opponents' limits (consistent with each team's actual accept/reject of our bill) and hidden opponent charges from the per-line joint posterior.

- **Issuer side.** EV is flat across a = 0.70-0.80m in both worlds, with the optimum at 0.74m in A and 0.76m in B. At the optimum P(t >= a) is only 0.67 (A), well short of the old "never overshoot" intuition, because the ~2 accepting teams soften an overshoot.
- **Reviewer side, model.** In A, EV is flat from b = 0.80 to 0.90m. Its optimum of 0.84m sits above the naive q1/3 of 0.74m because a high opponent bill is evidence of a high t. B's model wants b = 0.44m, but B assumes opponents err independently of us. That contradicts the fair lines, where every opponent bill was <= t.
- **Reviewer side, replay.** b = 0.90-1.00m has the lowest cost in both worlds:

  | b/m | 0.60 | 0.70 | 0.80 | 0.90 | 1.00 |
  |---|---|---|---|---|---|
  | A cost | -36.1k | -34.7k | -33.7k | **-31.7k** | -32.2k |
  | B cost | -32.5k | -32.8k | -33.7k | **-31.7k** | -32.1k |

  In B, a lower b saves up to 3.9k on G7-8 but costs about 4.7k in 1.5a penalties on G1-6. So keep b, never put b below a, and drop the `a = min(a, b)` cap (it is harmless while b > a).
- **Sensitivity of the recommended rule vs current (EV, units of m):**

  | scenario | gain |
  |---|---|
  | A | +0.14 |
  | s = 0.25 | +0.42 |
  | s = 0.60 | -0.01 |
  | mu = -0.15 (we run low) | **-0.23** |
  | mu = +0.30 | +0.30 |
  | opponents' a median 0.9t / 0.6t | +0.13 / +0.14 |
  | opponents' b +/- 0.3 | +0.06 / +0.19 |
  | B | +0.02 |

  The recommendation loses only if our median is unbiased-to-low. Laptop lines did come in at t/m 1.03-1.30, but the pooled 9/17 overshoot rate says the bias is high (mu ≈ +0.1 to +0.4).

## Q4. Could a rule have avoided G7/G8 without giving back G5/G6?

Replay net by period (EUR):

| rule | G1-4 | G5-6 | G7-8 |
|---|---|---|---|
| actual | 15.6k | 7.1k | -5.8k |
| current q.30/q.40, A / B | 15.2k / 14.9k | 10.5k / 10.3k | -5.2k / -5.2k |
| recommended 0.77/0.90, A / B | 15.6k / 13.8k | 9.4k / 9.3k | **-0.2k** / -5.2k |
| a = 0.70m, A | - | - | +3.9k (but G5-6 4.8k) |

- **Only partly, and only in world A.** In A, t for G7 was ~0.76m and for G8 L1-L2 ~0.74m, just under our 0.82-0.83m. a = 0.77m would have recovered ~5.0k on G7-8 and given back only ~1.1k of the counterfactual G5-6 gain. It would still be +2.3k above what G5-6 actually earned under q0.20.
- **In world B,** t on G7/G8 was 0.3-0.45m. No a in the range we would consider makes those bills fair, and only b <= 0.6m would cut the reviewing loss. That costs as much on the fair games.
- **No ex-ante signal separates G5/G6 from G7/G8.** I checked line type, size, LLM sigma and sample spread (G7 [650, 950, 950] vs G6 [550, 700, 900]). The difference is in the LLM error itself. **The lever with the most money is the median, not the rule:** a 20% high median costs far more than any quantile tweak recovers. G7: income 2.3k vs ~9k if a had been <= t.
- **G7 needs a correction.** Its 5,172 EUR of accepted bills was mostly unavoidable in A (1.3 of 9 were fraud), because rejecting a fair bill costs 1.5x. The G7 loss came from the issuer side.

## Recommendation and confidence

1. **a = 0.77 x median, as a fixed multiple of m that ignores the LLM sigma.** This is about A_Q 0.24 at sigma_L 0.30, but varies from 0.20 to 0.29 across sigma_L 0.25-0.38, so set it as a multiple, not a quantile. Confidence: moderate that 0.72-0.80 beats 0.82. It is positive in EV under both worlds and every sensitivity except "we run low". It is low on the size of the gain: +0.03 to +0.14m per line, and +4.3k / -2.1k in-sample.
2. **b = 0.90 x median, which is the current q0.40 on average. Keep it.** Confidence: moderate to high that b below ~0.85m hurts.
3. No type or size split until there is more evidence (p >= 0.19 on every split).
4. Before acting on B, resolve the "55 wrong" definition. If B is right, the bigger change is to the estimator (median ~0.6-0.7 of today's), not to the rule.

**Caveats:** 17 priced lines (8 fair, 9 overshoot, 5 of them in G7-8). G8 medians are inferred. The joint model assumes opponents' errors are independent of ours, and the G7/G8 pattern suggests a common-mode error. The cap c >= 4t is modelled without its unknown floor. Every gain above is within noise of zero at n = 17. Revisit at about 30 priced lines.
