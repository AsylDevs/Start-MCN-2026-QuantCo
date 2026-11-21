# Results through game 31: where the money went

Snapshot 2026-11-21 19:35 UTC, updated after game 31 (about 20:00 UTC). Data: alpha's own transactions (`/transactions?team=alpha`, games 1-31) and the public `/standings` totals. No other team's rows are used. The script is `docs/research/results_through_game_30.py`, and reruns are reproducible from `runs/tx/` (completed games are cached).

## Update after game 31

- **Game 31: +6,995, our best game since game 5.** We're still 5th, now on 28,770. The table reshuffled: 404 90,615 (-31.9k this game), TRINNERS 63,130, Kiebler 57,109, FDN 44,971. Humble Legends fell to 7th. Gaps: 4th 16.2k, 3rd 28.3k, 2nd 34.4k. 69 games are left.
- **One priced line (line 3) carried it, priced the healthy way.** Our a 2,257 was accepted by 5 of 11, and 6 rejected at 1.5a, so a <= t. Income was 31,599.
- **The b side was one notch low on this large line.**
  - We accepted rival bills of 1,440-2,566.
  - We rejected 4 fair bills at 2,687-2,900 (each paid 1.5x, so t >= 2,900).
  - The other 2 rejections were inflated bills, correctly rejected at 0.
  - b was about 2,570-2,690: roughly 1.15x a and at most 0.93x t.
  - Avoidable excess (one third of the 1.5x payouts): **5,614**.
- **Era E (games 29-31) so far:** +12.7k (+4.2k/game). Our bills accepted 42%, rejected at 1.5a 42%, rejected at 0 15%. Rival bills rejected 33%: below the 45% alarm, but the large-line b is where the remaining leak sits.
- **Candidate tested:** B_Q_LARGE 0.50 -> 0.60, its value before commit 82c9185. It failed the holdout check (see the next section), so the large-line b floor of about 1.25x a is the candidate now.

## Holdout check (PR #13 evaluator, after game 31)

`backtest_ev.py --sens` on games 2-31. The base is the current VM config: gpt-5.6-luna, K_OTHER_BASE 0.85, K_INSPECT 1.5, B_Q_LARGE 0.50, calibration off. Holdout = games 28-31, with opponent acceptance rates from the previous 10 games. Run by the GIT CHECKS session; logged in DECISIONS on navneet-pipeline.

Base: +71.3k (in-sample +60.3k, holdout +11.1k). Deltas vs base:

| change | in-sample (26 games), base / narrow / wide | holdout (4 games), base / narrow / wide | verdict |
|---|---|---|---|
| K_OTHER_BASE back to 0.7 | -5.6k / -2.7k / +2.1k | -5.0k / -4.7k / -5.1k | loses: **keep 0.85** |
| K_INSPECT back to 1.0 | -12.0k / -8.9k / -10.0k | 0 / 0 / 0 (no matching line in 28-31) | loses: **keep 1.5** |
| B_Q_LARGE 0.60 | -2.7k / -8.9k / -0.8k | +4.9k / +1.8k / +4.9k | holdout-only win, driven by game 31 line 3: **not for deploy** |

- The two changes merged without a holdout check (K 0.85, K_INSPECT 1.5) survive it.
- The game 31 large-line fix as a quantile change does not: it raises b on every large line, and in-sample that costs more fraud acceptance than it saves.
- **Next:**
  - test a large-line b floor (b >= 1.15 / 1.25 / 1.35 x a on lines with median >= 150) in the same evaluator, and check that it isn't a knife-edge win;
  - re-check B_Q_LARGE 0.60 after games 32-35;
  - deploy rule: WINS in-sample and on holdout, plus Navneet's yes.

## TL;DR (written after game 30)

