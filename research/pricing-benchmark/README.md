# Role-specific pricing replay

The challenger keeps the current coverage decisions and uses the same frozen model outputs as the benchmark. It fits a charge rule and an acceptance-limit rule separately for each invoice line type on games 2–23, then freezes the choices for games 24–33. The candidates vary the price quantile, blend of the two prompts and price scale. To pick a rule, the search rewards estimated gains across scenarios and penalizes variation between them. Categories with fewer than four priced development lines retain the baseline. The final charge is capped at the acceptance limit.

| Existing evaluator scenario | Baseline, games 2–33 | Challenger | Ratio | Ratio on games 24–33 |
|---|---:|---:|---:|---:|
| Base | €60,494 | €124,993 | 2.07× | 3.64× |
| Narrow | €72,431 | €122,137 | 1.69× | 2.13× |
| Wide | €70,309 | €136,861 | 1.95× | 4.16× |

Nine additional scoring combinations estimate net payoff with analytic threshold probabilities, three assumptions about unobserved bills and fair thresholds, and three acceptance curves. The two falling curves also cap the over-threshold payout at 4× the sampled threshold where a bound exists. This is a stress case using the rule's minimum relative cap, which may be below the real cap. The full benchmark was 1.66–2.08× and the later slice was 2.18–5.00×. Some individual development slices fell below 1.5×. Dropping the largest positive game from the later slice leaves 2.12× or better in the existing evaluator. Game 31 contributed €8,014 of €33,749 in base-scenario improvement on that slice. A circular two-game block resample on the later slice gave a 10th-to-90th percentile base-scenario gain of about €27k–€41k, conditional on the evaluator assumptions.

The later games were excluded from fitting the rules. They were already part of prior project analysis, so this is a retrospective split. Many fair thresholds and rejected amounts remain censored. Simulated gains also depend on how rival acceptance moves with our price. Game 34 belongs outside this benchmark because the frozen incumbent artifact ends at game 33. Before considering a switch, save challenger and incumbent prices before outcomes for a fresh block and review results by case family. The benchmark does not call a model, fetch any case keys, or submit.

Run from the checkout with Python, NumPy, and requests available. Use a fresh archive and default C2F/OpenAI model environment so other experiments cannot modify the baseline or prompt fingerprints.

```sh
audit_dir=$(mktemp -d)
mkdir "$audit_dir/repo"
git archive 4da9d6c65fd503da765039c06f58d963ffc7fc81 | tar -x -C "$audit_dir/repo"
python3 research/pricing-benchmark/run.py \
  --repo "$audit_dir/repo" --rows "$audit_dir/alpha-rows" \
  --output "$audit_dir/challenger.json"
```

The command reads settled pages filtered to alpha, rejects rows that do not involve alpha, and keeps the cache in the supplied directory. Run with `--offline` to require cached rows and make no network calls. The exported JSON includes the chosen rules and the replay prices. Game 1 supplies only earlier opponent-rate history. The script checks nonnegative prices, the line cap, the charge-to-limit ordering and preservation of zero charges.

## Comparison using PR 17's evaluator

The replay below uses PR 17's scorer on the same frozen games, transactions and model outputs for every arm. The service candidate and hybrid reconstruct service fees from released invoices. The charge-only and limit-only columns are attribution checks that hold the other side fixed, so these synthetic pairs can differ from the live runner's charge-to-limit constraint.

| Games 2–33 | Incumbent | Charge only | Limit only | Combined challenger | PR 17 service only | Challenger + service |
|---|---:|---:|---:|---:|---:|---:|
| Base, flat acceptance | €60,494 | €105,673 | €79,814 | **€124,993** | €60,494 | €124,993 |
| Base, falling acceptance and cap | €51,647 | €91,246 | €70,967 | **€110,567** | €51,647 | €110,567 |
| Narrow, falling acceptance and cap | €63,453 | €95,005 | €75,654 | **€107,206** | €63,453 | €107,206 |
| Wide, falling acceptance and cap | €61,347 | €100,801 | €82,922 | **€122,376** | €61,347 | €122,376 |

The combined rule beats the frozen baseline by **1.69–2.14×** across all six PR 17 scenarios. On games 24–33 it reaches **2.13–6.60×**. The larger ratios reflect a small incumbent net in some scenarios. In the base stress scenario, €39.6k of the €58.9k improvement comes from issuer receipts and €19.3k from insurer savings. Repair and other work contribute €17.7k on the issuer side, diagnostics €11.6k and devices €6.5k. The largest insurer savings are devices (€9.8k), diagnostics (€5.4k), and labour (€2.6k). Materials lose about €0.9k combined. These are group-level estimates from the scorer and should guide shadow review rather than justify changing a rule after inspecting the holdout.

The original PR 17 service rule has no incremental simulated payoff in either combination in any of the six scenarios. On actual submissions through game 34, it changes two limits and crosses no bill, giving an exact €0 historical change. Game 34 is outside the common challenger sample. Keep PR 17's scorecard fix, stress evaluator and versioned pre-submit records. Use the combined challenger for the next prospective comparison. Keep service-v1 as its own shadow arm to measure how often it fires on fresh invoices.

After generating `challenger.json` above, run the comparison from the PR checkout. Add `--case-dir` to score service-v1 and the hybrid. This can point to extracted cases; the optional `C2F_CASES_DIR` points to the zip folder when using recorded keys. Omit the option to compare issuer and insurer arms without invoice files.

```sh
python3 research/pricing-benchmark/compare_pr17.py \
  --rows "$audit_dir/alpha-rows" --challenger "$audit_dir/challenger.json" \
  --case-dir /path/to/extracted
```
