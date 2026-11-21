# Claim to Fame: where we stand and what we are lacking

**Date:** 2026-11-21, data as of about 13:35 UTC (three finished games, game 4 starts 13:40 UTC).
**Type:** technical / self-assessment. **Depth:** standard, inline (no sub-agent fan-out, no web search).
**Assumptions:** the question is about our own pipeline (`c2f.py`), our own results and the rules, not about the wider market. Sources are the repo (logs, code, docs), the decrypted cases 2 and 3 (keys in `KEYS.md`), and the public leaderboard feeds that the leaderboard page itself calls (`/leaderboard/api/matrix`, `/performance`, `/transactions`). I read only alpha's own transactions and the standings, and did not look at other teams' submissions.
**Zip files:** all 103 case zips are in `cases/`, but they are encrypted. A key is issued only after a game starts, so we can open games 0 to 3 and nothing later. That limits offline backtesting to roughly 12 lines.

## Where we stand

After three games we are second with +12,406, behind 404 at +15,609 and ahead of TRINNERS4WINNERS at +10,657 (leaderboard matrix, accessed 2026-11-21, Primary). Our per-game nets were +2,182, +6,792 and +3,432. 404's were +11,137, +207 and +4,265, and FDN's were −8,022, +13,296 and +1,662, so the leaders are far more volatile than we are. Four teams (Asgardians, GemischtesHack, Lumenauts, vietgang) have identical results in every game, −2,023, −9,619 and −3,057. That is what a team that submits nothing looks like (a = b = 0). They owe 1.5a on every fair charge and pay nothing otherwise. They cannot hurt us, and they hand every fair charge of ours a guaranteed 1.5a from four counterparties.

Our performance summary is income 23,182 and costs 10,776 over 12 lines. As reviewer we accepted 95 of 132 bills (88 correctly, 7 fraudulent) and rejected 37 (33 correctly, 4 wrongly with a penalty).

## What the transactions show, line by line

Every transaction reveals the relation between a bill and t. A rejection that moves 1.5a means a ≤ t, and a rejection that moves nothing means a > t. Because our b is 0 on excluded lines, we reject every positive bill there, so those rejections are informative too.

| Line | Our median | Our a / b | What the platform shows | Verdict |
|---|---|---|---|---|
| G1 L1 electronics | 2,500 (gpt-4o) | 2,215 / 2,257 | 9 of 11 rejected at 0, so t < 2,215; two teams accepted the inflated bill | overshot; the 4,430 income was a windfall |
| G1 L2 call-out | 0 | 0 / 0 | all five positive bills against us were fraud | correct |
| G2 L1 screen | 700 | 622 / 634 | 7 of 11 rejected at 1.5a; a rival's 808 bill was fair, so t ≥ 808 | undershot by at least 15% |
| G2 L2 housing | 320 | 259 / 268 | rival 342 was fair, so t ≥ 342 | undershot by at least 7% |
| G2 L3 scuff | 0 | 0 / 0 | all positive bills fraud | correct |
| G2 L4 diagnostic | 75 | 59.8 / 62 | a ≤ t (5 wrongful rejections) | fine |
| G3 L1 to L3 glazing | 0 | 0 / 0 | all positive bills fraud | correct |
| G3 L4 door frame | 416.5 | 328.5 / 341.4 | 11 of 11 rejected at 1.5a, so t ≥ 328.5 | best line, 5,420 |
| G3 L5 shelf | 250 | 188 / 197 | 11 of 11 rejected at 0, so t < 188 | overshot by at least 25% |
| G3 L6 vehicle costs | 71.4 | 56.06 / 58.2 | 11 of 11 rejected at 0, so t < 56.06 | overshot by at least 21% |

Two corrections to our own records follow from this table. First, game 3 had **six** lines. The note in `GAME_LOG.md` that line 6 had "no transactions" came from missing page 2 of the feed, and line 6 was in fact a fraud-zone bill. Second, the note that the t-versus-median relationship was one-sided (decision of 2026-11-21, "revert a-rule default to quantile") rested on games 1 and 2 only. With game 3 included, t was above our median on two lines (G2 L1 and L2), below it on three (G1 L1, G3 L5 and L6) and inconclusive on two. There is no systematic bias in either direction, just an error of about ±25 to 30% per line.

## Key findings

**1. Coverage is our strength, price level is our weakness.** All five lines we zeroed (G1 L2, G2 L3, G3 L1 to L3) were consistent with t = 0. Every other team's positive bill on them was rejected at 0. Coverage reasoning with the policy text is working. The misses are all on the price level of covered lines.

**2. 81% of our income came from the four lines where a ≤ t, and all the rest was luck.** Those four lines (G2 L1, L2, L4 and G3 L4) produced 18,751 of the 23,182 income. The other 4,430 came from two teams accepting our overpriced game 1 bill. Without that windfall game 1 would have been about −2,250 instead of +2,182. The three overshoot lines (G1 L1, G3 L5, G3 L6) earned nothing from any team that rejected, which was every careful team. Because a ≤ t pays at least a from every counterparty and 1.5a from every rejecter (four of them are the do-nothing teams), while a > t pays 0 from every rejecter, one overshoot costs a whole line.

