# Context: where we stand (21 Nov 2026, ~16:00 CET, after game 9)

Short brief for anyone (human or agent) joining now. DECISIONS.md and GAME_LOG.md stay the source of truth; this file only orients.

## Score
- Team **alpha**, rank **2**, net about **+17.6k** after 9 games. Rank 3 is about 3k behind us. Rank 1 is about 26k ahead.
- Our losing games: 7 (about -2.8k) and 8 (about -2.9k). Both lost on the **insurer side**: we accepted rival bills above the fair value t because our median overshot t.

## What is live
- One submitter: `c2f.py run` from `navneet-pipeline` (GCP VM hosting is in `deploy/`). **Only one bot may submit**; the standalone `asyl-bot` is NOT running (checked 16:00: no Python process on Asyl's PC).
- Settings (DECISIONS.md 14:41 and 14:52): `C2F_SPLIT=0` (single LLM call), `C2F_B_Q=0.40`, `C2F_A_Q=0.30`, `C2F_K_OTHER=0.7` (shrinks the belief on non-device lines), `C2F_DEVICE_RE=laptop|notebook`, model `gpt-5.6-luna`, 3 samples.

## Hard rule agreed 14:43 / 14:54
- **Only alpha's own transactions** are used for decisions (calibrate.py, backtest.py). Do not derive t bounds or rival prices from other teams' rows of the public Transactions tab. This is final: no cross-team data anywhere in the repo.

## What our own data says (calibrate.py, games 1-9)
- 22 priced lines, 11 overshoots (50 %), t below our median 11 times vs above 4 times, mean log-error -0.10, rms 0.33.
- Every invoice in games 1-9 is "flat rate" without prices, so every line is a pure LLM estimate. The systematic error is **too high**, not too low (except laptop lines).
- The K_OTHER 0.7 shrink addresses this; the risk left is device lines that are not laptops (TV/speaker overshot in games 1 and 9).

## Side branches (not merged, status)
| branch | what | status |
|---|---|---|
| `claim-to-fame-dashboard` | `web/` dashboard, live at https://c2f-alpha-dashboard.vercel.app | Reads public standings, matrix, performance and matchup; the unused transactions proxy was removed. |

## Next steps, in order
1. Cross-team Transactions data is not used at all (decided 21 Nov). Branches built on it were deleted and log notes that used it were redacted.
2. After each game: `calibrate.py`, then log in GAME_LOG.md / DECISIONS.md (CLAUDE.md hard rules).
3. Test a b-only shrink on own data (`backtest.py`) on top of K_OTHER 0.7: fraud accepted in games 7-9 is the biggest remaining loss.
4. One-page write-up + pitch (30 % of the score): method = LLM belief (p_ok, p10/median/p90) -> lognormal -> payoff-derived quantiles for a and b, plus calibration loop on own outcomes.
