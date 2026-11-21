# Which pricing change is worth a leaderboard trial?

**Keep alpha’s current pricing for the next comparison. Test the specialist insurer limit first.** On five historical lines, accepting up to the base prompt’s limit would have increased alpha’s settled net by **€3,672.13**. The frozen rule that changes both prices by line type has much more simulated upside, but alpha’s receipts also permit a substantial loss. Record both candidates before settlement. Keep the existing fixed-fee experiment as its own comparison.

## What happened on the leaderboard

After game 36, alpha had **€9,053.56, sixth of 12**, €2,535.19 behind fifth and €67,848.12 behind third. The scoring target here is cumulative issuer receipts less insurer payments. A gain on a past case cannot be translated directly into a rank change because changing a transfer also changes another team’s net. [Official standings](https://c2f.public.quantco.cloud/leaderboard/api/standings) · [Game rules](../game_description.md#payoffs)

| Game | Actual net, rounded | What alpha’s own settlements show |
|---|---:|---|
| 33, portable electronics | −€8,528 | All three positive charges exceeded the fair threshold. Rivals accepted just 2 of 33. |
| 34, leaking copper joints | −€9,685 | The opposite error on the two specialist fees. Alpha rejected ten fair bills on each. Their 50% rejection surcharges alone cost €4,066. The submitted charge for the pipe repair on the same invoice was already too high. |
| 35, theft exclusion | €0 | Both submitted lines were zero. The first recorded fixed-fee shadow had no eligible line. |
| 36, 17 lines | +€424 | Alpha received €17,704.40 and paid €17,280.67. Line 15 lost €1,582.04 with five wrongful rejections costing €2,372.47 in surcharges. Line 4 earned zero on 11 rejected outgoing bills and cost alpha €705.46. Alpha fell one place despite a positive round. |

The recent losses have different causes even within a single invoice. The latest main before game 36 recorded the production configuration as GPT-5.6 Luna, three samples, a 0.30 charge quantile, 0.40 insurer quantile (0.50 for larger lines), base bias 0.85 and calibration off. Its two prompts estimate the same item independently. The final charge and limit use geometric means, so a zero from one prompt can erase a positive quote from the other. [Game 33–34 forensic review](leaderboard-audit-game-34.md) · [Alpha’s game 36 receipts](https://c2f.public.quantco.cloud/leaderboard/api/transactions?game_id=36&team=alpha) · [Production decision record through game 35](https://github.com/Larsters/Start-MCN-2026-QuantCo/blob/2175d05/DECISIONS.md)

## 1. Raise only the insurer limit on two identifiable specialist services

For an already priced flat-rate damage assessment or indoor leak-location service, take the larger of the submitted insurer limit and the base prompt’s pre-calibration insurer limit. Use the existing invoice-scope detector. It checks the contractor and separately billed services, and skips ambiguous or mixed scopes. Alpha’s own charge stays fixed. This avoids spreading a higher limit across electronics repairs or equipment hire. The earlier global disagreement rule lost €3.9k–€11.4k on its development games. The fixed-fee specialist rule in PR #17 crossed no consequential bill on games 1–34. [Scope and fee experiment](../../bench/README.md#replaying-the-service-limit-experiment) · [Earlier disagreement test](https://github.com/Larsters/Start-MCN-2026-QuantCo/blob/2175d05/DECISIONS.md#holdout-check---b-only-disagreement-rule-rd-candidate-1-after-game-34---2026-11-21-2030-utc)

| Game | Affected invoice lines | Live → candidate insurer limits | Increase in net |
|---|---|---|---:|
| 20 | Assessment, leak detection | €253.84 → €323.90, €381.13 → €513.57 | +€2,252.42 |
| 27 | Leak detection | €985.86 → €1,349.86 | +€1,027.74 |
| 34 | Assessment, leak detection | €181.12 → €296.86, €165.22 → €249.29 | +€391.98 |

The reconstruction through game 35 used the actual final submissions in force at the time. A wrongly rejected fair bill pays 1.5 times its face value, so switching it to acceptance saves exactly half its face value. For each newly admitted price range the scorer also accounts for previously rejected inflated bills with hidden amounts. On these five lines the upper and lower payoff bounds agree. Amounts are aggregated before rounding. Removing game 20 leaves **+€1,419.71**. Games 20 and 34 are variants of the same aged-pipe claim. Five retrospective lines are enough to prioritize this experiment, but too few to estimate its future frequency or downside.

## 2. Test the frozen line-type policy on fresh games

The existing research fitted separate charge and insurer rules by line type on games 2–23. For example, labour relies more on the base estimate, and devices on the itemised estimate. The implementation here reproduces the previously exported prices within half a cent on all 240 lines of games 2–33. It preserves the incumbent’s zero decisions. We froze those rules and changed only which archived base draw the ensemble saw. [Original fit and issuer/insurer attribution](../../research/pricing-benchmark/README.md) · [Frozen rules](../../line_policy.py)

**Net improvement over the incumbent on games 24–33, in euros.** Each interval covers six scenarios, three priors for the hidden fair price times two assumptions about rival acceptance. The stress version reduces acceptance of inflated charges as they rise and models the payment cap. The last column removes the best individual game separately in each scenario.

| Change | Range over six scenarios | Base prior with issuer stress | Worst result after removing best game |
|---|---:|---:|---:|
| Redraw base only, same prompts | −3,514 to +8,936 | −1,986 | −4,359 |
| Tiered prompt, redraw both | +3,195 to +18,058 | +6,428 | −2,461 |
| Tiered prompt, original base held fixed | +6,479 to +17,951 | +7,928 | −1,075 |
| Tiered prompt, replacement base held fixed | +6,709 to +9,548 | +8,414 | −1,274 |
| Frozen line-type policy, original base | +18,736 to +40,203 | +28,883 | +10,509 |
| Frozen line-type policy, replacement base | +16,321 to +32,632 | +25,767 | +7,937 |

As a second concentration check, group games 24/26 as bicycles, 25/32 as frost/building, 29/31 as theft, and 27, 28, 30 and 33 as distinct families. Drop the family with the largest total gain in each scenario. The line-type rule still gains at least €5,666 with the original base and €2,690 with the replacement. This is a coarse sensitivity check on ten already examined games.

**What the receipts alone can establish.** Under the official rules and the same rival quotes for each alternative, the ten-game change is bounded conservatively by **−€126,985 to +€112,478** on the original base, and **−€124,834 to +€112,513** on the replacement. On the original base, issuer receipts alone span −€111,846 to +€85,399. Observing whether a rival accepted one price leaves many possible limits for another price. Accepted payments can also be capped. These bounds sum per-role extrema and can be wider than the set of jointly attainable results. They are not confidence intervals. This uncertainty is why a positive simulation is insufficient to switch the full issuer policy.

## 3. Hold the tiered prompt and change how prompts are compared

The tiered branch replaced the generic trade rate with different guidance for specialists, expert reports and equipment. Its own last-four-game check (31–34) was +€1.8k / −€0.8k / +€2.6k under its three priors. It also redrew the unchanged base prompt. **119 of 225 paired lines changed base-only charge or limit** even though that prompt’s text stayed the same. This confounds prompt quality with sample variability. Reusing the same ten games for later choices creates selection bias as well. Both mechanisms are supported here. Neither establishes that Luna’s model weights are overfitted. [Archived prompt experiment](https://github.com/Larsters/Start-MCN-2026-QuantCo/commit/96ff19f)

The new replay matches both archives by invoice index, reconstructs the two original runs exactly, then crosses itemised and base draws. Games 2–34 supply 31 complete paired games. Game 17 lacked a base estimate, and game 34 lacked the original full cached replay in the pinned artifacts. The earlier/later split at game 23 follows the published line-type fit. Game 34 is reported separately against the actual submission. A single archived draw of each itemised prompt still limits this comparison. Pairing the unchanged component controls one source of variation. [NIST guidance on blocking experiments](https://www.itl.nist.gov/div898/handbook/pri/section3/pri332.htm)

On game 34 line 3 the tiered itemised median became **€0** for the covered 2.5-hour measurement technician. Its base median was €357. Combining them produced a zero charge and zero limit. The submitted €210.48 charge and €240.84 limit would have beaten that pair by **exactly €4,244.44** on this line (€3,367.68 of issuer receipts and €876.76 of extra insurer cost). The independent research agent identified this failure, and the settlement replay reproduced it. A future prompt trial should record how often one arm zeroes a covered line, alongside the total euros at stake. [Submitted line and receipt analysis](leaderboard-audit-game-34.md#where-the-money-went)

The cross-provider draft combines Gemini and Luna. Its dry runs moved prices in the desired direction on games 33 and 34, which the team chose after seeing the losses. As of this review, the draft had no full matched payoff table. When both sets of outputs are available, compare the incumbent, a Luna-only change to the pricing rule, and the same rule with Gemini added. Hold the Luna estimates fixed in the latter two arms to measure what adding Gemini buys, and report final-submission rate alongside euros. [Cross-provider draft PR #18](https://github.com/Larsters/Start-MCN-2026-QuantCo/pull/18)

## Promotion decision for the next rounds

1. **Freeze the reference and the candidates before results.** When the runner picks up the shadow logging, begin at its first final submission carrying both markers. Record at least eight consecutive settled games. Keep the narrow rule and the full line-type rule separate. If the model, prompt or pricing configuration changes, start a new comparison block. A block with no eligible service lines gives no evidence about that service rule.
2. **Review the specialist rule first.** Require positive settlement-backed lower-bound savings after dropping its best game and exposure in at least two distinct case families in the fresh block. Show any newly admitted inflated bill and its cost. Extend the block if the rule rarely fires. Ambiguous invoice scopes retain the submitted limit.
3. **Use the full policy’s higher upside to prioritize the next trial.** Show paired net euros, issuer receipts and insurer costs, best-game and family sensitivity. Require gains across all six scenarios after dropping the best game. If the settlement interval still spans a material loss, a shadow result cannot settle the issuer question. The next decision would be a separately approved, preassigned limited live trial, with incumbent and challenger allocated independently of case outcomes and compared on actual net. Avoid tuning any parameters on the block used for that decision.
4. **Hold global multipliers and the tiered prompt.** If a different model or prompt is tested next, cache and reuse the unchanged prompt arm, draw multiple independent batches for the changed arm and publish the redraw-only comparison. Evaluate complete matched games, report missing coverage and keep the next block reserved for the final candidate.

## Reproduce the evidence

Run on this revision with the default Luna ensemble settings and access to alpha’s settled transactions. These commands use saved model outputs. The first command extracts only three files from the trusted experiment commit. Historical service replay needs the released case zips and keys, or extracted invoices including game 1 in an explicit case directory.

```sh
candidate_dir=$(mktemp -d)
git archive 96ff19f c2f.py backtest/llm_cache.json backtest/last.json | tar -x -C "$candidate_dir"
C2F_NO_VM_LOGS=1 python3 backtest_prompt.py --candidate-repo "$candidate_dir" \
  --from-game 2 --through 34 --split-after 23 --output "$candidate_dir/scores.json"
C2F_NO_VM_LOGS=1 python3 backtest_service.py --rule service-base-v1 \
  --historical --from-game 1 --through 35 --case-dir /path/to/extracted-cases
python3 -m pytest -q tests
python3 bench/eval_gate.py
```

For a prospective block, pass its actual first and last settled game IDs. Recorded mode uses the successful final submission and needs no invoice extraction.

```sh
python3 backtest_service.py --rule service-base-v1 --from-game "$first" --through "$last"
python3 backtest_role_shadow.py --from-game "$first" --through "$last"
```
