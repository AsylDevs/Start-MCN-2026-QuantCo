# Standard-equivalent repair shadow

Game 43 exposed a pricing error that a multiplier cannot fix. The incumbent priced 2.5 of 6.75 technician hours and zero of 5.75 helper hours. An insurer limit multiplied by any factor would still be zero for the helper. The policy allowed standard equivalents for premium replacements. It also excluded new installations. Those are different decisions at the unit-price, quantity and coverage levels.

The candidate rereads every line from the released invoice, policy, description and photos. The base prompt reconstructs the repair at standard grade. The itemised prompt records billed and allowed quantities, net unit prices, tax and the evidence behind a deduction. A repeated worker title triggers a check for overlapping work. A zero from the incumbent has no influence on either assessment. Sol's calculations are recorded for inspection. A model can still give an unsupported apportionment.

Each arm takes three independent Sol draws at low reasoning effort. The experiment uses the runner's aggregation, base bias, quantile pricing, geometric mean and small-line guard. Collection runs in a separate process. It has no submission or settlement call. Each output records the prompts, raw draws, file hashes, effective sample count, configuration, UTC completion time and candidate quotes. A failed or incomplete arm invalidates the pair. Existing output files are protected against overwrite.

## Replay and collection

Re-score the four archived games, with the draws and anonymised paired settlements included in this directory.

```sh
python repair_shadow.py frozen
```

For another released case, run the collector once per treatment. Supply an extracted case directory and a working Sol credential in the environment. Use separate output paths with the same game ID. The control uses the original production prompts with the same model and pricing settings.

```sh
OPENAI_MODEL=gpt-6.2-sol C2F_LLM_TIMEOUT=180 python repair_shadow.py collect "$GAME" "$CASE_DIR" "runs/repair/candidate/$GAME.json"
OPENAI_MODEL=gpt-6.2-sol C2F_LLM_TIMEOUT=180 python repair_shadow.py collect "$GAME" "$CASE_DIR" "runs/repair/control/$GAME.json" --control
python repair_shadow.py score "runs/repair/candidate/$GAME.json"
python repair_shadow.py score "runs/repair/candidate/$GAME.json" --control-dir runs/repair/control
```

For prospective use, retain the first complete record for each treatment and verify its completion time precedes settlement. Record missed deadlines and model failures. The CLI also supports retrospective runs, so a saved file alone does not establish prospective timing. Historical jobs allowed 180 seconds per call. They do not validate production latency.

## Promotion decision

Use the named four games for diagnosis. Game 43 motivated the change. Games 21, 39 and 40 also had known labour or scope issues. Fix the candidate and role choice before the next consecutive block of games. On that block, compare the role's lower payoff bound against the actual final submissions and a same-model control, both across the block and with its largest contributor removed. Review reopened zeros and duplicate labour against source documents. A block with missing cases is incomplete. Keep the live runner on its current policy until the forward comparison supports a switch.

## Historical results

All amounts below are changes in net leaderboard euros with both roles enabled. Bounds use alpha's 1,562 transactions on 71 lines and hold opponents' quotes fixed. Hidden rejection limits, raw bills and fair thresholds can leave a range of compatible outcomes. These are cash bounds conditional on those opponents, not statistical confidence intervals.

| Game | Candidate vs actual submission | Candidate vs fresh Sol control |
| --- | ---: | ---: |
| 21 | −7,447 to +7,736 | −4,558 to +9,402 |
| 39 | +5,947 to +11,606 | +8,057 to +14,492 |
| 40 | +3,300 to +7,788 | +10,660 to +15,155 |
| 43 | +6,695 to +10,216 | +6,610 to +10,136 |
| Total | **+8,495 to +37,346** | **+20,768 to +49,186** |

| Four-game role comparison | Against actual | Against fresh Sol control |
| --- | ---: | ---: |
| Issuer only | +3,086 to +25,840 | +16,360 to +41,608 |
| Insurer only | +5,409 to +11,507 | +4,409 to +7,578 |

Game 43's technician quote rose from €136.22/€166.37 to €415.03/€508.99 (charge/limit). The helper moved from €0/€0 to €127.04/€253.23. The sensor, mixing valve and processing fee stayed at zero. Even the upper cash bound leaves a loss of roughly €5,951 on this game.

In game 39, Sol priced the first nine-hour technician row and zeroed the second. In game 40 it raised both workers' quotes. In game 21 it interpreted separately billed survey and measurement packages as duplicating all 14 technician hours. That moved the quote from €679.74/€818.80 to €0/€0. The settlement cannot establish enough overlap to justify this as a general rule. Sol also changed prices outside labour, including drying and equipment hire.

