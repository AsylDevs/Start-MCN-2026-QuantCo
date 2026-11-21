# Specialist pricing and leaderboard payoff

On games 1–38, alpha earned **€400.31 per game**. Using the current invoice’s base-prompt median to price five payable specialist services would have produced **€867.68–€1,113.78 per game**, or **2.17–2.78×** the submitted policy’s net. This holds the other teams’ quotes fixed. The lower estimate still gives **1.69×** after removing the largest gain, game 27. The next decision is whether the rule earns money on new specialist work under the Gemini–Luna runner. [Official payoffs](../../docs/game_description.md#payoffs) · [Alpha standings](https://c2f.public.quantco.cloud/leaderboard/api/standings)

## What caused the loss

The itemised prompt prices some inspections as a few hours of ordinary labour. Combining that answer with the independent base estimate can pull down both the invoice alpha issues and the amount it will pay. A low charge gives away revenue on every fair match. A low limit costs an extra 50% whenever alpha rejects a fair bill. Game 34 illustrates both effects. Alpha submitted €158.03/€181.12 for damage assessment, while the same draw’s base estimate was €303.45. Alpha’s own settlements established that at least €510.60 was fair. The candidate could have been priced before the game settled. [Game 34 analysis](../../docs/research/leaderboard-audit-game-34.md)

Global retuning showed a different pattern. In an exploratory search we varied the price source and scale by line type, size and prompt disagreement. Fits through game 11 were scored on 12–17 and fits through 17 on 18–23. Across 15 model-selection settings, the best gained about €163 in total on those two blocks despite development gains in the tens of thousands. We kept the existing global quantiles. The evidence points to a specific pricing error, sensitivity to model draws and repeated reuse of the same games for selection. It does not establish that the underlying model weights are overfitted. [Earlier paired-prompt experiment](../../docs/research/paired-prompt-payoff.md) · [Blum and Hardt on adaptive leaderboard reuse](https://proceedings.mlr.press/v37/blum15.html)

## Pricing and evaluation architecture

```mermaid
flowchart LR
    D[Current invoice and policy] --> S[Eligible service and schedule limit]
    M[Named model outputs] --> I[Incumbent quotes]
    M --> B[Primary base quote and median]
    B --> P[Specialist median rule]
    I --> P
    S --> P
    P --> L[Record incumbent and candidate]
    I --> L
    M --> R[Frozen line-type rule]
    R --> C[Line-type plus specialist shadow]
    P --> C
    C --> L
    L --> F[Submit selected final quote]
    F --> A[Archive inputs after acceptance]
    A --> E[Paired replay]
    T[Alpha's settled receipts] --> E
    L --> E
```

1. **Identify the work from the invoice.** The existing service parser accepts a single flat-rate assessment or leak-detection package on its contractor invoice. It accounts for separately listed technician time and travel when recognising a package. Mixed repair, rental or equipment invoices fall outside the rule. Both incumbent prices and both base-arm quotes must be positive. [Invoice parser](../../service_shadow.py)
2. **Price each role using evidence from this case.** For each eligible line, raise each incumbent quote to the greater of its corresponding base-arm quote and the base median, subject to the explicit service ceiling and the global line cap. The median is the existing bias-adjusted gross line total. For a per-event service allowance, reserve the larger price on each separately billed sibling. Ambiguous monetary clauses, missing sibling prices and multiple contractors sharing the same scheduled service suppress the increase. With Gemini–Luna, the source is the named primary base arm `lu_b`. A missing arm leaves the incumbent in place. The live rule reads only the current case. The runner also evaluates the same correction on top of PR #19’s frozen line-type policy. [Specialist rule](../../scoped_pricing.py) · [Runner integration](../../c2f.py)
3. **Make the next comparison reproducible.** The accepted final submission records the incumbent, both candidate quotes and how many lines got responses from each provider. A digest binds it to the exact aggregated model responses stored on the runner. The cache identifies the provider mode, Gemini model, thinking budget and prompts. Previously Gemini–Luna could replay cached Luna-only estimates. The shared cache now validates provider coverage and writes atomically. Raw model responses stay in the ignored `runs/model-inputs/` directory. [Cache and archive](../../backtest.py)
4. **Score what the leaderboard pays.** The cash replay uses the official rules and all 11 incoming and 11 outgoing receipts on each line. It computes settlement-compatible changes in both roles while allowing for hidden acceptance limits, censored prices and payment caps. The second replay runs each policy on identical cached estimates under the existing six scoring assumptions. Keeping both reports exposes gains that depend on the simulator. [Payoff bounds](../../payoff_bounds.py) · [Benchmark](../../backtest_scoped.py)

## What each change bought

**Settled games 1–38, 277 lines including every zero and every game with no eligible work.** The interval spans compatible counterfactual payoffs. Its width comes from hidden rival limits. It is a conservative bound under fixed quotes, with no sampling-confidence interpretation.

| Quote policy | Net euros per game | Total gain over alpha |
|---|---:|---:|
| Actual final submissions | 400.31 | — |
| PR #19 specialist base limit, insurer only | 496.95 | 3,672.13 exactly |
| Use the base charge and limit on eligible lines | 710.11–913.23 | 11,772.56–19,490.84 |
| Add a floor pooled across earlier games by trade | 831.33–1,068.66 | 16,378.73–25,397.36 |
| **Use the current base median for both roles** | **867.68–1,113.78** | **17,760.07–27,112.02** |

The median rule adds **€14,087.94–€23,439.89** of issuer receipts and saves **€3,672.13** as insurer. The lower net is **1.75×** the prior insurer-only candidate. The pooled experiment gave each previous game one observation per trade, required at least two earlier games and shrank their median toward the current base quotes. Only game 34 had sufficient earlier support. The stateless median earned more with fewer assumptions.

| Games where the quote changed | Changed lines | Settlement-compatible gain |
|---|---:|---:|
| 20, aged-pipe assessment and leak detection | 2 | €6,441.51–€9,611.81 |
| 27, a different leak-detection package | 1 | €8,009.95–€11,409.96 |
| 34, aged-pipe assessment and leak detection | 2 | €3,308.60–€6,090.25 |

Removing game 27 leaves at least **€9,750.12** extra. Removing the entire aged-pipe family (games 20 and 34) leaves at least **€8,009.95**, or **1.28×** the remaining actual net. Those two families supplied all of the gain. Games 35–38 had no eligible work. The first two live Gemini–Luna games, 37 and 38, therefore supply zero incremental evidence about specialist prices. The overall multiple also depends on a modest positive net denominator. Report euros and changed lines alongside it.

**Fixed Luna replay.** The archive covers games 2–33 and 240 lines. These model draws differ from the ones used for the historical submissions. Each column below averages net euros per game equally across three hidden-price priors and two issuer-acceptance settings. All policies see the same lines and draws.

| Policy | Games 2–33 | Later games 24–33 |
|---|---:|---:|
| Incumbent | €1,977.50 | €1,239.03 |
| Specialist median alone | €2,357.43 | €1,601.36 |
| PR #19 line-type shadow | €3,771.78 | €4,253.22 |
| **Line-type shadow plus specialist median** | **€3,907.51** | **€4,253.22** |

The combined policy scores **1.98×** the incumbent on all games, **1.74–2.23×** in individual scenarios and **3.43×** on the later games. The specialist change adds **3.6%** to the existing line-type policy overall and **€0** on the later block. The existing policy already covered the relevant price there. In the repository’s separate legacy proxy, the standalone median adds €9,105 on a €208,740 baseline with the same 28 overshoots. That 4.4% change falls below its 5% switch threshold. The 1.5× target is met for historical cash and for the combined policy against the incumbent fixed-draw payoff benchmark. Beating the previous broad challenger by 1.5× would require additional evidence or another algorithm.

## First game after the rule was frozen

Game 39 settled after the 38-game benchmark was frozen. Its 15 lines were painting and building services. The released invoice has **zero eligible specialist packages**, so the candidate’s incremental payoff is exactly **€0**. Alpha lost **€7,076.73**. Including the game gives €208.59 actual versus €663.98–€903.77 counterfactual per game across 39 games. The wider multiple comes entirely from the lower baseline. The frozen comparison above is the appropriate measure for this decision. [Alpha’s game 39 receipts](https://c2f.public.quantco.cloud/leaderboard/api/transactions?game_id=39&team=alpha)

The two nine-hour service-technician lines explain **€6,019.89** of that loss. The final model calculations reduced the two nine-hour lines to three hours and two hours. The logged insurer limits were €344.62 and €179.39. Alpha wrongfully rejected eight fair bills on each, paying **€3,994.23** in rejection surcharges across the two lines. An invoice-quantity check for hourly services is the next algorithm to test. Record hours, implied gross hourly rate and the candidate insurer limit before seeing outcomes. Evaluate it separately on earlier and future hourly invoices, including games where alpha accepted an inflated bill. The specialist rule and its 38-game fixture were frozen before this result.

All ten positive final quotes in game 39 list Luna’s itemised and base arms only. Gemini was enabled. The five excluded rows omit arm names in the old log, and the cause of the missing responses is unknown. The new runner writes line counts for Gemini, the primary provider and both together, including excluded lines. Track those counts and final-submit latency alongside payoff. [Accepted game 39 submission](../../GAME_LOG.md#game-39---2026-11-21-212722-utc)

The live super-ensemble quantiles also changed between games 38 and 39. Scored separately against each successful submission, the previously recorded broad shadow would have lost €625.44–€6,474.88 in game 38. In game 39 its payoff change ranges from −€3,509.18 to +€258.14. That deployed shadow used the first available model arm as both inputs to its fitted rule. This PR reads the named primary itemised and base estimates separately. The historical logs lack those full estimates, so the corrected broad policy still needs a prospective test. Reproduce the two intervals with `backtest_role_shadow.py --from-game 38 --through 38` and the corresponding single-game command for 39.

## Decision for the next games

Merge the evaluator and collect shadow quotes with the current Gemini–Luna settings. Use the first eight consecutive settled games carrying the new marker. Record eligible lines, net euros in each role, best-game and family exclusions, inflated bills admitted and final submission success. Extend the block if it contains fewer than two specialist families. The full version is ready for an opt-in trial via `C2F_SPECIALIST_MEDIAN=1`. By default the fast and final paths submit the incumbent. The opt-in selects the specialist rule on the final submission only. The broad line-type policy stays in shadow. [Existing promotion criteria](../../docs/research/paired-prompt-payoff.md#promotion-decision-for-the-next-rounds)

Advance the narrow policy if the fresh lower-bound gain stays positive without its best game and both families contribute. Keep the broad policy in shadow until the mixed-provider inputs support a paired comparison. If the issuer bounds still include material losses, a preassigned limited live trial can resolve what the receipts leave unknown.

## Reproduce

The first check reproduces the decision on games 1–38. The second includes game 39. Both run offline with the committed alpha-only receipt snapshot and Luna cache. The JSON output includes per-game intervals, all scenario scores and the full/later summaries.

```sh
python3 backtest_scoped.py score --through 38 --check --output /tmp/specialist-payoff.json
python3 backtest_scoped.py score --check --output /tmp/specialist-through-39.json
python3 -m pytest -q tests
python3 bench/eval_gate.py
```

To evaluate another settled block with the runner’s logs, assign its actual first and last game IDs to `first` and `last`. Export the accepted draws on the machine that archived them. Capturing a new offline fixture also requires the released cases and alpha’s transactions.

```sh
python3 backtest_scoped.py recorded --from-game "$first" --through "$last"
python3 backtest_scoped.py recorded --from-game "$first" --through "$last" --combined
python3 backtest_scoped.py export-draws --from-game "$first" --through "$last" --output /tmp/final-draws.json
python3 backtest_scoped.py capture --through "$last" --case-dir "$extracted_cases" --output /tmp/alpha-settled.json.gz
```

The ordinary replay accepts `C2F_SPECIALIST_MEDIAN=1 python3 backtest.py --cache-only` on a checkout with the corresponding released cases and draws. A complete mixed-provider cache for games 2–33 would allow `C2F_SUPER_ENS=1 python3 backtest_scoped.py score --cache /path/to/mixed-draws.json`. The current committed cache contains the Luna cohort. A mixed-provider run against it stops at game 2.
