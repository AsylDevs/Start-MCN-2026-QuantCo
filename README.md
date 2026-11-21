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
- **Deployed settings (kept in sync with `c2f.py` defaults):** model `claude-opus-5-5` (Anthropic API; `OPENAI_MODEL=gpt-5.6-luna` for luna), `C2F_RND=1` (ensemble below), `C2F_SPLIT=0` (single combined call), `C2F_B_Q=0.40`, `C2F_A_Q=0.40`, `C2F_A_MODE=quantile`, `C2F_K_OTHER=0.7`.
- **b = `C2F_B_Q` quantile of t** (0.40); on lines with median >= `C2F_LARGE_EUR` (150) it is the `C2F_B_Q_LARGE` quantile (0.50), because b was rejecting fair rival bills on big lines. Accepting costs a; rejecting costs 1.5a if fair, 0 if inflated.
- **a = `C2F_A_Q` quantile of t** (0.40, was 0.30; see DECISIONS), capped at b. `C2F_A_MODE=optimal` switches to argmax a·P(t >= a) (PR #2): it was tested and reverted because in games 1-2 the true t sat above our median, so shading only lost money. A_Q 0.20 was tried for game 16 and reverted (backtest did not replay the RND ensemble, so it was never validated on the deployed config).
- Uncovered/unrelated → a = b = 0.
Unverified against real thresholds; calibrate on the leaderboard.

## Teammates: extract the newest case
`KEYS.md` holds every case key we've fetched. After `git pull` and putting the zips in `cases/` (see [cases/README.md](cases/README.md)), run `./extract_latest.py` (or `./extract_latest.py N`). Needs `7z`. Output goes to `cases/extracted/`.

## Split pricing (policy-free pricing + limits in code)
`c2f.py` runs one classification call (policy, covered/related, sub-limits, payout factor) and several policy-free pricing calls in parallel, then applies shared sub-limits and payout reductions in code. This stops the pricing model anchoring on a policy cap. `C2F_SPLIT=0` falls back to the single combined call; `C2F_CLASS_MODEL` / `C2F_PRICE_MODEL` pick the models separately. Lines shaped by policy mechanics get a lower charge price (`C2F_MECH_A_SHRINK`, 0.85). `C2F_B_Q` default is now 0.5. Offline tests: `python3 -m pytest tests -q`.

## R&D pricing (`C2F_RND=1`, on by default)
`C2F_RND=1` runs two prompts in parallel (3 samples each): the base prompt (priced with `C2F_K_OTHER_BASE`, 0.7, as deployed) and an "itemise" prompt that makes the model write a `calc` build-up (hours x rate + materials, then VAT), charge one call-out per invoice, price device repairs at authorised-service rates and replacements at standard-grade retail. The submitted a and b are the geometric mean of the two per line; either prompt excluding a line zeroes it. `C2F_RND_MODE=itemise` uses the itemise prompt alone. Default off. Test next to the live daemon with `C2F_RND=1 .venv/bin/python c2f.py game N --dry`.

`backtest_ev.py` scores configs in expected EUR against what our own transactions prove about t (it reproduces our real leaderboard net exactly on our live submissions). `backtest.py`'s proxy cannot credit price-level changes, so use `backtest_ev.py --sens backtest/deployed.json backtest/last.json` to compare.

## Price-level calibration (`C2F_CALIB=1`, on by default)
The LLM's price level drifts with prompt, model and case mix: we charged above t on 58% of priced lines in games 1-12 and on 11% in games 16-20, so every hand-tuned multiplier ended up a game late. `calib.py` closes the loop: after each game the daemon refits two factors from **our own transactions only**, and `play()` multiplies a by `k_a` and b by `k_b`.
- Model: log(t / x1) ~ N(mu, 0.6) per priced line, where x1 is what the pipeline submits uncalibrated. Each finished game gives bounds on t (our bill paid 1.5a: t >= a; rejected at 0: t < a; a rival bill we paid 1.5x on: t >= x). mu is the MAP estimate over the last 12 games, with a prior (sd 0.15) centred on "k = 1"; then a sits at P(t < a) = 0.30 and b at the payoff-optimal P(t < b) = 1/3.
- The reference x1 for past games is the replay of the current config (`backtest/deployed.json`, written by `switch.py`), used only when its `cfg` matches `c2f.run_cfg()` exactly, so a model or setting switch does not inherit the old config's bias. **After changing any setting, deploy with `switch.py`** (it refreshes the replay); otherwise calib falls back to live games of the same model and logs a warning. For games played after that replay, the reference is the live a / k_used of the same model (`k_a=`/`k_b=` in each GAME_LOG status line).
- State: `calib.json` (gitignored), refreshed in a background thread outside every game window; missing, unreadable or for another model means k = 1. `C2F_CALIB=0` disables; knobs `C2F_CALIB_SIGMA`, `_WINDOW`, `_PRIOR_SD`, `_PA`, `_PB`, `_KMIN`, `_KMAX`.
- `python calib.py backtest IN.json OUT.json` replays it without lookahead on a `backtest.py` output; score with `backtest_ev.py --sens`. Evidence: [docs/research/price-level-calibration.md](docs/research/price-level-calibration.md).

## Hosting
The runner runs on a Google Cloud VM. Setup, runbook, secrets handling and gotchas: [deploy/README.md](deploy/README.md).