- **Standing:** 5th on +21,775. Gaps: Humble Legends (4th) is 8.5k ahead, Kiebler (3rd) 11.0k, TRINNERS (2nd) 19.4k, 404 100.7k. 70 games are left.
- **The insurer side decided the score.** Games 1-15 made +21.6k. Games 16-28 made -5.5k, because we rejected 53-63% of the rival bills on our priced lines and paid 1.5x on most of them: 60k of the 92k we paid out in games 16-28 went on wrongly rejected bills.
- **The cause was under-pricing, not stinginess.** In those eras 65-72% of insurers accepted our own bills. That only happens when a is far below t. b was derived from the same low price estimate, so it was low too.
- **Two avoidable causes compounded it:**
  - the RND ensemble pulled medians down (from game 16);
  - the VM's calibration sat at its 0.80 floor in games 25-28, because its reference replay did not match the live config.
- **Game 29, the first priced game on the current VM config, looks healthy:** 41% of our bills accepted, 23% of rival bills rejected, +5.7k. That is one game and two lines, so it shows the pattern, not proof.

## By configuration era

| era | games | config | net | net/game | paid out | paid on wrongly rejected bills (1.5x) | share of paid |
|---|---|---|---|---|---|---|---|
| A | 1-15 | luna (4o in game 1), no RND, K 0.7 | +21,552 | +1,437 | 61,873 | 9,227 | 15% |
| B | 16-21 | luna + RND ensemble (laptop runner) | -3,922 | -654 | 58,399 | 41,434 | 71% |
| C | 22-24 | VM, gpt-6-luna, calib on few lines | -223 | -74 | 10,122 | 3,051 | 30% |
| D | 25-28 | VM, gpt-6-luna, calib stuck at 0.80 / 0.80 | -1,348 | -337 | 23,369 | 15,713 | 67% |
| E | 29-31 | VM, gpt-5.6-luna, calib off, K_OTHER_BASE 0.85, K_INSPECT 1.5 | +12,713 | +4,238 | 36,425 | 19,140 | 53% (16,842 of it on game 31's one line) |

"Paid on wrongly rejected bills" is the full 1.5x payout on rival bills we rejected that turned out fair. The avoidable excess over simply accepting them is one third of it, which is about 14k in era B alone.

## The two health signals

Both are measured on our priced lines only.

| era | our bills accepted | our bills rejected, paid 1.5a (a <= t) | our bills rejected at 0 (a > t) | rival bills we rejected |
|---|---|---|---|---|
| A | 32% | 27% | 41% | 23% |
| B | 69% | 23% | 8% | 53% |
| C | 65% | 4% | 31% | 53% |
| D | 72% | 11% | 17% | 63% |
| E (29-31) | 42% | 42% | 15% | 33% (n = 33) |

- **Reading:** when about 70% of insurers accept our bill, a is well below t. b sits on the same scale, so we also reject most fair rival bills. Era A was too high (41% of our bills above t), but cheap on the insurer side. Eras B-D were too low, which cost us on the insurer side. Era E is back near the balanced zone.
- **Proposed alarm, checked after every game from our own rows:**
  - our-bill acceptance above 60%, or rival-bill rejection above 45% on priced lines: price level too low;
  - our bills rejected at 0 above 40%: too high.
  - Two games in a row in the same direction is the trigger to look, not to auto-tune.

## Per game, games 16-31

| game | net | income | paid | paid on wrongly rejected bills | rival bills rejected at 1.5x | priced lines | note |
|---|---|---|---|---|---|---|---|
| 16 | -947 | 3,842 | 4,789 | 3,633 | 18 | 6 | RND ensemble starts |
| 17 | -437 | 7,349 | 7,786 | 5,909 | 17 | 4 | |
| 18 | +494 | 10,527 | 10,033 | 8,095 | 29 | 5 | |
| 19 | +673 | 5,199 | 4,526 | 2,290 | 4 | 2 | |
| 20 | -3,890 | 6,801 | 10,691 | 9,801 | 16 | 2 | ensemble pulled medians 350/560 to 202/286 |
| 21 | +185 | 20,759 | 20,574 | 11,706 | 57 | 17 | |
| 22 | -1,244 | 1,853 | 3,097 | 0 | 0 | 2 | first VM game |
| 23 | +103 | 1,644 | 1,541 | 1,088 | 10 | 5 | locksmith "Assembly costs": t >= 100 vs a 29 |
| 24 | +918 | 6,402 | 5,484 | 1,963 | 17 | 11 | same locksmith lines; line 10 zeroed but covered |
| 25 | -1,710 | 3,021 | 4,731 | 4,503 | 24 | 6 | calib 0.80 floor; installer hours t >= 279 vs a 155 |
| 26 | -646 | 948 | 1,594 | 1,057 | 9 | 3 | locksmith "Skilled worker hours": t >= 99 vs a 34 |
| 27 | +1,008 | 18,052 | 17,044 | 10,153 | 16 | 4 | line 2: t >= 494 vs a 319 |
| 28 | 0 | 0 | 0 | 0 | 0 | 0 | nothing priced |
| 29 | +5,718 | 17,538 | 11,820 | 2,298 | 1 | 2 | current config |
| 30 | 0 | 0 | 0 | 0 | 0 | 0 | all 10 lines zeroed; we rejected every rival bill at 0, no penalty |
| 31 | +6,995 | 31,599 | 24,604 | 16,842 | 4 | 1 | line 3: a <= t; b about 0.93x t, 4 fair bills rejected (5.6k avoidable) |

## Line types (games 16-30)

- **Labour lines** (locksmith assembly and skilled-worker hours, installer hours, service technician) are the largest single-line leak. They were 1.8-3.5x under t in games 23-27. Bicycle-shop hours in the same cases were above t, so a "labour" type rule does not separate them. This is the open problem.
- **Inspection, detection and assessment lines** were under t in games 12, 20 and 21. That is why K_INSPECT 1.5 is live. Its holdout re-run with the PR #13 evaluator is still pending. In games 22-26 it would have touched only one priced line (game 25, thermal imaging camera), and that line was already above t.
- **Coverage:** zeroing calls held up. The one coverage miss since game 16 is game 24 line 10 (945 paid), and the line was covered.

## Recommendations (ranked)

1. **Keep the current VM config (era E). Don't tune on one game.**
   - Re-run K_OTHER_BASE 0.7 vs 0.85 and K_INSPECT 1.0 vs 1.5 through the PR #13 holdout evaluator (now on main).
   - Revert either one that comes out "loses" or "likely overfit".
2. **Merge PR #14 (after removing its stray `.venv` file) before calibration is ever switched back on.**
   - With no matching reference, k must be 1. Games 25-28 cost about 15.7k in wrongly rejected bills, and the 0.80 floor is the most likely driver.
   - Re-enable only with `switch.py <runner model>` and a reference whose cfg equals the VM's run_cfg.
3. **Add the two health signals above to the post-game log**, as a GAME_LOG bullet written by `c2f.py` or the post-game routine. A drift like games 16-21 would then be visible after two games, not after six.
4. **Labour lines:** test A_Q 0.40 (a holdout-only candidate in PR #13) and a b-floor tied to our own past bounds for labour lines, on the holdout. Don't build a per-case lookup (fair-play decision, 2026-11-21).
5. **Large-line b (added after game 31):** B_Q_LARGE 0.60 failed the holdout check (loses in-sample). Test a large-line b floor of about 1.25x a instead; re-check 0.60 after games 32-35.
6. **Path to the podium (updated after game 31):** 4th (FDN) is now 16.2k ahead, 2nd (TRINNERS) 34.4k, with 69 games left. Era E's pace (+4.2k/game over 3 games) would cover 16.2k in about 4 games if rivals stood still, which they do not (FDN made +26.6k in game 31 alone); 3 games is far too few to plan on.
7. **Path to the podium (as of game 30):** 4th needs +8.5k over 70 games (about +120/game above Humble's pace); 2nd needs +19.4k. Era A's +1.4k/game would get there if the price level stays balanced, so protecting that balance matters more than any new feature.

## Limits

- Era E is 2 priced games (29 and 31), each dominated by one or two lines.
- The "wrongly rejected" amounts are the full 1.5x payouts; the avoidable part is one third.
- Bounds on t are mostly one-sided, which is why the analysis uses acceptance shares rather than point estimates of t.
- Standings are public totals. No other team's transactions were read.