Advance the **insurer-only** variant to forward evaluation. Its lower bound remains positive after removing its strongest game by lower-bound contribution (+€2,372 against actuals, +€872 against the control). Issuer-only has the larger upside and a negative lower bound against actuals after the same check (−€2,957). Track both-role performance alongside it. These comparisons support a forward test. The selected four games do not establish a leaderboard-wide uplift.

The frozen archive contains all 48 model responses (three samples × two prompts × two treatments × four cases), inputs' digests, published quotes, and anonymised settlement pairs. Actual submissions were Luna in games 21, 39 and 40 and Sol in 43. The fresh control isolates the model and pricing settings across all four comparisons, with sampling variation in both treatments. Final submission logs used VM snapshot `39938cf`.

## Game 44 and structured classification

Game 44 settled at −€6,419.49. The first and second technician entries both received a €474.04 charge. Rejected fair bills on the first reached €618.71. Five zero-payment rejections on the second establish that €474.04 exceeded its fair threshold. The exact threshold remains hidden. The unmodified Sol repair candidate raised both limits. Its insurer-only change against the live game ranged from −€1,314.52 to +€2,120.73. This later game weakens the original four-game case for broad insurer increases.

The new shadow runs one classification call per invoice. For each row the LLM selects the kind of work, coverage status, quantity consistency, and an earlier potentially overlapping line. It supplies a verbatim excerpt from the damage description. Code checks the schema, line indices, hour units, quoted text and earlier worker rows within each contractor table. The text check establishes that the words exist. Whether they support the claimed quantity is still a model judgment.

Only supported labour with consistent quantity, a matching excerpt and no identified overlap can receive the higher of the repair and control insurer limits. A later identical worker entry stays at the control quote. Independent repeat visits may therefore miss an increase. The control provides every issuer charge. For materials with conflicting or unknown quantities, the separate lookup returns earlier cases with the same trade and complete row text, including specification, billed quantity and unit. For each match it reports the largest prior bill proved fair by a positive rejection payment. These amounts are evidence about earlier cases. The current quote stays at the control price.

On game 44, GPT-5.6 Luna classified the second technician entry as potentially overlapping line 9. It marked the 6.4 m copper pipe as conflicting with the reported one-metre repair. The lookup found the identical game 40 row, with a proven fair bill of €77.22. It skipped rock wool billed in pieces when the target used metres.

| Luna game 44 replay | Control insurer limit | Structured shadow |
| --- | ---: | ---: |
| First technician, 6.75 hours | €540.26 | €609.85 |
| Helper, 5.75 hours | €292.08 | €299.72 |
| Second technician entry, 7 hours | €358.60 | €358.60 |

Against exactly the same Luna control, selecting limits by field saved **€1,880.58** at the recorded opponent quotes. The unrestricted Luna repair candidate's insurer change ranged from **−€3,915.91 to +€1,764.16**. The structured policy's combined range against the actual Sol-led submission was **+€738.61 to +€6,319.76**. That comparison includes the change of model and new draws. Game 44 informed the classifier design, so its result is a development check.

Reproduce the two game 44 experiments offline:

```sh
python repair_shadow.py frozen research/standard-repair/game44-sol.json.gz
python repair_shadow.py frozen research/standard-repair/game44-luna.json.gz
```

For a new case, set `OPENAI_MODEL=gpt-5.6-luna` or `gpt-6.2-sol` for the shadow process. Run both existing `collect` commands with that same model. Add the following steps:

```sh
python repair_shadow.py classify "$GAME" "$CASE_DIR" "runs/repair/fields/$GAME.json"
python repair_shadow.py route "runs/repair/candidate/$GAME.json" "runs/repair/control/$GAME.json" "runs/repair/fields/$GAME.json" "runs/repair/routed/$GAME.json"
python repair_shadow.py score "runs/repair/routed/$GAME.json" --control-dir runs/repair/control
python repair_shadow.py materials "runs/repair/fields/$GAME.json" "$CASE_DIR" --prior "$EARLIER_GAME" "$EARLIER_CASE_DIR"
```

**Next benchmark.** Before collection starts, register the model, the two prompts, the classification rule and five consecutive game IDs. Freeze the first complete quotes before settlement, use the live submission deadline, and count a missed shadow deadline as an incumbent decision with zero incremental payoff against live. Report deadline misses, role-specific cash bounds, results without the largest contributor, and separate counts for first labour, repeated labour and material conflicts. On a model change, start a new comparison block. Keep the classifier in shadow until that evaluation supports promotion. The game 44 classifier took 11.8 seconds in isolation. The research setup used 13 calls per game across both pricing variants and the classifier. Before live adoption, test returning the fields in an existing pricing draw and measure whether it reproduces the classifications and meets the deadline.
