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

## Replaying the service-limit experiment

The runner records `service-v1` shadow limits in the final submission log and in
the existing pre-submit JSON under `runs/`. Only the incumbent charge and limit
are sent to the game. The candidate raises the insurer limit on a covered,
single flat-rate service from a Damage Assessment or Leak Detection contractor.
It tests EUR 240 for a two-hour expert assessment and EUR 400 for an indoor
leak-location package, deducting EUR 83 per technician hour and EUR 36 for a van
if separately billed on that invoice. Unknown scopes retain the live limit.
These are gross-price hypotheses from [the repo's reference prices](../docs/research/price-anchors.md).
The shadow does not establish that a fee is recoverable under a particular policy.

Use the following commands from the repository root:

```sh
python docs/research/results_through_game_30.py
python backtest_service.py --historical --from-game 1 --through 34
python backtest_service.py --from-game FIRST_RECORDED_GAME --through LAST_SETTLED_GAME
python backtest_ev.py --sens --through 32 --holdout 4 baseline.json challenger.json
```

The historical service replay uses the actual final limits, released invoices
and alpha's settled transactions. Supply `--case-dir DIR` containing extracted
`case_NNN/` folders, or put the zips in `C2F_CASES_DIR` with keys available in
the existing logs. Recorded mode needs no cases or model calls. It checks for
a version marker on the final submission. Both modes flag incomplete ranges.

The interval is the change in net payoff from increasing only the insurer limit.
A newly accepted fair bill saves its 50% rejection surcharge. A rejected bill
that paid zero conceals its face value. If it could fall between the two limits
and above the proven fair range, the worst case allows a payment up to the new
limit. Issuer receipts cancel. A zero interval means the candidate could not
have changed the outcome on the observed bills.

For issuer changes, `backtest_ev.py --sens` runs each threshold prior under both
the legacy flat-acceptance model and a stress scenario. The stress scenario keeps
actual issuer income at the original charge. For an inflated alternative above
the observed inflated charge (or the sampled fair threshold when unobserved), it
reduces acceptance in inverse proportion to the increase. It uses the observed
payment cap if identified, otherwise the greatest of 4× the sampled fair price,
the highest observed accepted transfer and an assumed EUR 50 absolute floor.
These assumptions bound a scenario, not the game's actual cap or a fitted demand
curve. A WINS verdict requires the full holdout, gains under all six scenarios
and a positive holdout delta after removing the best game in each scenario.

**Replay through game 34.** Across 34 reconstructed cases the service candidate
changed game 20 line 2 (EUR 381.13 → 400) and game 34 line 1 (EUR 181.12 → 240).
Both net intervals were exactly EUR 0. On game 34 line 2, subtracting 2.5 separate
technician hours and a van left EUR 156.50, below the incumbent EUR 165.22.
Both affected games were in the same aged-pipe case family. For prospective
validation, keep v1 fixed for the first eight settled games with shadow records.
If few independent cases trigger, report the count and extend the observation
window. The historical result gives no payoff rationale for deployment.

[Issuer and insurer pricing comparison](../research/pricing-benchmark/README.md#comparison-using-pr-17s-evaluator) uses this evaluator to compare the combined line-type challenger, its two sides separately, service-v1 and their combination.


## Paired prompt and line-type policy evaluation

Use `backtest_prompt.py` to cross cached itemised and base estimates from two
replays, and `backtest_role_shadow.py` to score the frozen line-type quotes on a
prospectively recorded block. The specialist base-prompt insurer limit is a
separate arm in `backtest_service.py --rule service-base-v1`. The research note
contains the commands, archive revisions, matched sample counts and promotion
criteria. [Paired payoff review](../docs/research/paired-prompt-payoff.md)

## Specialist pricing on settled leaderboard games

Run `python3 backtest_scoped.py score --through 38 --check` for the frozen 38-game cash benchmark and the 32-game paired Luna replay. Omit `--through 38` to include the subsequently settled game 39. The result includes the prior insurer-only control, a pooled floor, the specialist median and its combination with the frozen line-type rule. The research note also describes how to score the next block using the accepted final submissions. [Architecture, results and reproduction](../research/scoped-pricing/README.md)

## Hourly labor review

The runner records two insurer limits before submitting its final prices. `hourly-calculated-v1` uses the model’s allowed hours and net hourly rate. `hourly-billed-v1` substitutes invoice hours at that rate, retaining the model allocation for repeated worker descriptions within a contractor table. Both preserve the incumbent charge and record the existing limit as a lower bound. The new limits are shadow-only.

The invoice supplies each line’s ID, worker description and billed hours. The existing selected calculation supplies allowed hours, net rate and VAT. The evaluator accepts a simple hours-times-rate calculation with explicit 1.19 VAT and checks any printed subtotal or total within one cent. The final log retains the model’s explanation, arithmetic, repeated-line flag and any reason the verifier abstained. Other calculation formats, zero-price lines and detected policy restrictions keep the original limit. The text reflects the representative model explanation stored by the runner. It does not establish agreement among all model samples. Repeated descriptions flag possible overlap, and differently worded duplicates can escape detection.

Use the same scorer on past and future games. Historical mode requires the released invoices, the accepted final logs and alpha’s receipts. Use `--case-dir` for extracted invoices or set `C2F_CASES_DIR` for the released zip directory. For a prospective block omit `--historical` and give the first and last games carrying the new markers. Missing markers make the block incomplete.

```sh
python3 backtest_service.py --rule hourly-calculated-v1 --historical --from-game 1 --through 40
python3 backtest_service.py --rule hourly-billed-v1 --historical --from-game 1 --through 40
```

On games 1–40 the verifier recognized 21 hourly rows and reconstructed 16 calculations. The calculated-hours rule changed nine limits across eight games, with a settlement-compatible gain of −€3,080.90 to +€3,261.80. The billed-hours comparison changed ten limits across eight games, with a range of −€3,545.01 to +€3,261.80. Game 40 saved €2,431.39 at fixed opponent quotes. Game 21 exposed between €0 and €4,331.60 of additional cost. Game 39's two repeated nine-hour lines retained the model's hour allocation. Freeze the rules and report changed lines, missing arithmetic, gains by contractor type and results after removing the strongest game before considering live use.

## Hourly arithmetic by response and pricing role

The final runner retains each returned sample's full calculation, stated coverage and relatedness, reason, median and probability before reducing the samples to one line estimate. It parses allowed hours, net hourly rate and gross total from checkable calculations. The invoice supplies billed hours. Each hourly line’s final record keeps samples grouped by model arm, the provider models, the original quotes and the two candidate prices. Missing calculations and contrasting estimates remain visible. The accepted input archive also keeps the sample evidence for non-hourly lines.

For a fixed set of returned samples, the representative description and note come from the sample closest to the arm median, with deterministic ties. This can change which description a text-based pricing rule sees. Deadlines still determine which samples are available. The first-response submission still uses the first response. Existing historical caches can reproduce their original aggregates, but cannot reconstruct discarded samples.

The new versioned shadow takes the median of verified gross totals within each arm and then the median across arms that supplied verified arithmetic. This gives each contributing arm equal weight. A sample must affirm coverage and relatedness to vote. An explicit exclusion or a detected policy restriction in any response vetoes an increase. Missing sample archives, split-stage policy mechanics and zero incumbent prices also retain the reference. A returned arm without a usable formula remains visible and gets no vote. Missing providers do not disqualify a game. Issuer-only raises the charge to the anchor, insurer-only raises the limit, and combined applies both. Each comparison faces the same opponents and changes only its designated role. The live runner records these alternatives in shadow.

Use the first consecutive settled block bearing the new final marker. Include every zero-change round. Configure the cohort and any family labels before seeing the results. The command reports issuer receipts, insurer costs, compatible payoff deltas and average net payoff, with breakdowns for both providers present on every line, provider fallback and single-provider games. The JSON also includes each game and pricing-context group. A missing final, missing versioned record or incomplete settlement makes the block incomplete.

```sh
python3 backtest_hourly_roles.py --from-game "$first" --through "$last" --output /tmp/hourly-roles.json
```

Family sensitivity removes the entire family with the largest upper-bound gain separately for each candidate. By default the runner records the sorted set of contractor trades as a coarse family label when the invoice arrives. Supply `--family-map families.json` to use preassigned claim families instead. The JSON object must map every game ID in the block to a label.

**Historical baseline.** This command uses the earlier final's representative explanation. Its results measure the original role proposal. The per-response voting rule requires newly recorded evidence.

```sh
python3 backtest_hourly_roles.py --historical --from-game 1 --through 41 --case-dir "$extracted_cases" --output /tmp/hourly-history.json
```

| Historical payoff change at fixed rival quotes | Games 1–41 | Game 40 | All games except the plumbing-only family |
|---|---:|---:|---:|
| Issuer-only | −€877.80 to +€15,425.79 | +€3,399.34 to +€7,088.93 | −€4,277.14 to +€8,336.86 |
| Insurer-only | −€3,080.90 to +€3,261.80 | +€2,431.39 | −€5,512.30 to +€830.40 |
| Combined | −€3,958.70 to +€18,687.58 | +€5,830.73 to +€9,520.32 | −€9,789.44 to +€9,167.27 |

Alpha earned €5,444.09 across the 41 games. The cohort included 36 primary-only games, two with confirmed participation by both providers on every line, one confirmed provider fallback and two with incomplete provider attribution. Game 39’s fallback remains in the totals. Game 41 had both providers on all 18 lines and no historical hourly quote changes. The intervals describe uncertainty about rival bills and limits. Compare the new arms on fresh families before considering a live switch.
