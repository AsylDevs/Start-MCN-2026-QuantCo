# Charge multiplier after game 22 (alpha-only data)

**Question.** Games 16-22 netted about -5.2k while two teams near us gained. Where does the money go, and is there a pricing-rule change that holds up on our own data?

**Where the money went (own transactions, games 16-21).**
- As insurer we rejected 141 bills that turned out fair and paid 1.5x on each: 41.4k in penalties.
- As issuer, our charge sat below the proven fair value on most priced lines (calibrate.py: t above median 32 times, below 25; mean log-error +0.18).
- Game 22 is the exception: both charges were above t, so the loss came from the estimate, not the rule.

**Two candidate fixes, tested with backtest_ev.py.**

| change | games 1-21, narrow / base / wide prior | games 16-21 | robust? |
|---|---|---|---|
| a x1.15 (capped at b) | +5.9k / +10.3k / +12.3k | +7.1k to +7.3k | yes, positive on every prior and in every game 16-21 |
| b x1.2 (default scorer) | +7.3k on all priors | +5.7k | no |
| b x1.2 (`--unk-worst`) | -17.6k | -2.8k | flips sign |

Theory supports the asymmetry. For one incoming bill x, accepting costs x; rejecting costs 1.5x if x is fair, else 0. So we should accept exactly when P(t >= x) > 2/3, which puts b at the 1/3 quantile of our belief about t. The live B_Q 0.40 / 0.50 is already at or above that. The penalties come from beliefs that sit too low, and the cleaner lever for that is the price estimate. On the charge side there is no penalty for being fair, only for being over t, so a small upward shift pays whenever our belief runs low. That is what the data shows.

**Decision.** Ship `C2F_A_FINAL_MULT=1.15`. Leave b alone. Re-run `backtest_ev.py --sens --a-mult` after each game; if the last-6-games column turns negative, set the multiplier back to 1.0.
