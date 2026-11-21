# Benchmarks and the offline gate

Everything here runs **offline** (no API key, no network, no LLM calls) against the real functions in `c2f.py`.
Run from the repo root: `pip install -r bench/requirements.txt`.

| Command | What it does | Time |
|---|---|---|
| `python -m pytest -q tests` | Unit tests for the pricing rules, the split pipeline (mocked LLM), restart logic, junk-input robustness | <1 s |
| `python bench/eval_gate.py` | **The merge gate** (exit 1 on failure): fuzz (300 malformed LLM outputs must never give NaN, negative values or a crash), pricing invariants (0 < a <= b <= median), simulator regression vs `gate_baseline.json`, invoice line counts vs fixtures | ~2 s |
| `python bench/probes.py` | Prints how the code behaves on known failure inputs (NaN median, null sample, 0-based index, restart state, 1e9 typo) | <1 s |
| `python bench/payoff_sim.py` | The payoff simulator: plays our (a, b) against opponent mixes. Writes `payoff_sim_output.txt` | ~75 s |

`.github/workflows/gate.yml` runs tests + gate on every PR. To make it block merges: GitHub repo settings, Branches, require the `gate` check on `main`.
If you change pricing rules **on purpose**, delete `bench/gate_baseline.json`, rerun the gate to write a new baseline, and explain why in the PR.

## What the simulator assumes (read before trusting numbers)
- Payoffs exactly as `docs/game_description.md`; it reproduces the official worked example (self-check at import).
- Opponent mixes (defaulters, honest-at-t, overchargers, noisy estimators, lenient accepters) are **our assumptions**, loosely matched to the leaderboard (about 42% defaulters in games 1-4, about 25% in game 5). Cap `c = max(4t, 50)`: the real floor is unknown.
- True t is lognormal around `bias x our median` with sigma 0.28. "bias" is the quantity we cannot observe.

## Findings from the 5-mix, 7-bias grid (net EUR per line at our median = 100, summed over 11 opponents)
1. **The accuracy of our median dominates everything.** With the old rule, mix of observed defaulters: 418 per line when the median is right, about 0 when t is 35% below our median, 442 when t is 30% above it. Rule choices move net by 1-5%; a 35% bias moves it by 100%.
2. **b: the new default (median, `C2F_B_Q=0.5`) is a small win on average, not a big one.** Mean net 323 vs 317 (observed-defaulter mix) and 152 vs 143 (G5-like); it is slightly worse when our median runs too high (bias <= 0.77). b between the 0.33 and 0.65 quantile is nearly flat; do not tune it further without real data.
3. **a: quantile 0.30, argmax and x0.8 of the median are within about 1-5% when calibrated.** argmax is the safer rule when the model tends to run high (worst case +96 vs -3 at bias 0.65), and worse when it runs low. Our real data says our medians were mostly low on plain covered lines (games 1-2), so the default stays q0.30.
4. **Coverage gate asymmetry:** zeroing a truly covered line costs about 928 per line; pricing a truly excluded line costs about 88 (accepted fraud on b). So `a` is priced when P(covered) >= 0.15 while b stays 0 below 2/3 (`C2F_A_GATE`).
5. **Sigma floor 0.25 binds almost always** (identical results for any reported sigma <= 0.25): a is effectively 0.85 x median, b 0.88 x median under the old b quantile.
6. **With no defaulters the game is roughly zero-sum for everyone and our net is about 0.** The income comes from defaulters and sloppy teams; their share was 25-42%.

## Fixtures
`fixtures/case_00N.json`: invoice text (no prices) and the true line count for cases 0-4, used to check `invoice_line_count`. Only 5 cases are verified; the other 96 are encrypted until their game starts, so add a fixture after each game (`n_lines` + text) to widen the check.

## Next benchmarks we cannot run yet (need an OpenAI key)
- **Bound-violation scoreboard**: for each decrypted past case, run the pricing model N times and count how often its p10..p90 misses the inferred bounds on t (from game results). Cheapest honest model comparison (about $1).
- Run-to-run spread of the median per model, latency and cost per round for `C2F_CLASS_MODEL` / `C2F_PRICE_MODEL` candidates.
