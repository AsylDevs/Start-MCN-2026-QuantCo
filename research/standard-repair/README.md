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
