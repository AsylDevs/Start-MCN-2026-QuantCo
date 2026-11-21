# Start-MCN-2026-QuantCo

START Hack League Munich 2026: QuantCo "Claim to Fame" challenge.

## Context
- [docs/brief.md](docs/brief.md): the official challenge brief (rules, payoffs, setup, judging)
- [docs/presentation.md](docs/presentation.md): the QuantCo deep-dive deck, transcribed slide by slide

## Pipeline
`c2f.py` (venv: `.venv`, needs `TEAM_API_KEY`, `OPENAI_KEY`, `7z`). Case zips live in `cases/` (gitignored), `case_NNN.zip` = game NNN.
```
.venv/bin/python c2f.py game 0 --dry   # test run on game 0, nothing submitted
.venv/bin/python c2f.py run            # daemon: auto-plays every game within its first 55s
```
Each run logs to `runs/`.

## Strategy
One LLM call per case (policy + description + invoice text + images) returns per line: covered/related, `p_ok`, and p10/median/p90 of the fair gross total. We fit a lognormal (mixed with a point mass at 0 for uncovered/unrelated lines).
- **b = 1/3-quantile of t.** Accepting costs a; rejecting costs 1.5a if fair, 0 if inflated, so reject iff P(a ≤ t) < 2/3.
- **a = 0.30-quantile of t** (capped at b): a fair price is never penalised, an inflated one earns 0 if rejected. Tune with `C2F_A_Q`, `C2F_B_Q`.
- Uncovered/unrelated → a = b = 0.
Unverified against real thresholds; calibrate on the leaderboard.
