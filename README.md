# Start-MCN-2026-QuantCo

START Hack League Munich 2026: QuantCo "Claim to Fame" challenge.

## Context (read these first)
- [docs/brief.md](docs/brief.md): the challenge brief from the START platform (rules, payoffs, judging)
- [docs/game_description.md](docs/game_description.md): QuantCo's official game description (authoritative; lists differences from the deck)
- [docs/evaluation_criteria.md](docs/evaluation_criteria.md): how we are scored (70% payoff, 30% method)
- [docs/presentation.md](docs/presentation.md): the deep-dive deck, transcribed
- [docs/quantco_intro_presentation.md](docs/quantco_intro_presentation.md): QuantCo's intro slides
- [docs/API_HANDBOOK.md](docs/API_HANDBOOK.md): API endpoints
- [docs/source/](docs/source/): the original PDFs

## Starter kit
[starter/](starter/) holds `starter_script.py`, `pixi.toml` and `pixi.lock` from QuantCo. Run with `pixi install` then `pixi run python starter_script.py`. Needs `TEAM_API_KEY` as an environment variable. Never commit keys.

## Cases
The 101 encrypted case zips are too big for git (~371 MB). See [cases/README.md](cases/README.md) for how to get them.

## Pipeline
`c2f.py` (venv: `.venv`, needs `TEAM_API_KEY` and `OPENAI_KEY`, put in a gitignored `.env`; and `7z`). Case zips live in `cases/`, `case_NNN.zip` = game NNN.
```
.venv/bin/python c2f.py game 0 --dry   # test run on game 0, nothing submitted
.venv/bin/python c2f.py run            # daemon: auto-plays every game within its first 55s
```
Each run logs to `runs/`.

## Strategy
Three parallel LLM samples per case (`C2F_SAMPLES`, merged: majority vote on flags, median of medians, widest p10/p90) from one prompt (policy + description + invoice text + images) returns per line: covered/related, `p_ok`, and p10/median/p90 of the fair gross total. We fit a lognormal (mixed with a point mass at 0 for uncovered/unrelated lines).
- **Deployed settings (kept in sync with `c2f.py` defaults):** model `claude-opus-5-5` (Anthropic API; `OPENAI_MODEL=gpt-5.6-luna` for luna), `C2F_RND=1` (ensemble below), `C2F_SPLIT=0` (single combined call), `C2F_B_Q=0.40`, `C2F_A_Q=0.30`, `C2F_A_MODE=quantile`, `C2F_K_OTHER=0.7`.
- **b = `C2F_B_Q` quantile of t** (0.40); on lines with median >= `C2F_LARGE_EUR` (150) it is the `C2F_B_Q_LARGE` quantile (0.60), because b was rejecting fair rival bills on big lines. Accepting costs a; rejecting costs 1.5a if fair, 0 if inflated.
- **a = `C2F_A_Q` quantile of t** (0.30), capped at b. `C2F_A_MODE=optimal` switches to argmax a·P(t >= a) (PR #2): it was tested and reverted because in games 1-2 the true t sat above our median, so shading only lost money. A_Q 0.20 was tried for game 16 and reverted (backtest did not replay the RND ensemble, so it was never validated on the deployed config).
- Uncovered/unrelated → a = b = 0.
Unverified against real thresholds; calibrate on the leaderboard.

## Teammates: extract the newest case
`KEYS.md` holds every case key we've fetched. After `git pull` and putting the zips in `cases/` (see [cases/README.md](cases/README.md)), run `./extract_latest.py` (or `./extract_latest.py N`). Needs `7z`. Output goes to `cases/extracted/`.

## Split pricing (policy-free pricing + limits in code)
`c2f.py` runs one classification call (policy, covered/related, sub-limits, payout factor) and several policy-free pricing calls in parallel, then applies shared sub-limits and payout reductions in code. This stops the pricing model anchoring on a policy cap. `C2F_SPLIT=0` falls back to the single combined call; `C2F_CLASS_MODEL` / `C2F_PRICE_MODEL` pick the models separately. Lines shaped by policy mechanics get a lower charge price (`C2F_MECH_A_SHRINK`, 0.85). `C2F_B_Q` default is now 0.5. Offline tests: `python3 -m pytest tests -q`.

## R&D pricing (`C2F_RND=1`, on by default)
`C2F_RND=1` runs two prompts in parallel (3 samples each): the base prompt (priced with `C2F_K_OTHER_BASE`, 0.7, as deployed) and an "itemise" prompt that makes the model write a `calc` build-up (hours x rate + materials, then VAT), charge one call-out per invoice, price device repairs at authorised-service rates and replacements at standard-grade retail. The submitted a and b are the geometric mean of the two per line; either prompt excluding a line zeroes it. `C2F_RND_MODE=itemise` uses the itemise prompt alone. Default off. Test next to the live daemon with `C2F_RND=1 .venv/bin/python c2f.py game N --dry`.

`backtest_ev.py` scores configs in expected EUR against what our own transactions prove about t (it reproduces our real leaderboard net exactly on our live submissions). `backtest.py`'s proxy cannot credit price-level changes, so use `backtest_ev.py --sens backtest/deployed.json backtest/last.json` to compare. Add `--by-type` for a breakdown by line type (device, labour, travel, disposal, diagnostics, materials, repair/other).

## Charge on every line (`C2F_CHARGE_ALL=1`, opt-in)
The issuer side cannot lose money: a rejected overcharge pays 0. With `C2F_CHARGE_ALL=1` the ensemble also runs one policy-free pricing call (`PRICE_PROMPT`) and charges `C2F_CHARGE_ALL_MULT` (0.7) x its market price on lines we classify as excluded; b stays 0, so we still reject such bills from others. Its value is unmeasured (we never charged on excluded lines), so measure it from our own transactions after a few games. It means deliberately billing for items we think are not covered: within the rules, but say so openly in the write-up. See `docs/research/gap-to-leaders.md`.

## Hosting
The runner runs on a Google Cloud VM. Setup, runbook, secrets handling and gotchas: [deploy/README.md](deploy/README.md).