**3. Game 2 was a single correlated pricing error that hit both roles.** The case description contains numeric anchors that our prompt does not tell the model to use: the laptop was bought with a EUR 1,500 bonus "used up apart from about a hundred euros", and the repairs "came to nearly what he had paid", most of it for the display. That puts the two repair lines near 1,300 to 1,400 combined, while our medians summed to 1,020 (700 and 320) and the platform shows t ≥ 808 and 342 (sum ≥ 1,150). Because a and b both hang off the same median, b was also too low. All four of our penalties came from this game (rivals' fair bills of 808, 663, 342 and 322 sat above our b of 634 or 268), costing about 1,070 in extra 1.5× payments. On the charging side, a = 808 on line 1 instead of 622 would have earned at least about 1,500 more, even if every rival's acceptance behaviour were held fixed. These are counterfactuals from lower bounds, so treat them as order-of-magnitude.

**4. The a-rule debate (quantile 0.30 versus the optimal rule from PR #2) is second order.** At the sigma values we actually use (0.2 to 0.55), both rules land at about 0.75 to 0.89 times the median (`docs/research/policy-engine-rules.md` section 4 gives 0.775 for sigma 0.5, and our own G3 numbers were 0.75 to 0.79). Our observed errors are about ±25 to 30%, which a rule choice cannot fix. Shrinking the error (finding 3) is worth more than the a-rule.

**5. We have no automated feedback loop.** Every calibration insight so far came from reading the leaderboard by hand after the fact, and that process produced a wrong note (finding above). Nothing converts the platform's per-line signal (a lower bound or upper bound on t) into a bias or sigma estimate that feeds the next game. This is also the best answer to the jury's "evidence for your choices" criterion.

**6. The submission path has a single point of failure.** In `run_daemon`, the game id is added to `done` before `play()` runs. If the LLM calls fail or time out (40 s limit, `max_retries=0`), the exception is logged and nothing is submitted. That leaves a = b = 0 on every line, which costs 1.5a to each of 11 counterparties for every fair bill and wipes out an entire round. There is no fast first submission and no fallback. The policy research doc lists this as recommendation 4, and it is not implemented. The Mac running the daemon is also a single machine, and I did not confirm that it is prevented from sleeping.

## Recommendations, ranked by expected impact per effort

1. **Make submission fail-safe (about 30 minutes, protects every game).** Submit a first answer from one fast LLM call within about 15 s, then overwrite with the 3-sample result if it finishes before about 50 s (later submissions overwrite earlier ones, per the API handbook). Do not mark a game done until a submission succeeded, and retry on exception. Run the daemon under `caffeinate`. This directly serves the "reliability and automation" criterion.
2. **Make the prompt use anchors, and price before capping (about 1 hour).** Tell the model to pull every number from `description.txt` (purchase price, bonus, "nearly what he paid") and make the line totals reconcile with them. Ask it for the market price ignoring sub-limits, and apply `min(price, sub-limit)` and any halving in code, as `docs/research/policy-engine-rules.md` section 6 recommends. Test with `C2F_EFFORT=medium` on cases 1 to 3. Latency is 8 to 21 s against a 60 s window, so there is headroom, but I have no evidence yet that more reasoning improves calibration, so measure before adopting it.
3. **Automate the post-game calibration (1 to 2 hours, compounding).** After each game, fetch alpha's transactions, derive [lower, upper] bounds on t per line, store them with our logged belief (median, p10, p90), and report log-error statistics. Use them to set a sigma floor and a global bias factor with shrinkage. After about 10 games this is enough to retune, and each finished game also adds to the offline backtest set. This replaces the manual notes, which have already proven error-prone.
4. **Set a sigma floor now.** `t_quantile` uses `max(..., 0.05)`, so a tight three-sample spread can put a at about 0.97 times the median. Three samples from the same model are highly correlated (G3 L4 medians 357, 416, 430). Our observed misses suggest a floor of about 0.25 to 0.3 until calibration data says otherwise. This is a hypothesis from only seven informative lines.
5. **Fix the records (10 minutes, a hard rule).** Add the game 3 correction to `GAME_LOG.md` (done below, not committed) and keep logging the lower and upper bounds per line.
6. **Prepare the write-up around evidence.** The honest story is strong: coverage works, price level is the weakness, and we measured it from platform feedback. State the limits openly: 12 lines of evidence, and a windfall in game 1.

## Risks and uncertainties

- **Small sample.** Seven lines have informative bounds on t, and the sigma floor and bias conclusions could change with the next three games. Treat every figure above as provisional.
- **Counterfactuals assume other teams behave as before.** Opponents adapt (FDN went from −8,022 to +13,296), and the four idle teams could start submitting, which would shrink the guaranteed 1.5a income.
- **Bounds are one-sided.** We know t ≥ 808 on one line and t < 188 on another, never t itself. The ranges that fit both bounds are wide.
- **Gap.** I could not determine how the secret cap c and its absolute floor behave. The two teams that accepted our 2,215 bill in game 1 prove it is possible to profit from overcharging, but that is unobservable in advance and outside the honest approach we describe to the jury, so I do not recommend it.
- **Fair play.** I used only alpha's own transactions and the public standings. Reading other teams' per-line behaviour from the leaderboard would be a grey area, and I did not do it.

## Next steps

Implement recommendations 1 and 2 before the next few games, build the calibration script (3) next, and revisit the sigma floor and a-rule once ten games of bounds exist. The decision that remains for the team is whether to try medium reasoning effort and the anchor prompt on games 1 to 3 offline before using them live.
