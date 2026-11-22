# Game log

Appended automatically by `c2f.py` for every game attempt. Do not delete entries.

## Game 0 (dry run) - 2026-11-21 12:55:03 UTC
- status: **dry run, not submitted**, elapsed 3.6s, model `gpt-4o`, A_Q=0.30, B_Q=0.33
- lines: 4, sum a = 325.42, sum b = 333.77

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 130.17 | 133.51 | 150.0 | 1.0 | Leak detection and opening of the bathroom wall next to the  | Covered under locating leak and opening wall. |
| 2 | 65.08 | 66.75 | 75.0 | 1.0 | Replacement of split copper supply pipe section, 15 mm, incl | Covered under repairing fractured pipe. |
| 3 | 130.17 | 133.51 | 150.0 | 1.0 | Closing the wall opening, re-plastering and re-tiling approx | Covered under restoring plaster and tiles. |
| 4 | 0.00 | 0.00 | 0 | 0.0 | Annual service and descaling of the gas boiler in the hallwa | Excluded as maintenance/descaling. |

## Game 1 - 2026-11-21 13:00:03 UTC
- status: **submitted 2 lines**, elapsed 3.5s, model `gpt-4o`, A_Q=0.30, B_Q=0.33
- lines: 2, sum a = 0.00, sum b = 0.00

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 0.00 | 0.00 | 5000.0 | 0.5 | Surge-damaged home electronics (speaker system and TV set) | Covered under 2.3.3, sub-limit applies. |
| 2 | 0.00 | 0.00 | 0 | 0.0 | Diagnostic surge-failure report and technician call-out | Excluded under 3.1.5 and 7.1.8(d). |
- **Notes (game 1):** submitted OK in 3.5s, no errors, `case_001.zip` mapping works. PROBLEM: line 1 (surge-damaged electronics) was judged covered+related (reason cites policy 2.3.3, sub-limit) but the model gave p_ok=0.5, so with B_Q=0.33 < 1-p_ok the pricing collapsed to a=b=0. That means we earn nothing on it and reject every charge (1.5x penalty if fair). Median 5000 looks like the sub-limit, not a market price. Fix applied after this game: floor p_ok at 0.9 when covered and related are both true.

## Game 1 - 2026-11-21 13:00:21 UTC
- status: **submitted 2 lines**, elapsed 3.1s, model `gpt-4o`, A_Q=0.30, B_Q=0.33
- lines: 2, sum a = 3792.79, sum b = 3959.56

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 3792.79 | 3959.56 | 5000.0 | 0.5 | Surge-damaged home electronics (speaker system and TV set) | Covered under 2.3.3, sub-limit applies. |
| 2 | 0.00 | 0.00 | 0 | 0.0 | Diagnostic surge-failure report and technician call-out | Excluded under 3.1.5 and 7.1.8(d). |

## Game 1 - 2026-11-21 13:00:32 UTC
- status: **submitted 2 lines**, elapsed 2.9s, model `gpt-4o`, A_Q=0.30, B_Q=0.33
- lines: 2, sum a = 2215.16, sum b = 2257.28

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 2215.16 | 2257.28 | 2500.0 | 0.9 | Surge-damaged home electronics (speaker system and TV set) | Covered under overvoltage; sub-limit applies. |
| 2 | 0.00 | 0.00 | 0 | 0.0 | Diagnostic surge-failure report and technician call-out | Not covered; service arrangement exclusion. |
- **Note (game 1 resubmit, 13:00:32 UTC):** resubmitted by hand inside the minute with the p_ok fix (last write wins), line 1 now a=2215.16, b=2257.28. The LLM median for line 1 swung between 5000 and 2500 across two runs at temperature 0, so its price estimates for sub-limited items are unstable. To consider: average a few samples, or cap by the policy sub-limit.
- **Note (game 1 duplicate):** the 13:00:21 entry is the restarted daemon replaying game 1 (it had no memory of earlier plays, and it ran the fixed code, but the LLM again returned median 5000, so line 1 was = 3792.79/3959.56). The manual resubmit at 13:00:32 came later, so it is the final submission (2215.16/2257.28). Fixed: the daemon now reads GAME_LOG.md on startup and skips games already played. Line 1 price still varies run to run (2215 vs 3793), confirming the LLM estimate instability.

## Game 1 (dry run) - 2026-11-21 13:02:21 UTC
- status: **dry run, not submitted**, elapsed 2.8s, model `gpt-4o`, A_Q=0.30, B_Q=0.33
- lines: 2, sum a = 1736.51, sum b = 1890.82

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 1736.51 | 1890.82 | 3000.0 | 0.9 | Surge-damaged home electronics (speaker system and TV set) | Covered under 2.3.3, subject to EUR 5,000 sub-limit. [n=3, medians=[1000.0, 3000.0, 3000.0]] |
| 2 | 0.00 | 0.00 | 0 | 0.0 | Diagnostic surge-failure report and technician call-out | Excluded under 3.1.5 and 7.1.8(d). [n=3, medians=[0.0, 0.0, 0.0]] |

## Game 0 (dry run) - 2026-11-21 13:02:25 UTC
- status: **dry run, not submitted**, elapsed 4.2s, model `gpt-4o`, A_Q=0.30, B_Q=0.33
- lines: 4, sum a = 314.06, sum b = 324.12

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 130.17 | 133.51 | 150.0 | 1.0 | Leak detection and opening of the bathroom wall next to the  | Covered under locating the leak. [n=3, medians=[150.0, 150.0, 150.0]] |
| 2 | 65.08 | 66.75 | 75.0 | 1.0 | Replacement of split copper supply pipe section, 15 mm, incl | Covered under repairing the fractured pipe. [n=3, medians=[75.0, 75.0, 75.0]] |
| 3 | 118.81 | 123.86 | 150.0 | 1.0 | Closing the wall opening, re-plastering and re-tiling approx | Covered under restoring plaster and tiles. [n=3, medians=[120.0, 150.0, 200.0]] |
| 4 | 0.00 | 0.00 | 0 | 0.0 | Annual service and descaling of the gas boiler in the hallwa | Excluded as maintenance/descaling. [n=3, medians=[0.0, 0.0, 0.0]] |
- **Note (change, 13:0x UTC):** added sample averaging before game 2: 3 parallel LLM calls (temps 0, 0.5, 0.5), majority vote on covered/related, median of medians, widest p10/p90 across samples, mean p_ok; prompt now says fair value must not exceed a policy sub-limit. Dry runs on games 1 and 0 took 2.8s and 4.2s. Game 1 line 1 sample medians were 1000/3000/3000 (still very uncertain); game 0 line 3 was 120/150/200.

## Game 1 (dry run) - 2026-11-21 13:04:30 UTC
- status: **dry run, not submitted**, elapsed 4.1s, model `gpt-4o`, A_Q=0.30, B_Q=0.33
- lines: 2, sum a = 652.00, sum b = 826.94

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 652.00 | 826.94 | 3000.0 | 0.7666666666666667 | Surge-damaged home electronics (speaker system and TV set) | Covered under overvoltage; sub-limit applies. [n=3, medians=[2500.0, 3000.0, 5000.0]] |
| 2 | 0.00 | 0.00 | 0 | 0.0 | Diagnostic surge-failure report and technician call-out | Service arrangement exclusion applies. [n=3, medians=[0.0, 0.0, 0.0]] |

## Game 1 (dry run) - 2026-11-21 13:04:43 UTC
- status: **dry run, not submitted**, elapsed 2.6s, model `gpt-4o`, A_Q=0.30, B_Q=0.33
- lines: 2, sum a = 2282.44, sum b = 2381.70

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 2282.44 | 2381.70 | 3000.0 | 0.9 | Surge-damaged home electronics (speaker system and TV set) | Covered under overvoltage; sub-limit applies. [n=3, medians=[3000.0, 3000.0, 3000.0]] |
| 2 | 0.00 | 0.00 | 0 | 0.0 | Diagnostic surge-failure report and technician call-out | Service arrangement not covered. [n=3, medians=[0.0, 0.0, 0.0]] |

### Case 1 deep-dive (manual read of policy.txt and photo.jpg, 13:0x UTC)
- Line 1 (electronics): covered via 2.3.3 ("lightning or other atmospheric electricity"), appliance sub-limit **EUR 5,000 incl. VAT** per event across ALL appliances and invoices. The description says nothing was on a surge-protected strip, and 2.3.3 / 9.1.5 then **halve** the indemnity for the appliance (no other consequence). So the likely fair ceiling is **min(value, 5000) x 0.5 = at most 2,500**. Also 7.1.9: standard-grade equivalent only.
- Line 2 (diagnostic report + technician call-out): not indemnifiable. 7.1.8(d): attendance charge is only covered when on the same invoice as indemnifiable work, and 7.1.8(e)/7.1.10 exclude diagnostic/documentation charges. Prediction t = 0, so a = b = 0 is right.
- Photo: AI-style collage, scorched power strip, cracked TV with smoke, technician, "surge tested" fuse box, diagnostic reports citing high-voltage surge. Supports damage; the strip in the photo looks like a plain/burnt power strip, consistent with no real protective device. No contradiction with the story.
- Model weakness: samples did not apply the 50% reduction reliably (medians 2500/3000/5000). Changes made: prompt now lists payout mechanics (shared sub-limits, percentage reductions, no-improvement, call-out rules); aggregation now uses the median p10/p90 instead of the widest, because the widest range dragged line 1 to a=652. Dry run on game 1 after changes: line 1 a=2282.44, b=2381.70 (all 3 medians 3000; still above the 2,500 ceiling), line 2 = 0/0.
- Note: game 1 was already submitted at 13:00:32 (a=2215.16, b=2257.28), which is close to the likely t.

- **Note (13:08 UTC):** added KEYS.md (auto-recorded case keys) and `extract_latest.py` for teammates. Daemon restarted to pick up key recording.

## Game 1 (dry run) - 2026-11-21 13:12:35 UTC
- status: **dry run, not submitted**, elapsed 21.5s, model `gpt-5.5`, A_Q=0.30, B_Q=0.33
- lines: 2, sum a = 604.58, sum b = 632.41

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 586.88 | 610.07 | 750.0 | 0.9166666666666666 | Surge-damaged home electronics (speaker system and TV set),  | Overvoltage-damaged appliances covered, but missing surge protection halves indemnity; standard-grade equivalents only. [n=3, medians=[650.0, 750.0, 900.0]] |
| 2 | 17.70 | 22.34 | 79.0 | 0.4 | Diagnostic surge-failure report and technician call-out, 3 p | Diagnostic/report and safety check are not repair costs; call-out tied to non-indemnifiable work. [n=3, medians=[0.0, 79.0, 140.0]] |

## Game 0 (dry run) - 2026-11-21 13:12:49 UTC
- status: **dry run, not submitted**, elapsed 13.9s, model `gpt-5.5`, A_Q=0.30, B_Q=0.33
- lines: 4, sum a = 664.57, sum b = 684.13

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 191.49 | 196.12 | 220.0 | 0.98 | Leak detection and opening of the bathroom wall next to the  | Leak location and opening wall are insured; 2 hours plausible for exposed bathroom pipe. [n=3, medians=[190.0, 220.0, 220.0]] |
| 2 | 207.30 | 212.60 | 240.0 | 0.98 | Replacement of split copper supply pipe section, 15 mm, incl | Repair of fractured supply pipe is insured and matches reported split copper pipe. [n=3, medians=[180.0, 240.0, 250.0]] |
| 3 | 265.78 | 275.41 | 330.0 | 0.95 | Closing the wall opening, re-plastering and re-tiling approx | Restoring opened, water-damaged wall and tiles to prior condition is covered; small-job minimum applies. [n=3, medians=[220.0, 330.0, 330.0]] |
| 4 | 0.00 | 0.00 | 0 | 0.0 | Annual service and descaling of the gas boiler in the hallwa | Boiler service/descaling is excluded maintenance and unrelated to bathroom pipe leak. [n=3, medians=[0.0, 0.0, 0.0]] |

- **Note (13:12 UTC): model changed gpt-4o -> gpt-5.5** (`OPENAI_MODEL`, reasoning effort `C2F_EFFORT`=low; temperature is omitted for reasoning models). Dry runs: game 1 took 21.5s, game 0 took 13.9s (4o took 3-4s), inside the 40s LLM timeout. gpt-5.5 applies the 50% missing-surge-protection rule (game 1 line 1 median 750, a=586.88, b=610.07) but prices very differently from 4o: game 0 pipe repair median 240 (4o: 75), re-plaster 330 (4o: 150), leak detection 220 (4o: 150). Game 1 line 2 is now noisy (medians 0/79/140, p_ok 0.4, a=17.70, b=22.34) where 4o said 0. Which model is closer to the true t is unknown; compare against leaderboard results.

## Game 2 - 2026-11-21 13:13:38 UTC
- status: **submitted 4 lines**, elapsed 16.9s, model `gpt-5.5`, A_Q=0.30, B_Q=0.33
- lines: 4, sum a = 941.40, sum b = 964.02

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 622.43 | 634.21 | 700.0 | 0.9266666666666666 | Laptop screen crack repair | Cracked display from sudden impact; complete display assembly is plausible and below replacement cost. [n=3, medians=[700.0, 700.0, 800.0]] |
| 2 | 259.17 | 267.85 | 320.0 | 0.9033333333333333 | Lower-right corner and housing repair | Dented impact corner/housing is same insured event; replacement shell and labour are reasonable. [n=3, medians=[320.0, 320.0, 350.0]] |
| 3 | 0.00 | 0.00 | 0 | 0.0 | Polish of pre-existing lid scuff (surface only, does not aff | Pre-existing cosmetic scuff; not caused by the accident and expressly not repair cost. [n=3, medians=[0.0, 0.0, 0.0]] |
| 4 | 59.80 | 61.96 | 75.0 | 0.91 | Diagnostic inspection | Diagnostic to establish portable equipment damage is covered, well within EUR 250 event cap. [n=3, medians=[69.0, 75.0, 90.0]] |
- **Notes (game 2):** played automatically at 13:13:19-38 UTC, gpt-5.5, 16.9s total, no errors, key auto-recorded in KEYS.md. Laptop case; samples agree closely (medians 700/700/800, 320/320/350, 0/0/0, 69/75/90). Line 3 (pre-existing scuff) correctly 0/0. Real t unknown until leaderboard feedback.

## Game 1 (dry run) - 2026-11-21 13:15:51 UTC
- status: **dry run, not submitted**, elapsed 7.9s, model `gpt-5.6-luna`, A_Q=0.30, B_Q=0.33
- lines: 2, sum a = 603.96, sum b = 626.92

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 603.96 | 626.92 | 750.0 | 0.98 | Surge-damaged home electronics (speaker system and TV set) | Lightning overvoltage damage is covered, but missing surge protection halves indemnity; standard-grade replacements only. [n=3, medians=[650.0, 750.0, 1000.0]] |
| 2 | 0.00 | 0.00 | 0 | 0.0 | Diagnostic surge-failure report and technician call-out | Diagnostic, arrangement-related attendance, and call-out charges are non-indemnifiable; no covered repair work was performed. [n=3, medians=[0.0, 0.0, 0.0]] |

- **Note (13:16 UTC): model changed gpt-5.5 -> gpt-5.6-luna.** Dry run on game 1 took 7.9s (5.5: 21.5s). Line 1 median 750 (samples 650/750/1000, a=603.96, b=626.92, applies the 50% rule), line 2 correctly 0/0 with all samples agreeing (5.5 was noisy there). Games 1 and 2 were played with 4o/5.5 respectively (see their entries).

## Game 1 (dry run) - 2026-11-21 13:18:14 UTC
- status: **dry run, not submitted**, elapsed 8.6s, model `gpt-5.6-luna`, A_Q=0.30, B_Q=0.33
- lines: 2, sum a = 586.86, sum b = 604.85

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 586.86 | 604.85 | 700.0 | 0.9766666666666667 | Surge-damaged home electronics (speaker system and TV set) | Lightning overvoltage caused damage; standard replacements are covered, but missing surge protection halves indemnity. [n=3, medians=[600.0, 700.0, 900.0]] |
| 2 | 0.00 | 0.00 | 0 | 0.0033333333333333335 | Diagnostic surge-failure report and technician call-out | Arrangement and order charges are excluded; attendance is non-indemnifiable because underlying billed work is excluded. [n=3, medians=[0.0, 0.0, 0.0]] |
- **Note (13:18 UTC):** added DECISIONS.md and the matching hard rule; c2f.py now auto-writes settings and per-line decisions each game.

## Game 1 (dry run) - 2026-11-21 13:23:34 UTC
- status: **dry run, not submitted**, elapsed 8.7s, model `gpt-5.6-luna`, A=optimal, B_Q=0.33
- lines: 2, sum a = 946.30, sum b = 946.30

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 946.30 | 946.30 | 1250.0 | 0.9733333333333333 | Surge-damaged home electronics (speaker system and TV set) | Standard TV and speaker replacement is surge-related; no protective device halves otherwise payable indemnity. [n=3, medians=[600.0, 1250.0, 1300.0]] |
| 2 | 0.00 | 0.00 | 0 | 0.0 | Diagnostic surge-failure report and technician call-out | Underlying arrangement and order charges are excluded; attendance is consequently non-indemnifiable. [n=3, medians=[0.0, 0.0, 0.0]] |

## Game 3 - 2026-11-21 13:26:51 UTC
- status: **submitted 6 lines**, elapsed 10.7s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.33
- lines: 6, sum a = 572.56, sum b = 596.19

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 0.00 | 0.00 | 0 | 0.016666666666666666 | Hole drilling | Preparatory glazing work is excluded because optional glazing cover is not shown as agreed. [n=3, medians=[0.0, 0.0, 0.0]] |
| 2 | 0.00 | 0.00 | 0 | 0.016666666666666666 | Installation of the new glass into the frame | Glass fitting is glazing work and excluded absent schedule evidence that optional glazing cover was agreed. [n=3, medians=[0.0, 0.0, 0.0]] |
| 3 | 0.00 | 0.00 | 0 | 0.016666666666666666 | Made-to-measure replacement glass pane | Broken cabinet glass is excluded under sudden accidental damage; optional glazing cover is not evidenced. [n=3, medians=[0.0, 0.0, 0.0]] |
| 4 | 328.51 | 341.41 | 416.5 | 0.94 | Repair of dented and gouged solid-wood door frame | Impact damage to the insured cabinet timber is sudden accidental damage; reasonable repair and refinishing are covered. [n=3, medians=[357.0, 416.5, 430.0]] |
| 5 | 187.99 | 196.57 | 250.0 | 0.9066666666666666 | Repair and refinish of scratched and chipped wooden shelf | The described impact plausibly caused the shelf damage; standard-grade timber repair and refinishing are covered. [n=3, medians=[238.0, 250.0, 297.5]] |
| 6 | 56.06 | 58.21 | 71.4 | 0.8233333333333334 | Vehicle costs | One attendance is indemnifiable because covered timber repairs were performed during the visit. [n=3, medians=[59.5, 71.4, 95.0]] |
- **Result (game 3, leaderboard 13:3x UTC):** net +3,432 (3rd in the game; overall 2nd, 12,406 vs Rival-K at 15,609). Lines 1-3 (glazing) correctly 0/0. Line 4: a=328.51, all 11 insurers rejected, a<=t so we collected 1.5a x 11 = 5,420; t >= 328.5 (median 416.5 fine). Line 5: a=187.99 > t, all rejected, income 0, so t < 188 while our median was 250 (too high). Line 6 "Vehicle costs" has no transactions on the leaderboard, so the game seems to have only 5 lines; the extra line was ignored.
- Takeaway: t sat above our median on line 4 but below it on line 5, so there is no systematic bias in medians (earlier games: t above). Keep the quantile rule; no change made.
- **Correction (post-game analysis, 13:35 UTC):** game 3 had 6 lines, not 5. The earlier note missed page 2 of the leaderboard transactions feed. Line 6 ("Vehicle costs", a=56.06) was rejected at 0 by all 11 insurers, so t < 56.06 (our median 71.4 was too high). Line 5 also t < 188 (median 250). Line 4 t >= 328.5. Across games 1-3, t was above our median on 2 lines (G2 L1, L2), below it on 3 (G1 L1, G3 L5, L6), inconclusive on 2: no systematic bias, error about +/-25-30% per line. Game 2 laptop: t >= 808 and >= 342 (medians 700/320 were low; the description's price anchors, EUR 1,500 bonus and "repairs nearly what he paid", were not used). Four wrongful rejections by us (about 1,070 extra) all came from game 2 because b was too low. Details in research/2026-11-21-technical-c2f-gap-analysis.md.

## Game 3 (dry run) - 2026-11-21 13:37:38 UTC
- status: **dry run, not submitted**, elapsed 10.9s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.33
- lines: 6, sum a = 503.53, sum b = 523.30

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 0.00 | 0.00 | 0 | 0.0 | Hole drilling | Glazing preparatory work is excluded unless optional glazing cover is shown in the schedule; schedule not provided. [n=3, medians=[0.0, 0.0, 0.0]] |
| 2 | 0.00 | 0.00 | 0 | 0.0 | Installation of the new glass into the frame | Glass fitting is indemnifiable only under agreed glazing cover, which is not evidenced in the supplied schedule. [n=3, medians=[0.0, 0.0, 0.0]] |
| 3 | 0.00 | 0.00 | 0 | 0.0 | Made-to-measure replacement glass pane | Broken cabinet glass is excluded under accidental damage and requires separately agreed optional glazing cover. [n=3, medians=[0.0, 0.0, 0.0]] |
| 4 | 286.77 | 296.98 | 357.0 | 0.9266666666666666 | Repair of dented and gouged solid-wood door frame | Impact directly damaged insured cabinet timber; market-appropriate repair and refinishing is approximately €357 gross. [n=3, medians=[327.0, 357.0, 425.0]] |
| 5 | 180.01 | 188.01 | 238.0 | 0.8966666666666667 | Repair and refinish of scratched and chipped wooden shelf | The described impact caused the shelf damage; reasonable local repair and refinishing is approximately €238 gross. [n=3, medians=[178.0, 238.0, 250.0]] |
| 6 | 36.75 | 38.31 | 48.0 | 0.76 | Vehicle costs | One attendance is payable because covered timber repairs were performed; reasonable German call-out/vehicle charge is about €48 gross. [n=3, medians=[47.0, 48.0, 60.0]] |

## Game 4 - 2026-11-21 13:40:10 UTC
- status: **PHASE-1 fast submit 3 lines (1 sample; overwritten by final)**, elapsed 8.7s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.33
- lines: 3, sum a = 421.38, sum b = 433.36

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 187.67 | 192.79 | 220.0 | 0.97 | Recover stolen bicycle from secured location, incl. locksmit | Necessary recovery and lock cutting are covered; mobility-equipment costs share the EUR 500 sub-limit. |
| 2 | 212.09 | 217.82 | 250.0 | 0.94 | Repair theft damage to bicycle (frame and brakes) | Frame and brake damage is reported theft damage; standard-grade repair is covered within the mobility sub-limit. |
| 3 | 21.62 | 22.75 | 30.0 | 0.72 | Labour and sundries | Reasonable allocated labour and consumables are covered, but only insofar as serving covered recovery or repair. |

## Game 4 - 2026-11-21 13:40:11 UTC
- status: **submitted 3 lines**, elapsed 10.0s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.33
- lines: 3, sum a = 455.83, sum b = 468.58

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 186.91 | 192.09 | 220.0 | 0.9633333333333333 | Recover stolen bicycle from secured location, incl. locksmit | Necessary recovery and lock cutting are covered; mobility-equipment costs share the EUR 500 sub-limit. [n=3, medians=[180.0, 220.0, 220.0]] |
| 2 | 227.62 | 233.94 | 270.0 | 0.9299999999999999 | Repair theft damage to bicycle (frame and brakes) | Frame and brake damage is reported theft damage; standard-grade repair is covered within the mobility sub-limit. [n=3, medians=[250.0, 270.0, 300.0]] |
| 3 | 41.30 | 42.55 | 50.0 | 0.74 | Labour and sundries | Reasonable allocated labour and consumables are covered, but only insofar as serving covered recovery or repair. [n=3, medians=[30.0, 50.0, 80.0]] |
- **Result (game 4, leaderboard):** net +3,197, best of the 12 teams in this game (Rival-B +2,613, Rival-A +2,371, Rival-K +1,685); overall 2nd, 15,603 vs Rival-K at 17,294. Phase-1 fast submit (13:40:10) was overwritten by the 3-sample final submit (13:40:11).
  - Line 1 (bike recovery): a=186.91 > t, all insurers that reviewed rejected for 0 income. Rival-B's 119.55 was also > t, so t < 119.55 while our median was 220 (EUR 500 mobility sub-limit shared across lines was likely the cause; the model ignored how it splits).
  - Line 2 (bike repair): a=227.62 <= t (accepted a, rejected 1.5a); t is in [227.6, 253.5) (Rival-C 253.47 was > t). Median 270 slightly high, a nicely just under t.
  - Line 3 (labour): a=41.30 far too low. t >= 129.41 (Rival-K billed 129.41 and Rival-C 97.10, both rejected by all 11 and paid 1.5x). We left roughly 1,500 on the table here (median 50 vs t >= 129).
- Takeaway: line 1 and 3 errors point in opposite directions (sub-limit overestimated, small "labour and sundries" lines underestimated); medians are noisy line by line, not biased overall. No tuning change made.
- **Result (game 4, 13:4x UTC):** net +3,197 (overall 2nd, 15,603 vs Rival-K at 17,294). Two-phase submit worked (phase-1 at 8.7s, final at 10.0s). L1 bicycle recovery a=186.91: 7 rejected at 0, so t < 187 (median 220 too high; rivals' bills 120/146). L2 repair a=227.62 <= t: 8 wrongful rejections, 3,414 income. L3 "Labour and sundries" a=41.30 <= t, but median 50 was far too low: rivals' fair bills of 59-129 were wrongly rejected by us (b=42.55), about 224 extra penalty, so t >= 129. Lesson: ancillary labour/sundries lines were under-priced by >2.5x.

## Game 4 (dry run) - 2026-11-21 13:45:46 UTC
- status: **dry run, not submitted**, elapsed 11.9s, model `gpt-5.6-luna`, A=q0.20, B_Q=0.33
- lines: 3, sum a = 378.22, sum b = 430.10

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 150.31 | 168.79 | 192.0 | 0.9566666666666667 | Recover stolen bicycle from secured location, including lock | Necessary recovery and locksmith work are covered; allocated rateably within the EUR 500 mobility-equipment sub-limit. [n=3, medians=[190.0, 192.0, 205.0]] |
| 2 | 182.51 | 207.55 | 240.0 | 0.9266666666666667 | Repair theft damage to bicycle (frame and brakes) (2 pcs) | Frame and brake damage is plausibly theft-related; standard repair costs are covered, subject to the shared EUR 500 limit. [n=3, medians=[230.0, 240.0, 245.0]] |
| 3 | 45.40 | 53.76 | 65.0 | 0.7933333333333333 | Labour and sundries (flat rate) | Necessary ancillary labour and consumables are covered when supporting covered recovery or repair, allocated within the shared limit. [n=3, medians=[65.0, 65.0, 68.0]] |

## Game 5 - 2026-11-21 13:53:34 UTC
- status: **PHASE-1 fast submit 1 lines (1 sample; overwritten by final)**, elapsed 13.6s, model `gpt-5.6-luna`, A=q0.20, B_Q=0.33
- lines: 1, sum a = 950.21, sum b = 1062.13

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 950.21 | 1062.13 | 1200.0 | 0.97 | Laptop damage payment — cracked screen and lower-right-corne | Sudden external impact during evasive turn is covered; repair capped at equivalent new Mac price of €1,400. |

## Game 5 - 2026-11-21 13:53:37 UTC
- status: **submitted 1 lines**, elapsed 16.6s, model `gpt-5.6-luna`, A=q0.20, B_Q=0.33
- lines: 1, sum a = 891.91, sum b = 1025.41

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 891.91 | 1025.41 | 1200.0 | 0.9066666666666666 | Laptop damage payment — cracked screen and lower-right-corne | Sudden external impact during evasive turn is covered; repair capped at equivalent new Mac price of €1,400. [n=3, medians=[1200.0, 1200.0, 1250.0]] |
- **Result (game 5, 13:5x UTC):** net +5,937 (overall 2nd, 21,540 vs Rival-K at 22,140, gap 600). Single laptop line, a=891.91 <= t (a rival's fair bill of 1,166 proves t >= 1,166; our median 1,200), so a was about 25% under t. Two-phase submit worked (phase-1 13:53:34, final 13:53:37, 16.6s total).

## Game 6 - 2026-11-21 14:06:48 UTC
- status: **PHASE-1 fast submit 1 lines (1 sample; overwritten by final)**, elapsed 6.9s, model `gpt-5.6-luna`, A=q0.20, B_Q=0.33
- lines: 1, sum a = 457.34, sum b = 558.88

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 457.34 | 558.88 | 700.0 | 0.85 | Laptop accidental damage repair (cracked screen and lower-ri | Sudden vehicle movement caused documented screen and corner damage; repair is covered, subject to equivalent-specification pricing. |

## Game 6 - 2026-11-21 14:06:49 UTC
- status: **submitted 1 lines**, elapsed 8.5s, model `gpt-5.6-luna`, A=q0.20, B_Q=0.33
- lines: 1, sum a = 457.34, sum b = 558.88

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 457.34 | 558.88 | 700.0 | 0.8566666666666667 | Laptop accidental damage repair (cracked screen and lower-ri | Sudden vehicle movement caused documented screen and corner damage; repair is covered, subject to equivalent-specification pricing. [n=3, medians=[550.0, 700.0, 900.0]] |
- **Result (game 6, 14:0x UTC):** net +1,151 (overall 2nd, 22,691 vs Rival-K at 30,280; Rival-K made +8,140 in this game). Single laptop line, a=457.34 <= t (a rival's fair bill of 744 proves t >= 744; our median 700 from samples 550/700/900, a only 0.61x of t). 4 wrongful rejections of our bill (income 5,945) but cost 4,795: nine rival bills of 240-526 accepted, and the 744 bill wrongly rejected (b=558.88, penalty about 372). Laptop lines have now come out t >= about the median in games 2, 5, 6 (ratios 1.15/1.07, 0.97, 1.06). A wide sample spread (550-900) plus q0.20 pushes a far below the median.

## Game 7 - 2026-11-21 14:20:06 UTC
- status: **PHASE-1 fast submit 2 lines (1 sample; overwritten by final)**, elapsed 5.8s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40
- lines: 2, sum a = 784.80, sum b = 859.82

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 784.80 | 859.82 | 950.0 | 0.96 | Internal frost-burst fitting repair including thermal-imagin | Internal frost-fractured fitting and leak location are covered; thermal investigation falls within the EUR 2,500 cap. |
| 2 | 0.00 | 0.00 | 0 | 0.04 | Exterior facade frost damage repair (re-plaster and repaint) | Exterior frost peril is optional and no schedule agreement is supplied; consequential facade work is excluded without it. |

## Game 7 - 2026-11-21 14:20:07 UTC
- status: **submitted 2 lines**, elapsed 6.8s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40
- lines: 2, sum a = 778.27, sum b = 852.96

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 778.27 | 852.96 | 950.0 | 0.9366666666666666 | Internal frost-burst fitting repair including thermal-imagin | Internal frost-fractured fitting and leak location are covered; thermal investigation falls within the EUR 2,500 cap. [n=3, medians=[650.0, 950.0, 950.0]] |
| 2 | 0.00 | 0.00 | 0 | 0.02666666666666667 | Exterior facade frost damage repair (re-plaster and repaint) | Exterior frost peril is optional and no schedule agreement is supplied; consequential facade work is excluded without it. [n=3, medians=[0.0, 0.0, 0.0]] |
- **Result (game 7, 14:2x UTC):** net -2,837.69 (overall 2nd, 19,853 vs Rival-K at 32,739; Rival-K +2,459 this game). First live game on A_Q 0.30 / B_Q 0.40. Line 1 (frost-burst fitting repair): a=778.27 > t (8 of 11 rejected at 0, so t < 778; our median 950 from samples 650/950/950 was too high), income only 2,335 from the 3 teams that accepted. As reviewer we accepted all nine rival bills (449-732, b=852.96) and paid 5,172; bills near 630-730 may have been inflated. Line 2 (exterior facade) correctly 0/0. Lesson: this was an overshoot with a lenient b, the opposite of the laptop games; medians err both ways.
- [Removed 21 Nov: this note used other teams' transactions, which we do not use (fair play). Own-data calibration only.]

## Game 7 (dry run) - 2026-11-21 14:26:28 UTC
- status: **dry run, not submitted**, elapsed 6.0s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.50
- lines: 2, sum a = 695.55, sum b = 919.64

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 695.55 | 919.64 | 950.0 | 0.95 | Internal frost-burst fitting repair including thermal-imagin | Frost fracture of an internal fitting and necessary leak location are covered; leak-location sublimit applies only to that component. | price: Includes thermal-camera deployment, leak tracing, fitting replacement, materials, travel and plumbing labor. [n=3, medians=[850.0, 950.0, 952.0]] |
| 2 | 0.00 | 0.00 | 2200.0 | 0.0 | Exterior facade frost damage repair (re-plaster and repaint) | Exterior frost damage requires the optional peril, but the schedule does not show it as agreed. | price: Covers preparation, removal, patch plastering, priming, repainting, access, materials and painter labor. [n=3, medians=[1785.0, 2200.0, 2380.0]] |

## Game 8 - 2026-11-21 14:33:30 UTC
- status: **PHASE-1 fast submit 7 lines (1 sample; overwritten by final)**, elapsed 8.8s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.50
- lines: 7, sum a = 607.34, sum b = 809.98

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 162.44 | 211.54 | 214.2 | 0.98 | Disposal of shed roof timber removed from the damaged garden | Damaged shed timber is material arising; disposal is covered under clearance costs. | price: Mixed timber sorting, loading, transport and recycling allocation for one storm-damaged shed roof. [n=3, medians=[175.0, 214.2, 297.5]] |
| 2 | 52.57 | 70.42 | 71.4 | 0.98 | Disposal of the broken glass pane from the damaged shed | Broken glazing from the storm-damaged shed is insured-property material arising. | price: Small-pane glass handling, protective packaging, transport and specialist recycling charge. [n=3, medians=[55.0, 71.4, 136.9]] |
| 3 | 217.09 | 293.29 | 297.5 | 0.98 | Disposal of green waste from the storm-felled tree (branches | Storm-felled branches and foliage qualify as material arising for clearance and disposal. | price: Bulky green-waste loading, one-run transport and commercial composting or chipping charge. [n=3, medians=[260.0, 297.5, 416.5]] |
| 4 | 175.24 | 234.73 | 238.0 | 0.98 | Disposal of the tree root ball (single mass under one cubic  | Root mass under one cubic metre qualifies as material arising under clearance cover. | price: Root ball is under one cubic metre but requires heavy loading and soil-contaminated organic disposal. [n=3, medians=[190.0, 238.0, 297.5]] |
| 5 | 0.00 | 0.00 | 190.4 | 0.02 | Disposal of sieved topsoil from the churned-up ground | Topsoil is excluded ground material; no qualifying reinstatement or ground-making-good occurred. | price: Clean screened soil disposal includes loading, transport allocation and soil recycling or acceptance fees. [n=3, medians=[160.0, 190.4, 238.0]] |
| 6 | 0.00 | 0.00 | 142.8 | 0.02 | Disposal of paving grit displaced around the shed | Displaced paving grit is excluded ground material, with no qualifying reinstatement described. | price: Mineral grit requires separate weighing, transport allocation and aggregate recycling or disposal. [n=3, medians=[130.0, 142.8, 178.5]] |
| 7 | 0.00 | 0.00 | 297.5 | 0.02 | Disposal of excavated soil from the churned-up ground | Excavated soil is excluded ground material; disturbance alone does not trigger ground-works cover. | price: Excavated soil disposal varies with contamination classification, loading effort and landfill or recycling fees. [n=3, medians=[180.0, 297.5, 416.5]] |

## Game 8 - 2026-11-21 14:33:31 UTC
- status: **submitted 7 lines**, elapsed 9.2s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.50
- lines: 7, sum a = 607.34, sum b = 809.98

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 162.44 | 211.54 | 214.2 | 0.98 | Disposal of shed roof timber removed from the damaged garden | Damaged shed timber is material arising; disposal is covered under clearance costs. | price: Mixed timber sorting, loading, transport and recycling allocation for one storm-damaged shed roof. [n=3, medians=[175.0, 214.2, 297.5]] |
| 2 | 52.57 | 70.42 | 71.4 | 0.98 | Disposal of the broken glass pane from the damaged shed | Broken glazing from the storm-damaged shed is insured-property material arising. | price: Small-pane glass handling, protective packaging, transport and specialist recycling charge. [n=3, medians=[55.0, 71.4, 136.9]] |
| 3 | 217.09 | 293.29 | 297.5 | 0.98 | Disposal of green waste from the storm-felled tree (branches | Storm-felled branches and foliage qualify as material arising for clearance and disposal. | price: Bulky green-waste loading, one-run transport and commercial composting or chipping charge. [n=3, medians=[260.0, 297.5, 416.5]] |
| 4 | 175.24 | 234.73 | 238.0 | 0.98 | Disposal of the tree root ball (single mass under one cubic  | Root mass under one cubic metre qualifies as material arising under clearance cover. | price: Root ball is under one cubic metre but requires heavy loading and soil-contaminated organic disposal. [n=3, medians=[190.0, 238.0, 297.5]] |
| 5 | 0.00 | 0.00 | 190.4 | 0.02 | Disposal of sieved topsoil from the churned-up ground | Topsoil is excluded ground material; no qualifying reinstatement or ground-making-good occurred. | price: Clean screened soil disposal includes loading, transport allocation and soil recycling or acceptance fees. [n=3, medians=[160.0, 190.4, 238.0]] |
| 6 | 0.00 | 0.00 | 142.8 | 0.02 | Disposal of paving grit displaced around the shed | Displaced paving grit is excluded ground material, with no qualifying reinstatement described. | price: Mineral grit requires separate weighing, transport allocation and aggregate recycling or disposal. [n=3, medians=[130.0, 142.8, 178.5]] |
| 7 | 0.00 | 0.00 | 297.5 | 0.02 | Disposal of excavated soil from the churned-up ground | Excavated soil is excluded ground material; disturbance alone does not trigger ground-works cover. | price: Excavated soil disposal varies with contamination classification, loading effort and landfill or recycling fees. [n=3, medians=[180.0, 297.5, 416.5]] |
- **Result (game 8, 14:3x UTC):** net -2,920.86 (overall 2nd, 16,932 vs Rival-K at 34,394). First live game on the merged PR #3 split pipeline (B_Q 0.5). All four covered disposal lines overshot t (a=162, 52.6, 217, 175; 8-10 of 11 rejected at 0, income 984 in total) while the three ground-material lines were correctly zeroed. We paid 3,906 as reviewer: rival bills accepted were much lower than our medians (line 1: 68-181 vs our 214; line 2: 19-68 vs 71; line 3: 41-278 vs 298; line 4: 51-129 vs 238). t/median is below about 0.75 on all four lines. Over 17 priced lines so far, 9 overshot.

## Game 9 - 2026-11-21 14:46:50 UTC
- status: **PHASE-1 fast submit 7 lines (1 sample; overwritten by final)**, elapsed 10.1s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40
- lines: 7, sum a = 1470.02, sum b = 1636.50

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 599.07 | 664.61 | 750.0 | 0.94 | Speaker system | Surge-damaged appliance; standard-grade replacement is covered within the EUR 5,000 appliance sub-limit. |
| 2 | 0.00 | 0.00 | 0 | 0.0 | Shipping | Delivery of replacement equipment is expressly excluded as non-repair ancillary outlay. |
| 3 | 0.00 | 0.00 | 0 | 0.0 | Installation | Installing and commissioning replacement equipment are expressly excluded, regardless of necessity. |
| 4 | 870.95 | 971.89 | 1100.0 | 0.95 | TV set | Surge-damaged TV; equivalent standard-grade replacement is covered within the shared EUR 5,000 sub-limit. |
| 5 | 0.00 | 0.00 | 0 | 0.0 | Property and liability damage to electronics | Liability and service-arrangement charges are excluded, despite relating to the electronics loss. |
| 6 | 0.00 | 0.00 | 0 | 0.0 | Property and liability damage to electronics - service order | Order placement and administration under a service arrangement are expressly non-indemnifiable. |
| 7 | 0.00 | 0.00 | 0 | 0.0 | Vehicle costs | Attendance costs are excluded because the associated invoice work is wholly non-indemnifiable. |

## Game 9 - 2026-11-21 14:46:52 UTC
- status: **submitted 7 lines**, elapsed 11.6s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40
- lines: 7, sum a = 1537.25, sum b = 1740.14

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 685.95 | 779.28 | 900.0 | 0.95 | Speaker system | Surge-damaged appliance; standard-grade replacement is covered within the EUR 5,000 appliance sub-limit. [n=3, medians=[750.0, 900.0, 1100.0]] |
| 2 | 0.00 | 0.00 | 0 | 0.0 | Shipping | Delivery of replacement equipment is expressly excluded as non-repair ancillary outlay. [n=3, medians=[0.0, 0.0, 0.0]] |
| 3 | 0.00 | 0.00 | 0 | 0.0 | Installation | Installing and commissioning replacement equipment are expressly excluded, regardless of necessity. [n=3, medians=[0.0, 0.0, 0.0]] |
| 4 | 851.30 | 960.86 | 1100.0 | 0.9533333333333333 | TV set | Surge-damaged TV; equivalent standard-grade replacement is covered within the shared EUR 5,000 sub-limit. [n=3, medians=[1100.0, 1100.0, 1300.0]] |
| 5 | 0.00 | 0.00 | 0 | 0.0 | Property and liability damage to electronics | Liability and service-arrangement charges are excluded, despite relating to the electronics loss. [n=3, medians=[0.0, 0.0, 0.0]] |
| 6 | 0.00 | 0.00 | 0 | 0.0 | Property and liability damage to electronics - service order | Order placement and administration under a service arrangement are expressly non-indemnifiable. [n=3, medians=[0.0, 0.0, 0.0]] |
| 7 | 0.00 | 0.00 | 0 | 0.0 | Vehicle costs | Attendance costs are excluded because the associated invoice work is wholly non-indemnifiable. [n=3, medians=[0.0, 0.0, 0.0]] |
- **Result (game 9, 14:4x UTC):** net +650 (overall 2nd, 17,582 vs Rival-K at 43,289; Rival-K +8,895). Surge case again (speaker + TV). Line 1 speaker a=685.95 and line 4 TV a=851.30 both overshot t (5 and 6 of 11 rejected at 0); income 8,372 came from the 6 and 5 teams that accepted, cost 7,722 (rival bills 761 and 766 on line 1 were above our own overshooting a, so at least 1,527 of known inflated bills accepted). The 0.7 multiplier was NOT applied: the device regex (laptop|screen|tv|speaker|...) matched "Speaker system" / "TV set" and K_DEVICE is 1.0. Electronics other than laptops (game 1 TV+speakers, game 9) came out t < median.

## Game 10 - 2026-11-21 15:00:08 UTC
- status: **PHASE-1 fast submit 2 lines (1 sample; overwritten by final)**, elapsed 7.9s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40
- lines: 2, sum a = 706.70, sum b = 801.14

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 706.70 | 801.14 | 909.9999999999999 | 0.98 | Disposal of storm debris from the damaged shed and the felle | Storm debris and root ball under one cubic metre are covered clearance material under clause 5.2.1. |
| 2 | 0.00 | 0.00 | 0 | 0.0 | Disposal of ground material from the churned-up area (excava | Ground material disposal alone is excluded; no shed reinstatement or ground reinstatement was required. |

## Game 10 - 2026-11-21 15:00:09 UTC
- status: **submitted 2 lines**, elapsed 8.6s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40
- lines: 2, sum a = 495.21, sum b = 542.11

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 495.21 | 542.11 | 595.0 | 0.9766666666666667 | Disposal of storm debris from the damaged shed and the felle | Storm debris and root ball under one cubic metre are covered clearance material under clause 5.2.1. [n=3, medians=[760.0, 850.0, 1300.0]] |
| 2 | 0.00 | 0.00 | 0 | 0.0 | Disposal of ground material from the churned-up area (excava | Ground material disposal alone is excluded; no shed reinstatement or ground reinstatement was required. [n=3, medians=[0.0, 0.0, 0.0]] |
- **Result (game 10, 15:0x UTC):** net -764 (overall 2nd, 16,818 vs Rival-K at 44,600; Rival-J 16,008 is 810 behind us). Line 1 (disposal of storm debris and root ball) a=495.21 overshot t (9 of 11 rejected at 0, income 990 from 2 acceptors); raw median about 850 shrunk by K_OTHER 0.7 to 595, so t/median < 0.58. We paid 1,754 on seven rival bills of 125-442 (all within our b=542). Line 2 (ground material) correctly zeroed. Disposal/clearance lines (games 8 and 10) now have t/median < 0.58-0.76 on all five covered lines: 0.7 is not enough for them.

## Game 0 (dry run) - 2026-11-21 15:09:02 UTC
- status: **dry run, not submitted**, elapsed 5.6s, model `claude-opus-5-5`, A=q0.30, B_Q=0.40
- lines: 4, sum a = 273.04, sum b = 300.36

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 101.32 | 109.27 | 118.99999999999999 | 0.95 | Leak detection and opening of the bathroom wall next to the  | Covered under 2.1; two plumber hours at about 70-95 EUR net each. [n=3, medians=[170.0, 170.0, 170.0]] |
| 2 | 66.51 | 74.22 | 84.0 | 0.95 | Replacement of split copper supply pipe section, 15 mm, incl | Covered under 2.2; split copper section visible in the photo. [n=3, medians=[110.0, 120.0, 120.0]] |
| 3 | 105.21 | 116.87 | 133.0 | 0.92 | Closing the wall opening, re-plastering and re-tiling approx | Covered under 2.3; small patch with plaster and tiles, minimum-effort pricing. [n=3, medians=[170.0, 190.0, 220.0]] |
| 4 | 0.00 | 0.00 | 0 | 0.02 | Annual service and descaling of the gas boiler in the hallwa | Excluded as maintenance/descaling under 3.1; unrelated to the leak. [n=3, medians=[0.0, 0.0, 0.0]] |

## Game 10 (dry run) - 2026-11-21 15:09:30 UTC
- status: **dry run, not submitted**, elapsed 6.1s, model `claude-opus-5-5`, A=q0.30, B_Q=0.40
- lines: 2, sum a = 226.97, sum b = 261.90

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 226.97 | 261.90 | 315.0 | 0.85 | Disposal of storm debris from the damaged shed and the felle | Shed remains, tree, root mass under 1 m³ all material arising under 5.2.1(a)-(b). [n=3, medians=[450.0, 450.0, 600.0]] |
| 2 | 0.00 | 0.00 | 0 | 0.043333333333333335 | Disposal of ground material from the churned-up area (excava | Ground material excluded 5.2.1(d); standalone disposal without making good excluded 5.2.2. [n=3, medians=[0.0, 0.0, 0.0]] |

## Game 11 - 2026-11-21 15:13:32 UTC
- status: **PHASE-1 fast submit 9 lines (1 sample; overwritten by final)**, elapsed 10.7s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40
- lines: 9, sum a = 230.33, sum b = 256.93

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 0.00 | 0.00 | 0 | 0.0 | Made-to-measure replacement glass pane | Glazing is optional and no schedule agreement is provided; pane replacement otherwise directly relates to the incident. |
| 2 | 0.00 | 0.00 | 0 | 0.0 | Hole drilling | Preparatory glazing work follows the excluded pane replacement; no cover without agreed glazing peril. |
| 3 | 0.00 | 0.00 | 0 | 0.0 | Installation of the new glass into the frame | Glass refitting is related but excluded glazing work absent schedule agreement. |
| 4 | 0.00 | 0.00 | 0 | 0.0 | Disposal of broken glass | Disposal follows the excluded glazing replacement and is not separately payable. |
| 5 | 199.25 | 221.61 | 249.89999999999998 | 0.95 | Repair of dented solid-wood side table (knocked over in the  | Sudden accidental damage to insured household furniture; allowance reflects skilled wood repair and refinishing. |
| 6 | 0.00 | 0.00 | 0 | 0.0 | Touch-up of pre-existing scratches on a second cabinet (pres | Pre-existing scratches are expressly excluded and the second cabinet was not affected by the fall. |
| 7 | 31.08 | 35.32 | 41.65 | 0.85 | Vehicle costs | One attendance is payable because covered side-table repair was performed; gross German market travel allowance. |
| 8 | 0.00 | 0.00 | 0 | 0.0 | Vehicle costs – return visit | Return attendance is not separately indemnifiable absent prior insurer agreement. |
| 9 | 0.00 | 0.00 | 0 | 0.0 | Administrative flat rate | General administrative handling charge is expressly excluded as business overhead. |

## Game 11 - 2026-11-21 15:13:37 UTC
- status: **submitted 9 lines**, elapsed 15.7s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40
- lines: 9, sum a = 235.02, sum b = 259.57

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 0.00 | 0.00 | 0 | 0.049999999999999996 | Made-to-measure replacement glass pane | Glazing is optional and no schedule agreement is provided; pane replacement otherwise directly relates to the incident. [n=3, medians=[0.0, 0.0, 0.0]] |
| 2 | 0.00 | 0.00 | 0 | 0.049999999999999996 | Hole drilling | Preparatory glazing work follows the excluded pane replacement; no cover without agreed glazing peril. [n=3, medians=[0.0, 0.0, 0.0]] |
| 3 | 0.00 | 0.00 | 0 | 0.049999999999999996 | Installation of the new glass into the frame | Glass refitting is related but excluded glazing work absent schedule agreement. [n=3, medians=[0.0, 0.0, 0.0]] |
| 4 | 0.00 | 0.00 | 0 | 0.049999999999999996 | Disposal of broken glass | Disposal follows the excluded glazing replacement and is not separately payable. [n=3, medians=[0.0, 0.0, 0.0]] |
| 5 | 203.94 | 224.25 | 249.89999999999998 | 0.9466666666666667 | Repair of dented solid-wood side table (knocked over in the  | Sudden accidental damage to insured household furniture; allowance reflects skilled wood repair and refinishing. [n=3, medians=[238.0, 357.0, 357.0]] |
| 6 | 0.00 | 0.00 | 0 | 0.0 | Touch-up of pre-existing scratches on a second cabinet (pres | Pre-existing scratches are expressly excluded and the second cabinet was not affected by the fall. [n=3, medians=[0.0, 0.0, 0.0]] |
| 7 | 31.08 | 35.32 | 41.65 | 0.83 | Vehicle costs | One attendance is payable because covered side-table repair was performed; gross German market travel allowance. [n=3, medians=[41.65, 59.5, 71.0]] |
| 8 | 0.00 | 0.00 | 0 | 0.01 | Vehicle costs – return visit | Return attendance is not separately indemnifiable absent prior insurer agreement. [n=3, medians=[0.0, 0.0, 0.0]] |
| 9 | 0.00 | 0.00 | 0 | 0.0 | Administrative flat rate | General administrative handling charge is expressly excluded as business overhead. [n=3, medians=[0.0, 0.0, 0.0]] |

## Game 12 - 2026-11-21 15:26:47 UTC
- status: **PHASE-1 fast submit 3 lines (1 sample; overwritten by final)**, elapsed 7.2s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40
- lines: 3, sum a = 1163.01, sum b = 1258.19

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 631.88 | 680.12 | 735.0 | 0.97 | Floor cleaning, washing machine connection check, and remova | Escape-of-water repair; affected-floor cleaning, source check and damaged skirting replacement are necessary covered costs. |
| 2 | 531.13 | 578.07 | 630.0 | 0.98 | Moisture measurement and drying of the utility room and hall | Drying and moisture measurement are expressly covered for affected rooms; allowance includes equipment and skilled labour. |
| 3 | 0.00 | 0.00 | 0 | 0.12 | Assessment and drying of a small framed decorative print fro | Moisture-related, but ordinary movable household contents are excluded; no evidence this decorative print is particular value. |

## Game 12 - 2026-11-21 15:26:50 UTC
- status: **submitted 3 lines**, elapsed 9.6s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40
- lines: 3, sum a = 1234.66, sum b = 1344.19

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 629.46 | 678.16 | 735.0 | 0.9633333333333333 | Floor cleaning, washing machine connection check, and remova | Escape-of-water repair; affected-floor cleaning, source check and damaged skirting replacement are necessary covered costs. [n=3, medians=[950.0, 1050.0, 1350.0]] |
| 2 | 605.20 | 666.03 | 735.0 | 0.9766666666666667 | Moisture measurement and drying of the utility room and hall | Drying and moisture measurement are expressly covered for affected rooms; allowance includes equipment and skilled labour. [n=3, medians=[900.0, 1050.0, 1100.0]] |
| 3 | 0.00 | 0.00 | 0 | 0.07666666666666666 | Assessment and drying of a small framed decorative print fro | Moisture-related, but ordinary movable household contents are excluded; no evidence this decorative print is particular value. [n=3, medians=[0.0, 0.0, 0.0]] |
- **Result (game 12, leaderboard):** net +2,198 (3rd in the game; Rival-A +5,673, Rival-K +3,732). Overall now 3rd, 20,683, just behind Rival-A 21,055 (Rival-K at 49,634).
  - Line 1 (floor cleaning / skirting): a=629.46 > t, 10 of 11 rejected, income 629. t is in [423, 514) (Rival-B 514.08 was already > t, Rival-J 423.26 <= t); our median 735 was ~50% too high. Estimated miss at a~430-450: about 6,000.
  - Line 2 (moisture measurement and drying): a=605.20 <= t, 10 of 11 rejected, income 9,683 (best line). t in [605, 680) (Rival-D 680 > t).
  - Line 3 (framed print): 0/0 correct, t=0 (all other bills rejected).
  - Both covered lines got median 735 in the final 3-sample run (phase-1 single sample had 735 and 630); line 1 should have been well below line 2 on this evidence, so the sample median is noisy between sibling lines.

## Games 12, 11, 10 (dry runs, PR #4 `C2F_RND=1`, scratch worktree) - 2026-11-21 ~15:33 UTC
- Not submitted; run in a throwaway worktree of `rnd-pricing-crazy` (its own log was discarded), model `gpt-5.6-luna`. Compared with the true-t bounds from the leaderboard (out of sample: the PR's backtest only covers games 1-9).
- Game 12: line 1 a=492.56 (live 629.46 > t; t in [423,514), so likely a hit), line 2 a=382.14 (live 605.20 earned 9,683; t in [605,680), so far too low), line 3 0/0.
- Game 11: line 5 a=198.75 vs live 203.94, same as live.
- Game 10: line 1 a=510.59 vs live 495.21; t in [157,218), so still a 2.5x overshoot, no improvement.
- Verdict: mixed, not clearly better out of sample; ~2x LLM calls; PR is CONFLICTING with main. Not adopted for game 13.

## Game 11 (dry run) - 2026-11-21 15:35:39 UTC
- status: **FAILED**, elapsed 13.9s, model `gpt-6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- error: `RuntimeError('all LLM samples failed: BadRequestError("Error code: 400 - Unsupported value: \'temperature\' does not support 0.0 with this model. Only the default (1) value is supported.")')`

## Game 10 (dry run) - 2026-11-21 15:35:39 UTC
- status: **FAILED**, elapsed 13.9s, model `gpt-6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- error: `RuntimeError('all LLM samples failed: BadRequestError("Error code: 400 - Unsupported value: \'temperature\' does not support 0.5 with this model. Only the default (1) value is supported.")')`

## Game 11 (dry run) - 2026-11-21 15:35:41 UTC
- status: **FAILED**, elapsed 15.9s, model `gpt-6-sol`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- error: `RuntimeError('all LLM samples failed: BadRequestError("Error code: 400 - Unsupported value: \'temperature\' does not support 0.0 with this model. Only the default (1) value is supported.")')`

## Game 10 (dry run) - 2026-11-21 15:35:43 UTC
- status: **FAILED**, elapsed 17.6s, model `gpt-6-sol`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- error: `RuntimeError('all LLM samples failed: BadRequestError("Error code: 400 - Unsupported value: \'temperature\' does not support 0.0 with this model. Only the default (1) value is supported.")')`

## Game 12 (dry run) - 2026-11-21 15:35:46 UTC
- status: **FAILED**, elapsed 20.0s, model `gpt-6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- error: `RuntimeError('all LLM samples failed: BadRequestError("Error code: 400 - Unsupported value: \'temperature\' does not support 0.5 with this model. Only the default (1) value is supported.")')`

## Game 12 (dry run) - 2026-11-21 15:35:46 UTC
- status: **FAILED**, elapsed 20.1s, model `gpt-6-sol`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- error: `RuntimeError('all LLM samples failed: BadRequestError("Error code: 400 - Unsupported value: \'temperature\' does not support 0.0 with this model. Only the default (1) value is supported.")')`

## Game 11 (dry run) - 2026-11-21 15:35:56 UTC
- status: **dry run, not submitted**, elapsed 30.5s, model `gpt-5.6-terra`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- lines: 9, sum a = 230.90, sum b = 255.70

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 0.00 | 0.00 | 0 | 0.0 | Made-to-measure replacement glass pane | Pane cracked in fall, but glazing needs the optional peril; no agreed option is shown. [n=3, medians=[0.0, 0.0, 0.0]] calc: Not priced: cabinet glazing is excluded from accidental-damage cover without agreed glazing option. [ens base med 0.0, a/b 0.0/0.0] |
| 2 | 0.00 | 0.00 | 0 | 0.0 | Hole drilling | Plausibly needed for refitting, but follows the non-covered glazing principal item. [n=3, medians=[0.0, 0.0, 0.0]] calc: Not priced: preparatory drilling is glazing work ancillary to excluded pane replacement. [ens base med 0.0, a/b 0.0/0.0] |
| 3 | 0.00 | 0.00 | 0 | 0.0 | Installation of the new glass into the frame | Related installation work, but glass breakage is outside accidental damage without glazing cover. [n=3, medians=[0.0, 0.0, 0.0]] calc: Not priced: fitting and sealing replacement pane is excluded glazing work. [ens base med 0.0, a/b 0.0/0.0] |
| 4 | 0.00 | 0.00 | 0 | 0.0 | Disposal of broken glass | Broken glass arose from the incident, but its disposal follows the non-covered glazing item. [n=3, medians=[0.0, 0.0, 0.0]] calc: Not priced: disposal follows excluded broken glazing replacement. [ens base med 0.0, a/b 0.0/0.0] |
| 5 | 195.08 | 213.00 | 264.8 | 0.94 | Repair of dented solid-wood side table (knocked over in the  | Photo and description support a fall-related dent; local solid-wood dent repair is necessary repair work. [n=3, medians=[229.08, 264.8, 267.8]] calc: 2.5 h × EUR 65 + EUR 30 wood/finish materials = EUR 192.50 net × 1.19. [ens base med 210.0, a/b 169.41/187.19] |
| 6 | 0.00 | 0.00 | 0 | 0.0 | Touch-up of pre-existing scratches on a second cabinet (pres | Expressly pre-existing and on a different cabinet; not loss damage. [n=3, medians=[0.0, 0.0, 0.0]] calc: Not priced: admitted pre-existing scratches on an unaffected second cabinet. [ens base med 0.0, a/b 0.0/0.0] |
| 7 | 35.82 | 42.70 | 53.55 | 0.92 | Vehicle costs | One attendance is payable because the contractor performed the covered side-table repair. [n=3, medians=[47.6, 53.55, 53.6]] calc: One covered-work attendance/vehicle charge: EUR 45 net × 1.19. [ens base med 35.0, a/b 28.61/31.27] |
| 8 | 0.00 | 0.00 | 0 | 0.0 | Vehicle costs – return visit | Policy permits one attendance only; no advance approval for a return visit is stated. [n=3, medians=[0.0, 0.0, 0.0]] calc: Not priced: second attendance for same undertaking and event lacks advance insurer approval. [ens base med 0.0, a/b 0.0/0.0] |
| 9 | 0.00 | 0.00 | 0 | 0.0 | Administrative flat rate | Expressly excluded business-operation and administrative charge under 7.1.8(b). [n=3, medians=[0.0, 0.0, 0.0]] calc: Not priced: administrative/processing flat rate is not a repair or replacement cost. [ens base med 0.0, a/b 0.0/0.0] |

## Game 10 (dry run) - 2026-11-21 15:35:57 UTC
- status: **dry run, not submitted**, elapsed 31.6s, model `gpt-5.6-terra`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- lines: 2, sum a = 334.94, sum b = 360.91

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 334.94 | 360.91 | 339.15 | 0.9466666666666667 | Disposal of storm debris from the damaged shed and the felle | Storm debris and sub-1m³ root ball are insured material arising; one shared haulage charge allowed. [n=3, medians=[220.0, 339.15, 958.0]] calc: 4 disposal units × €190 net + one €45 haulage net, ×1.19 [ens base med 454.99999999999994, a/b 388.34/418.34] |
| 2 | 0.00 | 0.00 | 0 | 0.01 | Disposal of ground material from the churned-up area (excava | Ground material is excluded unless ancillary to reinstatement with the ground made good in the same work. [n=3, medians=[0.0, 0.0, 0.0]] calc: Excluded standalone ground-material disposal; no reinstatement or making-good work described. [ens base med 0.0, a/b 0.0/0.0] |

## Game 10 (dry run) - 2026-11-21 15:35:58 UTC
- status: **dry run, not submitted**, elapsed 32.7s, model `gpt-5.6-sol`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- lines: 2, sum a = 262.09, sum b = 282.14

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 262.09 | 282.14 | 220.15 | 0.98 | Disposal of shed debris, tree green waste and root ball unde | Storm-created shed and vegetal debris, including root mass under 1 m³, is indemnifiable. [n=3, medians=[214.2, 220.15, 273.7]] calc: 4 disposal units × €35 net + one €45 net haulage = €185 net × 1.19 [ens base med 420.0, a/b 359.46/388.32] |
| 2 | 0.00 | 0.00 | 0 | 0.01 | Disposal of excavated soil, sieved topsoil and displaced pav | Ground-material disposal alone is excluded without necessary reinstatement and making good under 5.2.2. [n=3, medians=[0.0, 0.0, 0.0]] calc: Standalone disposal of ground material excluded; no insured reinstatement or associated making-good stated. [ens base med 0.0, a/b 0.0/0.0] |

## Game 12 (dry run) - 2026-11-21 15:35:59 UTC
- status: **dry run, not submitted**, elapsed 33.6s, model `gpt-5.6-sol`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- lines: 3, sum a = 1254.98, sum b = 1368.09

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 656.77 | 717.69 | 750.0 | 0.95 | Floor cleaning, connection check, and replacement of damaged | Affected-surface cleaning, source investigation and replacement of damaged building components are insured repair work. [n=3, medians=[630.7, 750.0, 773.5]] calc: 7 h × €70 + €100 skirting/consumables + €40 call-out = €630 net × 1.19 [ens base med 840.0, a/b 689.55/756.13] |
| 2 | 598.21 | 650.40 | 559.0 | 0.95 | Moisture measurement and drying of utility-room and hallway  | Measurement and drying of both water-affected rooms are necessary insured preparatory measures. [n=3, medians=[511.7, 559.0, 565.25]] calc: 4 h × €70 + €150 drying-unit hire + €40 call-out = €470 net × 1.19 [ens base med 909.9999999999999, a/b 753.18/824.88] |
| 3 | 0.00 | 0.00 | 0 | 0.31 | Assessment and drying of one small framed decorative hallway | Moisture-related, but ordinary decorative contents do not qualify for the special conservation-cost extension. [n=3, medians=[0.0, 0.0, 190.4]] calc: €0; ordinary furniture-store poster and frame are uninsured household contents, not an individual item of particular val [ens base med 133.0, a/b 103.63/115.56] |

## Game 12 (dry run) - 2026-11-21 15:36:00 UTC
- status: **dry run, not submitted**, elapsed 34.5s, model `gpt-5.6-terra`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- lines: 3, sum a = 765.91, sum b = 830.53

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 411.50 | 445.67 | 452.2 | 0.9566666666666667 | Floor cleaning, washing machine connection check, and remova | Escape from washing-machine hose; affected floors and skirting shown/described. One call-out; connection check is necessary source investigation. [n=3, medians=[402.0, 452.2, 452.2]] calc: 4 h × €65 + €80 skirting/materials + €40 call-out = €380 net × 1.19 [ens base med 525.0, a/b 437.02/476.34] |
| 2 | 354.41 | 384.86 | 339.15 | 0.9533333333333333 | Moisture measurement and drying of the utility room and hall | Necessary moisture measurement and drying of the two water-affected rooms; drying equipment and skilled labour are expressly covered ancillary work. [n=3, medians=[321.0, 339.15, 410.55]] calc: 2 h × €65 + €40 call-out + drying unit €115 = €285 net × 1.19 [ens base med 525.0, a/b 433.07/474.3] |
| 3 | 0.00 | 0.00 | 0 | 0.0 | Assessment and drying of a small framed decorative print fro | Moisture exposure is plausible, but the print is movable household contents, not insured building property or a qualifying particular-value item. [n=3, medians=[0.0, 0.0, 0.0]] calc: Uninsured household decorative print; policy payout €0. [ens base med 0.0, a/b 0.0/0.0] |

## Game 11 (dry run) - 2026-11-21 15:36:05 UTC
- status: **dry run, not submitted**, elapsed 39.7s, model `gpt-5.6-sol`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- lines: 9, sum a = 205.04, sum b = 226.09

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 0.00 | 0.00 | 0 | 0.016666666666666666 | Made-to-measure replacement glass pane | Cracked pane is related, but optional glazing cover is not evidenced in the schedule. [n=3, medians=[0.0, 0.0, 0.0]] calc: 1 pane; glazing peril not shown as agreed, so payable fair value €0. [ens base med 0.0, a/b 0.0/0.0] |
| 2 | 0.00 | 0.00 | 0 | 0.016666666666666666 | Hole drilling | Related preparatory glazing work, expressly excluded when optional glazing peril is not agreed. [n=3, medians=[0.0, 0.0, 0.0]] calc: 1 drilling operation; ancillary glazing work follows excluded replacement pane, payable €0. [ens base med 0.0, a/b 0.0/0.0] |
| 3 | 0.00 | 0.00 | 0 | 0.016666666666666666 | Installation of the new glass into the frame | Installation is related but excluded with the cabinet pane under sections 3.5 and 7.1.11. [n=3, medians=[0.0, 0.0, 0.0]] calc: 1 installation; fitting is ancillary glazing work and follows the non-covered pane, payable €0. [ens base med 0.0, a/b 0.0/0.0] |
| 4 | 0.00 | 0.00 | 0 | 0.016666666666666666 | Disposal of broken glass | Broken-glass disposal is related but expressly follows the excluded glazing work. [n=3, medians=[0.0, 0.0, 0.0]] calc: 1 pane disposal; disposal follows the non-covered glazing principal item, payable €0. [ens base med 0.0, a/b 0.0/0.0] |
| 5 | 169.39 | 183.51 | 178.5 | 0.9633333333333333 | Repair of dented solid-wood side table | The fall suddenly dented insured household furniture; localized joinery repair is reasonable. [n=3, medians=[172.55, 178.5, 217.18]] calc: 2 h × €65 + €20 materials = €150 net; ×1.19 = €178.50 gross. [ens base med 224.0, a/b 186.88/204.0] |
| 6 | 0.00 | 0.00 | 0 | 0.0 | Touch-up of pre-existing scratches on a second cabinet | Scratches pre-dated the incident and treatment is expressly excluded. [n=3, medians=[0.0, 0.0, 0.0]] calc: Pre-existing scratch treatment is excluded; payable fair value €0. [ens base med 0.0, a/b 0.0/0.0] |
| 7 | 35.65 | 42.58 | 47.6 | 0.9466666666666667 | Vehicle costs | One attendance is payable because covered table repair occurred during the contractor’s visit. [n=3, medians=[47.6, 47.6, 47.6]] calc: One permitted attendance at €40 net ×1.19 = €47.60 gross. [ens base med 38.5, a/b 31.34/34.4] |
| 8 | 0.00 | 0.00 | 0 | 0.016666666666666666 | Vehicle costs – return visit | Return attendance is not indemnified without advance insurer agreement. [n=3, medians=[0.0, 0.0, 0.0]] calc: Second attendance by same contractor; no prior insurer approval stated, payable €0. [ens base med 0.0, a/b 0.0/0.0] |
| 9 | 0.00 | 0.00 | 0 | 0.0 | Administrative flat rate | General administrative and processing charges are not repair or replacement costs. [n=3, medians=[0.0, 0.0, 0.0]] calc: Administrative surcharge is expressly non-indemnifiable under 7.1.8(b); payable €0. [ens base med 0.0, a/b 0.0/0.0] |

## Game 13 - 2026-11-21 15:40:18 UTC
- status: **PHASE-1 fast submit 4 lines (1 sample; overwritten by final)**, elapsed 17.3s, model `gpt-5.6-terra`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- lines: 4, sum a = 97.70, sum b = 107.54

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 97.70 | 107.54 | 118.99999999999999 | 0.97 | Disposal of shed roof timber and the broken glass pane from  | Storm-damaged shed materials are insured material arising; reasonable disposal cost including VAT. |
| 2 | 0.00 | 0.00 | 0 | 0.02 | Combined storm-clearance load: felled-tree green waste, tree | Combined line includes excluded over-1m³ root mass and soil; entire position fails 7.1.10. |
| 3 | 0.00 | 0.00 | 0 | 0.02 | Disposal of displaced paving grit | Ground material disposal alone is excluded; no associated insured-property reinstatement or ground make-good occurred. |
| 4 | 0.00 | 0.00 | 0 | 0.02 | Disposal of sieved topsoil from the churned-up ground | Topsoil is excluded ground material; standalone clearance without reinstatement is not indemnifiable. |

## Game 13 - 2026-11-21 15:40:24 UTC
- status: **submitted 4 lines**, elapsed 22.7s, model `gpt-5.6-terra`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- lines: 4, sum a = 52.08, sum b = 62.39

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 52.08 | 62.39 | 25.0 | 0.98 | Disposal of shed roof timber and the broken glass pane from  | Damaged shed components are insured material arising; disposal is covered. [n=3, medians=[21.0, 25.0, 41.65]] calc: 1 timber disposal load €30 + 1 glass pane €5 net; ×1.19. [ens base med 154.0, a/b 125.65/138.73] |
| 2 | 0.00 | 0.00 | 0 | 0.01 | Combined storm-clearance load: felled-tree green waste, the  | Combined position fails: oversized root mass and soil are non-indemnifiable; components cannot be separated. [n=3, medians=[0.0, 0.0, 0.0]] calc: Combined line includes root mass over 1 m³ and soil; indemnity €0. [ens base med 0.0, a/b 0.0/0.0] |
| 3 | 0.00 | 0.00 | 0 | 0.01 | Disposal of displaced paving grit | Paving grit is ground material; no foundation or surface reinstatement occurred. [n=3, medians=[0.0, 0.0, 0.0]] calc: Standalone ground-material disposal; no qualifying reinstatement; indemnity €0. [ens base med 0.0, a/b 0.0/0.0] |
| 4 | 0.00 | 0.00 | 0 | 0.01 | Disposal of sieved topsoil from the churned-up ground | Topsoil is excluded ground material absent ancillary covered reinstatement and making-good. [n=3, medians=[0.0, 0.0, 0.0]] calc: Standalone ground-material disposal; no qualifying reinstatement; indemnity €0. [ens base med 0.0, a/b 0.0/0.0] |
- **Result (game 13, leaderboard; first game on terra + RND ensemble):** net +183 (small game: one covered line). Overall back to 2nd, 20,866 vs Rival-A 20,488; Rival-K at 49,833. Timing fine: phase 1 at 17.3s, final at 22.7s.
  - Line 1 (shed/glass disposal): a=52.08 <= t, all 11 accepted, income 573. t in [68, 90) (Rival-D/Rival-J/Rival-H 67-84 were <= t, Rival-B 89.96 > t). a was ~25% too low (best a ~68-85 would have paid ~900-1,100). Ensemble medians: samples [21, 25, 41.65]; phase-1 single sample median was 119, so the two prompts disagree a lot here.
  - Lines 2-4: 0/0 correct (t=0, every rival bill rejected).
  - Insurer side: b=62.39 rejected 10 of 11 bills on line 1 and cost 390 in wrongful-reject payouts (bills 67-165); b too low for this line.
  - Takeaway: ensemble/terra priced low here (safe, but left ~400 and paid ~390 on b). One game only; not enough to judge.

## Game 14 - 2026-11-21 15:53:32 UTC
- status: **PHASE-1 fast submit 4 lines (1 sample; overwritten by final)**, elapsed 12.4s, model `gpt-5.6-terra`, A=q0.30, B_Q=0.50, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- lines: 4, sum a = 196.71, sum b = 233.06

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 23.08 | 27.76 | 28.0 | 0.98 | Hole drilling | Necessary hardware preparation for the made-to-measure replacement pane; glazing cover agreed. |
| 2 | 65.99 | 76.72 | 77.0 | 0.99 | Installation of the new glass into the frame | Necessary fitting and sealing work for the broken cabinet-door glazing. |
| 3 | 84.91 | 101.08 | 101.5 | 0.99 | Made-to-measure replacement glass pane | Cracked furniture glass is covered; standard equivalent custom-cut pane, including VAT. |
| 4 | 22.73 | 27.50 | 28.0 | 0.96 | Vehicle costs | One attendance charge is payable because indemnifiable glazing work was performed. |

## Game 14 - 2026-11-21 15:53:37 UTC
- status: **submitted 4 lines**, elapsed 16.7s, model `gpt-5.6-terra`, A=q0.30, B_Q=0.50, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- lines: 4, sum a = 231.56, sum b = 277.33

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 22.29 | 27.87 | 31.0 | 0.98 | Hole drilling | Necessary preparatory glazing work for the replacement pane; no separate call-out allocated. [n=3, medians=[23.0, 31.0, 41.65]] calc: 1 × 0.30 labour h × EUR 65 net × 1.19; drilled hardware mounting hole. [ens base med 22.4, a/b 18.46/22.21] |
| 2 | 70.32 | 85.85 | 89.0 | 0.9833333333333333 | Installation of the new glass into the frame | Fitting and sealing the replacement cabinet glazing is expressly included glazing work. [n=3, medians=[65.0, 89.0, 101.15]] calc: 1 × (0.75 labour h × EUR 65 net + EUR 6 sealing sundries) × 1.19. [ens base med 73.5, a/b 63.89/73.26] |
| 3 | 106.74 | 124.03 | 142.8 | 0.99 | Made-to-measure replacement glass pane | Image and description support one cracked cabinet-door pane; standard-grade equivalent only. [n=3, medians=[101.0, 142.8, 149.0]] calc: 1 custom standard furniture-glass pane, EUR 125 net fabrication/material × 1.19. [ens base med 108.5, a/b 91.42/108.07] |
| 4 | 32.21 | 39.58 | 48.0 | 0.9733333333333333 | Vehicle costs | One attendance is indemnifiable because covered glazing work was performed during the visit. [n=3, medians=[47.6, 48.0, 48.0]] calc: One attendance/vehicle charge: EUR 40 net × 1.19, capped at customary single-visit charge. [ens base med 29.4, a/b 24.98/29.02] |
- **Result (game 14, leaderboard; terra + RND, B_Q 0.50):** net -486 (rank 2nd-last among active teams in the game; Rival-K +738). Overall still 2nd, 20,380 vs Rival-A 19,334; Rival-K at 50,570. Timing fine (phase 1 12.4s, final 16.7s).
  - Income 1,006 vs paid as insurer 1,492. We billed above t on lines 2-4 and were rejected by 5-9 of 11: line 2 a=70.32 (t in about [23, 26)), line 3 a=106.74 (t in [42, 64)), line 4 a=32.21 (t in [13, 16)). Line 1 a=22.29 <= t (t >= 64, 5 of 11 accepted, 312). Our medians (31/89/143/48) were 2-3x too high on three of four lines.
  - Insurer side with B_Q 0.50: we rejected 11 of 44 bills (game 13: 10 of 11 on its one line) and paid 1,492 in total; many accepted rival bills were above t (e.g. line 3 rival a=64-128 accepted by us at b=124). One game only, so the b change is neither proven good nor bad.
  - Takeaway: glazing case with tiny t; the model overestimated each item 2-3x while the first game on the ensemble underestimated. Estimates are very noisy per game; ensemble does not remove the overshoot risk.

## Game 15 - 2026-11-21 16:06:52 UTC
- status: **PHASE-1 fast submit 7 lines (1 sample; overwritten by final)**, elapsed 11.3s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- lines: 7, sum a = 1102.85, sum b = 1263.06

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 505.94 | 570.10 | 665.0 | 0.9 | Speaker system (surge damaged) | Physically surge-damaged appliance; standard-grade replacement covered within shared EUR 5,000 appliance sub-limit. |
| 2 | 0.00 | 0.00 | 0 | 0.0 | Shipping | Replacement delivery is related but expressly excluded as carriage, freight, delivery or transport. |
| 3 | 0.00 | 0.00 | 0 | 0.0 | Installation | Putting replacement equipment into service is expressly excluded, regardless of damaged equipment replacement. |
| 4 | 596.91 | 692.96 | 840.0 | 0.9 | TV set | Physically surge-damaged appliance; equivalent standard-grade replacement covered within shared EUR 5,000 sub-limit. |
| 5 | 0.00 | 0.00 | 0 | 0.0 | Property and liability damage to electronics | Property/liability arrangement is service or liability cover, not indemnifiable physical repair cost. |
| 6 | 0.00 | 0.00 | 0 | 0.0 | Property and liability damage to electronics - service order | Order placement under an excluded service arrangement is expressly non-indemnifiable. |
| 7 | 0.00 | 0.00 | 0 | 0.0 | Vehicle costs | Attendance charge is excluded because the same invoice contains no indemnifiable underlying work. |

## Game 15 - 2026-11-21 16:06:56 UTC
- status: **submitted 7 lines**, elapsed 15.4s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- lines: 7, sum a = 1147.30, sum b = 1274.84

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 572.71 | 629.78 | 750.0 | 0.9433333333333334 | Speaker system (surge damaged) | Physical surge damage is established; standard-grade replacement is covered within the €5,000 appliance sub-limit. [n=3, medians=[595.0, 750.0, 1190.0]] calc: 1 x €630 net standard-grade speaker system x 1.19 = €749.70 gross [ens base med 665.0, a/b 514.45/576.89] |
| 2 | 0.00 | 0.00 | 0 | 0.0 | Shipping | Shipping replacement equipment is expressly non-indemnifiable, despite relating to the replacement. [n=3, medians=[0.0, 0.0, 0.0]] calc: 1 shipping charge; replacement-property transport is excluded under clause 7.1.8(b) [ens base med 0.0, a/b 0.0/0.0] |
| 3 | 0.00 | 0.00 | 0 | 0.0 | Installation | Installation or commissioning of replacement equipment is expressly excluded. [n=3, medians=[0.0, 0.0, 0.0]] calc: 1 hour installation; replacement-property installation is excluded under clause 7.1.8(c) [ens base med 0.0, a/b 0.0/0.0] |
| 4 | 574.59 | 645.06 | 655.0 | 0.9433333333333334 | TV set | Physical surge damage is established; standard-grade replacement is covered within the €5,000 appliance sub-limit. [n=3, medians=[650.0, 655.0, 714.0]] calc: 1 x €546 net standard-grade TV x 1.19 = €649.74 gross [ens base med 840.0, a/b 609.48/703.28] |
| 5 | 0.00 | 0.00 | 0 | 0.0 | Property and liability damage to electronics | Liability and ongoing service arrangements are outside this physical-damage policy. [n=3, medians=[0.0, 0.0, 0.0]] calc: 1 service arrangement; ongoing property/liability service is excluded under clauses 3.1.4 and 3.1.5 [ens base med 0.0, a/b 0.0/0.0] |
| 6 | 0.00 | 0.00 | 0 | 0.0 | Property and liability damage to electronics - service order | Placing or administering a service arrangement is expressly excluded. [n=3, medians=[0.0, 0.0, 0.0]] calc: 1 service-order charge; order administration is excluded under clauses 3.1.5 and 7.1.8(f) [ens base med 0.0, a/b 0.0/0.0] |
| 7 | 0.00 | 0.00 | 0 | 0.0 | Vehicle costs | Technician only checked safe wiring; no indemnifiable repair was performed, so attendance is excluded. [n=3, medians=[0.0, 0.0, 0.0]] calc: 1 vehicle attendance charge; underlying inspection is non-indemnifiable, so attendance is excluded under clause 7.1.8(d) [ens base med 0.0, a/b 0.0/0.0] |
- **Result (game 15, leaderboard; luna + RND, B_Q 0.40):** net +1,172 (2nd in the game; Rival-K +4,581, Rival-C +6,541 on a different split). Overall 2nd, 21,552 vs Rival-J 18,960; Rival-K at 55,151. Income 9,192, paid as insurer 8,020.
  - Line 4 (TV set): a=574.59 <= t, t in [586, 602) (Rival-C 586.29 <= t, Rival-A 601.94 > t). 8 of 11 rejected, income 8,619: near-optimal.
  - Line 1 (speaker system): a=572.71 > t, t in [389, 525) (Rival-D 525 > t). Median 750 was ~50% too high (same pattern as the surge case in game 1). Income only 573, and as insurer we paid 2,871 on the line-1 bills.
  - Lines 2, 3, 5, 6, 7 (shipping, installation, liability, service order, vehicle): 0/0, correct exclusions.

## Game 16 - 2026-11-21 16:20:13 UTC
- status: **PHASE-1 fast submit 16 lines (1 sample; overwritten by final)**, elapsed 12.7s, model `gpt-5.6-luna`, A=q0.20, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- lines: 16, sum a = 331.32, sum b = 422.27

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 29.14 | 37.11 | 41.65 | 0.97 | Filling valve (internal frost-burst fitting), 1 pcs | Internal frost-fractured fitting is covered on like-for-like replacement. |
| 2 | 13.98 | 18.19 | 20.825 | 0.94 | Connection hose, 1 pcs | Connection element renewed with the fractured fitting is covered. |
| 3 | 156.97 | 184.61 | 199.92000000000002 | 0.96 | Senior installer hours, 3 hrs | Three hours is plausible for fitting replacement and associated plumbing work. |
| 4 | 14.09 | 20.41 | 24.990000000000002 | 0.86 | Auxiliary and cleaning material, 1 flat rate | Actual consumables are covered; excessive or unitemised business overhead is not. |
| 5 | 16.98 | 21.81 | 24.990000000000002 | 0.82 | Vehicle costs, 1 flat rate | One attendance is covered, with a reasonable local travel charge. |
| 6 | 100.16 | 140.14 | 166.6 | 0.94 | Thermal imaging camera (leak detection), 1 flat rate | Thermal imaging is covered leak location after the internal fitting failure. |
| 7 | 0.00 | 0.00 | 0 | 0.0 | Facade water and frost damage, 1 pcs | Facade frost and weathering damage is expressly excluded, regardless of concurrent plumbing loss. |
| 8 | 0.00 | 0.00 | 0 | 0.0 | Loose plaster, 1 pcs | Loose exterior plaster results from excluded frost/weathering damage. |
| 9 | 0.00 | 0.00 | 0 | 0.0 | Base plaster, 1 pcs | Replacing facade base plaster is excluded external-surface restoration. |
| 10 | 0.00 | 0.00 | 0 | 0.0 | Additional work, 1 pcs | Unspecified facade additional work cannot be allocated to covered pipe damage. |
| 11 | 0.00 | 0.00 | 0 | 0.0 | Newly plastered substrate, 1 pcs | Substrate reforming beneath excluded exterior-surface damage is expressly excluded. |
| 12 | 0.00 | 0.00 | 0 | 0.0 | Facade paint (4 coats), 1 pcs | Four-coat facade recoating is excluded and exceeds like-for-like repair. |
| 13 | 0.00 | 0.00 | 0 | 0.0 | Drying, 1 pcs | Drying relates to excluded facade moisture/frost damage, not the covered fitting. |
| 14 | 0.00 | 0.00 | 0 | 0.0 | Priming, 1 pcs | Priming is ancillary to excluded facade-surface restoration. |
| 15 | 0.00 | 0.00 | 0 | 0.0 | Painter hours, 5 hrs | Painter labour addresses excluded exterior plaster and paint damage. |
| 16 | 0.00 | 0.00 | 0 | 0.0 | Flat rate, 1 pcs | Flat-rate facade charge is excluded; underlying painting work is not indemnifiable. |

## Game 16 - 2026-11-21 16:20:18 UTC
- status: **submitted 16 lines**, elapsed 17.9s, model `gpt-5.6-luna`, A=q0.20, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- lines: 16, sum a = 345.94, sum b = 439.05

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 30.16 | 38.90 | 41.65 | 0.9733333333333333 | Filling valve (internal frost-burst fitting) | Frost-fractured internal fitting is covered on a like-for-like basis. [n=3, medians=[29.75, 41.65, 41.65]] calc: 1 unit x EUR 25 net x 1.19 VAT [ens base med 41.65, a/b 28.93/37.02] |
| 2 | 14.49 | 19.59 | 21.42 | 0.9266666666666666 | Connection hose | Connection hose renewal is ancillary to the covered failed fitting. [n=3, medians=[21.42, 21.42, 23.8]] calc: 1 unit x EUR 18 net x 1.19 VAT [ens base med 24.5, a/b 14.55/20.45] |
| 3 | 166.24 | 197.28 | 232.05 | 0.9533333333333333 | Senior installer hours | Three hours is plausible for fitting renewal and associated plumbing work. [n=3, medians=[232.05, 232.05, 232.05]] calc: 3 hours x EUR 65 net/hour x 1.19 VAT [ens base med 199.92000000000002, a/b 152.57/182.15] |
| 4 | 10.54 | 15.62 | 17.85 | 0.9033333333333333 | Auxiliary and cleaning material | Necessary consumables and cleaning for the covered repair are indemnifiable. [n=3, medians=[17.85, 17.85, 17.85]] calc: 1 flat rate x EUR 15 net consumables x 1.19 VAT [ens base med 21.0, a/b 11.31/16.88] |
| 5 | 26.18 | 34.98 | 47.6 | 0.91 | Vehicle costs | One attendance is covered for the plumbing work; no duplicate visit assumed. [n=3, medians=[47.6, 47.6, 47.6]] calc: 1 attendance x EUR 40 net vehicle charge x 1.19 VAT [ens base med 31.499999999999996, a/b 19.29/26.5] |
| 6 | 98.33 | 132.68 | 142.8 | 0.9366666666666666 | Thermal imaging camera (leak detection) | Thermal imaging is covered leak location after a covered internal fitting failure; within EUR 2,500 cap. [n=3, medians=[142.8, 142.8, 261.8]] calc: 1 leak-location service x EUR 120 net x 1.19 VAT [ens base med 168.0, a/b 101.35/141.48] |
| 7 | 0.00 | 0.00 | 0 | 0.0 | Facade water and frost damage | Exterior plaster damage from frost/weathering is expressly excluded. [n=3, medians=[0.0, 0.0, 0.0]] calc: No payable amount: exterior-surface frost/weathering damage excluded [ens base med 0.0, a/b 0.0/0.0] |
| 8 | 0.00 | 0.00 | 0 | 0.0 | Loose plaster | Removal of loose plaster consequential to excluded facade damage is excluded. [n=3, medians=[0.0, 0.0, 0.0]] calc: No payable amount: removal of excluded loose exterior surface material [ens base med 0.0, a/b 0.0/0.0] |
| 9 | 0.00 | 0.00 | 0 | 0.0 | Base plaster | Base-plaster renewal falls within the external-surface exclusion. [n=3, medians=[0.0, 0.0, 0.0]] calc: No payable amount: substrate renewal for excluded exterior-surface damage [ens base med 0.0, a/b 0.0/0.0] |
| 10 | 0.00 | 0.00 | 0 | 0.0 | Additional work | Vague additional work is not shown as a covered repair item. [n=3, medians=[0.0, 0.0, 0.0]] calc: No payable amount: unspecified additional work cannot be allocated to covered damage [ens base med 0.0, a/b 0.0/0.0] |
| 11 | 0.00 | 0.00 | 0 | 0.0 | Newly plastered substrate | Substrate preparation and re-forming are expressly excluded for weathering damage. [n=3, medians=[0.0, 0.0, 0.0]] calc: No payable amount: re-forming excluded facade substrate [ens base med 0.0, a/b 0.0/0.0] |
| 12 | 0.00 | 0.00 | 0 | 0.0 | Facade paint (4 coats) | Facade coating is excluded, including all successive coats and uniform appearance work. [n=3, medians=[0.0, 0.0, 0.0]] calc: No payable amount: renewal coating of excluded external surface [ens base med 0.0, a/b 0.0/0.0] |
| 13 | 0.00 | 0.00 | 0 | 0.0 | Drying | Drying is excluded where the underlying external-surface damage is excluded. [n=3, medians=[0.0, 0.0, 0.0]] calc: No payable amount: drying of substrate affected by excluded facade damage [ens base med 0.0, a/b 0.0/0.0] |
| 14 | 0.00 | 0.00 | 0 | 0.0 | Priming | Priming is expressly excluded as ancillary work to excluded surface renewal. [n=3, medians=[0.0, 0.0, 0.0]] calc: No payable amount: priming for excluded facade coating work [ens base med 0.0, a/b 0.0/0.0] |
| 15 | 0.00 | 0.00 | 0 | 0.0 | Painter hours | Labour for excluded external-surface work is not indemnifiable. [n=3, medians=[0.0, 0.0, 0.0]] calc: No payable amount: painter labour attributable to excluded facade repairs [ens base med 0.0, a/b 0.0/0.0] |
| 16 | 0.00 | 0.00 | 0 | 0.0 | Flat rate | Ancillary charges follow the excluded facade work and are not covered. [n=3, medians=[0.0, 0.0, 0.0]] calc: No payable amount: ancillary flat rate for excluded facade work [ens base med 0.0, a/b 0.0/0.0] |
- **Result (game 16, leaderboard; luna + RND, A_Q 0.20 (first game), B_Q 0.40):** net -947. Income 3,056, paid as insurer 3,917. Overall still 2nd, 20,605 vs Rival-J 19,424; Rival-K at 57,014 (+1,863 this game). Final submit 17.9s.
  - 16-line invoice; lines 7-16 (frost/facade exclusions) correctly 0/0.
  - Line 3 (installer hours): a=166.24 <= t but t >= 274 (Rival-I 274.18 <= t, rivals 200-255 all fine); we left about 2,000 on the table, and b=197.28 rejected 9 of 11 bills that were at or below t, costing 3,252 in payouts. This is the biggest loss and is a b problem plus a too-low median (232), not an overshoot.
  - Lines 1, 2, 4, 5: a within or just under t but at the low end of the range (line 1 t in [40.7, 55), our 30.16 accepted by all 11). Lower A_Q 0.20 priced below most rivals everywhere, so income stayed small.
  - Takeaway: A_Q 0.20 produced no overshoots but also no big hits; game 16 is one game and does not refute the backtest, but the cost of under-pricing showed up clearly. calibrate.py: 40 priced lines, 50% overshot t, rms log error 0.40.

## Game 12 (dry run) - 2026-11-21 16:23:59 UTC
- status: **dry run, not submitted**, elapsed 7.7s, model `claude-opus-5-5`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- lines: 3, sum a = 798.05, sum b = 883.31

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 363.37 | 402.12 | 500.0 | 0.8933333333333333 | Floor cleaning, washing machine connection check, removal an | Escape of water from hose; cleaning, source check and skirting replacement are covered repair costs. [n=3, medians=[480.0, 500.0, 520.0]] calc: Approx. 5 h x 60 = 300 + skirting ~12 m material 80 + call-out 40 = 420 net x1.19 [ens base med 420.0, a/b 324.74/363.35] |
| 2 | 434.68 | 481.19 | 450.0 | 0.9133333333333333 | Moisture measurement and drying of utility room and hallway  | Drying and moisture measurement covered under 7.1.7(b). [n=3, medians=[450.0, 450.0, 600.0]] calc: Measurement 2 h x 65 = 130 + dryer rental 7 days x 25 = 175 + call-out 45 = 350 net x1.19 [ens base med 665.0, a/b 519.73/579.32] |
| 3 | 0.00 | 0.00 | 0 | 0.05 | Assessment and drying of small framed decorative print from  | Household contents not insured; furniture-store poster print is not an item of particular value. [n=3, medians=[0.0, 0.0, 0.0]] calc: Contents item, not of particular value; mass-produced print excluded from 5.2.6 [ens base med 0.0, a/b 0.0/0.0] |

## Game 15 (dry run) - 2026-11-21 16:24:01 UTC
- status: **dry run, not submitted**, elapsed 9.7s, model `claude-opus-5-5`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- lines: 7, sum a = 780.38, sum b = 916.55

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 336.29 | 400.59 | 600.0 | 0.85 | Speaker system (surge damaged) | Surge-damaged appliance covered under 2.3.3; standard-grade equivalent only (7.1.9). [n=3, medians=[500.0, 600.0, 750.0]] calc: Standard-grade speaker system replacement ~500 net x1.19 ≈ 600; within 5,000 appliance sub-limit [ens base med 420.0, a/b 277.73/332.72] |
| 2 | 0.00 | 0.00 | 0 | 0.03666666666666667 | Shipping | Delivery of replacement property is not a repair cost. [n=3, medians=[0.0, 0.0, 0.0]] calc: Excluded under 7.1.8(b) [ens base med 0.0, a/b 0.0/0.0] |
| 3 | 0.00 | 0.00 | 0 | 0.03666666666666667 | Installation | Fitting and setup of replacement property is excluded. [n=3, medians=[0.0, 0.0, 0.0]] calc: Excluded under 7.1.8(c) [ens base med 0.0, a/b 0.0/0.0] |
| 4 | 444.09 | 515.96 | 700.0 | 0.85 | TV set | Surge-damaged TV covered, limited to standard-grade equivalent. [n=3, medians=[650.0, 700.0, 750.0]] calc: Current standard 55in TV ~600 net x1.19 ≈ 700; within sub-limit [ens base med 560.0, a/b 377.51/448.46] |
| 5 | 0.00 | 0.00 | 0 | 0.05 | Property and liability damage to electronics | Liability-bundled arrangement charge excluded in its entirety. [n=3, medians=[0.0, 0.0, 0.0]] calc: Bundled liability/arrangement charge, not separately itemised; excluded under 3.1.4/3.1.5 [ens base med 0.0, a/b 0.0/0.0] |
| 6 | 0.00 | 0.00 | 0 | 0.03 | Property and liability damage to electronics - service order | Service order under an arrangement is not indemnifiable. [n=3, medians=[0.0, 0.0, 0.0]] calc: Order-placing charge excluded under 7.1.8(f) [ens base med 0.0, a/b 0.0/0.0] |
| 7 | 0.00 | 0.00 | 0 | 0.05 | Vehicle costs | Attendance charge on an invoice with no indemnifiable work. [n=3, medians=[0.0, 0.0, 0.0]] calc: No indemnifiable work on the invoice, so excluded under 7.1.8(d) [ens base med 0.0, a/b 0.0/0.0] |

## Game 16 (dry run) - 2026-11-21 16:24:04 UTC
- status: **dry run, not submitted**, elapsed 13.4s, model `claude-opus-5-5`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- lines: 16, sum a = 338.29, sum b = 382.93

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 26.75 | 32.82 | 42.0 | 0.92 | Filling valve (internal frost-burst fitting) | Frost-fractured internal fitting covered under 2.4.3(b)/7.1.9. [n=3, medians=[38.0, 42.0, 42.0]] calc: Filling valve ~35 EUR net x1.19 [ens base med 31.499999999999996, a/b 22.65/26.22] |
| 2 | 11.18 | 13.83 | 18.0 | 0.88 | Connection hose | Connection element renewed with fractured fitting. [n=3, medians=[18.0, 18.0, 18.0]] calc: Hose ~15 EUR net x1.19 [ens base med 14.0, a/b 9.63/11.34] |
| 3 | 166.43 | 180.92 | 232.0 | 0.9 | Senior installer hours | Labour for covered fitting renewal and leak location. [n=3, medians=[232.0, 232.0, 232.0]] calc: 3 h x 65 EUR = 195 net x1.19 [ens base med 175.0, a/b 144.55/157.13] |
| 4 | 9.27 | 11.52 | 18.0 | 0.8333333333333334 | Auxiliary and cleaning material | Consumables actually used, 7.1.7(e). [n=3, medians=[15.0, 18.0, 18.0]] calc: Consumables ~15 EUR net x1.19 [ens base med 10.5, a/b 7.08/8.41] |
| 5 | 32.18 | 39.11 | 48.0 | 0.87 | Vehicle costs | One attendance per undertaking indemnified. [n=3, medians=[48.0, 48.0, 48.0]] calc: One attendance 40 EUR net x1.19 [ens base med 35.0, a/b 26.12/29.68] |
| 6 | 92.48 | 104.73 | 120.0 | 0.8933333333333333 | Thermal imaging camera (leak detection) | Leak location covered under 2.4.5/5.2.2. [n=3, medians=[119.0, 120.0, 143.0]] calc: Camera use ~120 EUR net x1.19, under 2,500 cap [ens base med 125.99999999999999, a/b 90.79/104.76] |
| 7 | 0.00 | 0.00 | 0 | 0.03 | Facade water and frost damage | External surface frost/weathering excluded 3.1.4, 3.5. [n=3, medians=[0.0, 0.0, 0.0]] calc: Excluded freeze-thaw facade damage [ens base med 0.0, a/b 0.0/0.0] |
| 8 | 0.00 | 0.00 | 0 | 0.03 | Loose plaster | Removal of failed render excluded 3.5(b). [n=3, medians=[0.0, 0.0, 0.0]] calc: Excluded [ens base med 0.0, a/b 0.0/0.0] |
| 9 | 0.00 | 0.00 | 0 | 0.03 | Base plaster | Substrate re-forming excluded 3.5(b). [n=3, medians=[0.0, 0.0, 0.0]] calc: Excluded [ens base med 0.0, a/b 0.0/0.0] |
| 10 | 0.00 | 0.00 | 0 | 0.026666666666666665 | Additional work | Further elevation work excluded 3.5(b). [n=3, medians=[0.0, 0.0, 0.0]] calc: Excluded [ens base med 0.0, a/b 0.0/0.0] |
| 11 | 0.00 | 0.00 | 0 | 0.03 | Newly plastered substrate | Facade substrate excluded 3.5. [n=3, medians=[0.0, 0.0, 0.0]] calc: Excluded [ens base med 0.0, a/b 0.0/0.0] |
| 12 | 0.00 | 0.00 | 0 | 0.03 | Facade paint (4 coats) | Coats on excluded facade damage, 3.5(b). [n=3, medians=[0.0, 0.0, 0.0]] calc: Excluded [ens base med 0.0, a/b 0.0/0.0] |
| 13 | 0.00 | 0.00 | 0 | 0.03 | Drying | Substrate drying excluded 3.5(b). [n=3, medians=[0.0, 0.0, 0.0]] calc: Excluded [ens base med 0.0, a/b 0.0/0.0] |
| 14 | 0.00 | 0.00 | 0 | 0.03 | Priming | Priming excluded 3.5(b). [n=3, medians=[0.0, 0.0, 0.0]] calc: Excluded [ens base med 0.0, a/b 0.0/0.0] |
| 15 | 0.00 | 0.00 | 0 | 0.03 | Painter hours | Labour on excluded work, 3.5(c)/7.1.11. [n=3, medians=[0.0, 0.0, 0.0]] calc: Excluded [ens base med 0.0, a/b 0.0/0.0] |
| 16 | 0.00 | 0.00 | 0 | 0.023333333333333334 | Flat rate | Lump sum on excluded work, 3.5(c)/7.1.8(b). [n=3, medians=[0.0, 0.0, 0.0]] calc: Excluded [ens base med 0.0, a/b 0.0/0.0] |

## Game 17 - 2026-11-21 16:33:37 UTC
- status: **PHASE-1 fast submit 15 lines (1 sample; overwritten by final)**, elapsed 16.9s, model `claude-opus-5-5`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- lines: 15, sum a = 648.09, sum b = 730.18

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 261.21 | 296.82 | 350.0 | 0.9 | TV set (surge damaged) | Surge damage established; no surge protector, so indemnity halved; standard-grade equivalent only. |
| 2 | 189.14 | 218.25 | 262.5 | 0.85 | Speaker system (surge damaged) | Damaged appliance; indemnity halved for missing protective device. |
| 3 | 181.17 | 206.70 | 244.99999999999997 | 0.88 | AV receiver / amplifier (surge damaged) | Damaged appliance; indemnity halved; within 5,000 EUR appliance sub-limit. |
| 4 | 7.08 | 8.41 | 10.5 | 0.85 | Melted mains plug and power lead | Physically melted accessory; indemnity halved. |
| 5 | 9.49 | 0.00 | 21.0 | 0.3 | HDMI cables and remote controls | No physical damage established; if accepted, halved. |
| 6 | 0.00 | 0.00 | 0 | 0.1 | Wall-mount bracket | Not damaged and not an electrical appliance. |
| 7 | 0.00 | 0.00 | 0 | 0.03 | DVD player (pre-existing failure) | Wear and ageing excluded under 2.3.10(c). |
| 8 | 0.00 | 0.00 | 0 | 0.08 | Router (no diagnostic report) | Damage not established, so not an affected appliance (4.2.4). |
| 9 | 0.00 | 0.00 | 0 | 0.02 | Shipping | Carriage and delivery excluded under 7.1.8(b). |
| 10 | 0.00 | 0.00 | 0 | 0.02 | Installation | Installation of replacement property excluded under 7.1.8(c). |
| 11 | 0.00 | 0.00 | 0 | 0.1 | Diagnostic inspection and surge-failure report | Invoice relates to a service/liability arrangement (3.1.4, 3.1.5); not a repair cost. |
| 12 | 0.00 | 0.00 | 0 | 0.02 | Vehicle costs - return visit | Attendance charge on a non-indemnifiable invoice; duplicate charge. |
| 13 | 0.00 | 0.00 | 0 | 0.05 | Wiring safety check of distribution board | Inspection of an unaffected component; not a repair cost. |
| 14 | 0.00 | 0.00 | 0 | 0.01 | Administrative and claim-processing fee | Administration charges excluded under 7.1.8(e)/(f). |
| 15 | 0.00 | 0.00 | 0 | 0.03 | Vehicle costs | Underlying work on this invoice not indemnifiable (7.1.8(d)). |

## Game 17 - 2026-11-21 16:33:40 UTC
- status: **submitted 15 lines**, elapsed 19.7s, model `claude-opus-5-5`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- lines: 15, sum a = 623.55, sum b = 695.40

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 260.11 | 286.31 | 300.0 | 0.85 | TV set (surge damaged) | Surge-damaged appliance; no protective device established, so indemnity halved. [n=3, medians=[300.0, 300.0, 300.0]] calc: Standard 55in TV ~600 gross; halved for missing surge protector (2.3.3) = 300 [ens base med 350.0, a/b 273.5/304.6] |
| 2 | 173.59 | 195.97 | 200.0 | 0.8333333333333334 | Speaker system (surge damaged) | Damaged appliance, standard-grade equivalent, halved. [n=3, medians=[200.0, 200.0, 250.0]] calc: Standard speaker system ~400 gross; x0.5 = 200 [ens base med 262.5, a/b 189.14/218.25] |
| 3 | 182.07 | 203.45 | 225.0 | 0.85 | AV receiver / amplifier (surge damaged) | Damaged appliance, halved for missing surge protection. [n=3, medians=[225.0, 225.0, 225.0]] calc: Mainstream AV receiver ~450 gross; x0.5 = 225 [ens base med 244.99999999999997, a/b 181.17/206.7] |
| 4 | 7.78 | 9.67 | 12.5 | 0.7833333333333333 | Melted mains plug and power lead | Physically damaged accessory; halved. [n=3, medians=[12.5, 12.5, 15.0]] calc: Replacement lead/plug ~25 gross; x0.5 = 12.5 [ens base med 10.5, a/b 7.08/8.41] |
| 5 | 0.00 | 0.00 | 0 | 0.15 | HDMI cables and remote controls | No physical damage established; undamaged set items excluded (4.2.4, 7.1.6). [n=3, medians=[0.0, 0.0, 0.0]] calc: 3 x ~20 = 60 gross, halved 30 if damage proven [ens base med 0.0, a/b 0.0/0.0] |
| 6 | 0.00 | 0.00 | 0 | 0.060000000000000005 | Wall-mount bracket | Mechanical item, no surge damage. [n=3, medians=[0.0, 0.0, 0.0]] calc: Not affected; 0 [ens base med 0.0, a/b 0.0/0.0] |
| 7 | 0.00 | 0.00 | 0 | 0.03 | DVD player (pre-existing failure) | Pre-existing age-related defect. [n=3, medians=[0.0, 0.0, 0.0]] calc: Excluded wear/ageing 2.3.10(c); 0 [ens base med 0.0, a/b 0.0/0.0] |
| 8 | 0.00 | 0.00 | 0 | 0.1 | Router (no diagnostic report) | No evidence of physical damage (7.1.5). [n=3, medians=[0.0, 0.0, 0.0]] calc: Damage not established; 0 [ens base med 0.0, a/b 0.0/0.0] |
| 9 | 0.00 | 0.00 | 0 | 0.026666666666666665 | Shipping | Delivery charges not repair costs. [n=3, medians=[0.0, 0.0, 0.0]] calc: Excluded 7.1.8(b); 0 [ens base med 0.0, a/b 0.0/0.0] |
| 10 | 0.00 | 0.00 | 0 | 0.026666666666666665 | Installation | Fitting/setup of replacement not indemnified. [n=3, medians=[0.0, 0.0, 0.0]] calc: Excluded 7.1.8(c); 0 [ens base med 0.0, a/b 0.0/0.0] |
| 11 | 0.00 | 0.00 | 0 | 0.13333333333333333 | Diagnostic inspection and surge-failure report | Invoice relates to service/liability arrangement, excluded. [n=3, medians=[0.0, 0.0, 0.0]] calc: Service/liability arrangement charge 3.1.5/7.1.8(f); 0 [ens base med 0.0, a/b 0.0/0.0] |
| 12 | 0.00 | 0.00 | 0 | 0.03 | Vehicle costs - return visit | Attendance charge falls with non-indemnifiable work. [n=3, medians=[0.0, 0.0, 0.0]] calc: Underlying work not indemnifiable; 0 [ens base med 0.0, a/b 0.0/0.0] |
| 13 | 0.00 | 0.00 | 0 | 0.05 | Wiring safety check of distribution board | Inspection/upkeep, no damage to wiring established. [n=3, medians=[0.0, 0.0, 0.0]] calc: Inspection, not repair; 0 [ens base med 0.0, a/b 0.0/0.0] |
| 14 | 0.00 | 0.00 | 0 | 0.02 | Administrative and claim-processing fee | Admin charges not indemnifiable. [n=3, medians=[0.0, 0.0, 0.0]] calc: Excluded 7.1.8(e)(f); 0 [ens base med 0.0, a/b 0.0/0.0] |
| 15 | 0.00 | 0.00 | 0 | 0.05 | Vehicle costs | Attendance non-indemnifiable when work isn't. [n=3, medians=[0.0, 0.0, 0.0]] calc: Invoice work not indemnifiable 7.1.8(d); 0 [ens base med 0.0, a/b 0.0/0.0] |
- **Alpha-only summary (game 16, from our own transactions):** 16 lines; lines 1-6 covered (filling valve, connection hose, senior installer hours 3 h, cleaning material, vehicle costs, thermal camera), lines 7-16 frost/facade exclusions priced 0/0 (correct). Settings: luna, RND ensemble, A_Q 0.20, B_Q 0.40. Outcome: income 3,056, paid as insurer 3,917, net -947. Biggest losses: line 3 (a=166 below t, b=197 rejected 9 of 11 incoming bills that were fair, paying 3,252).

## Game 17 - result (alpha-only; first on claude-opus-5-5, A_Q 0.30, B_Q 0.40, RND ensemble)
- Net -437 (our income 7,349, paid as insurer 7,786). Still 2nd overall, 20,168 (public leaderboard). Final submit 19.7s; 15 lines, lines 1-4 priced (TV 260.11/286.31, speaker 173.59/195.97, AV receiver 182.07/203.45, plug and lead 7.78/9.67), rest zero.
- Insurer side is the problem again: we rejected 8 of 11 incoming bills on lines 1 and 2, 6 of 11 on line 3 and 10 of 11 on line 4, paying 3,126 / 1,169 / 3,347 / 145 (wrongful-reject 1.5x on bills at or below t). Our income on those lines was 2,991 / 1,996 / 2,276 / 86. Three games in a row (14 with B_Q 0.50 excepted) b is too low for the larger lines.
- Opus 5.5 priced 20-30% low earlier in dry runs, which matches a b that sits below fair rival bills.

## Game 16 (dry run) - 2026-11-21 16:42:43 UTC
- status: **dry run, not submitted**, elapsed 10.4s, model `claude-sonnet-5-5`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- lines: 16, sum a = 315.35, sum b = 372.24

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 28.66 | 37.26 | 45.0 | 0.9366666666666666 | Filling valve (internal frost-burst fitting) | Frost-fractured internal fitting covered under 2.4.3/7.1.9, like-for-like. [n=3, medians=[35.0, 45.0, 50.0]] calc: Standard filling valve ~25 EUR net x1.19 [ens base med 35.0, a/b 25.09/29.24] |
| 2 | 11.59 | 15.07 | 20.0 | 0.91 | Connection hose | Connection elements renewed with fractured fitting are covered. [n=3, medians=[18.0, 20.0, 22.0]] calc: Connection hose ~12 EUR net x1.19 [ens base med 15.399999999999999, a/b 10.0/12.1] |
| 3 | 171.74 | 185.55 | 232.0 | 0.9366666666666666 | Senior installer hours | Labour for covered fitting renewal. [n=3, medians=[232.0, 232.0, 232.0]] calc: 3 h x 65 EUR = 195 net x1.19 [ens base med 178.5, a/b 150.16/162.38] |
| 4 | 10.98 | 14.27 | 18.0 | 0.85 | Auxiliary and cleaning material | Consumables under 7.1.7(e) used in covered work. [n=3, medians=[14.0, 18.0, 24.0]] calc: consumables ~12 EUR net x1.19 [ens base med 17.5, a/b 10.83/13.35] |
| 5 | 29.53 | 38.39 | 48.0 | 0.91 | Vehicle costs | One attendance indemnified since covered work was done. [n=3, medians=[48.0, 48.0, 48.0]] calc: one attendance flat 40 net x1.19 [ens base med 31.499999999999996, a/b 23.17/26.5] |
| 6 | 62.85 | 81.70 | 95.0 | 0.91 | Thermal imaging camera (leak detection) | Leak location covered under 2.4.5, within 2,500 cap. [n=3, medians=[95.0, 95.0, 120.0]] calc: equipment flat ~80 net x1.19 [ens base med 84.0, a/b 57.01/67.52] |
| 7 | 0.00 | 0.00 | 0 | 0.02 | Facade water and frost damage | Facade frost damage excluded under 3.1.4/3.5. [n=3, medians=[0.0, 0.0, 0.0]] calc: external surface frost damage excluded [ens base med 0.0, a/b 0.0/0.0] |
| 8 | 0.00 | 0.00 | 0 | 0.02 | Loose plaster | Removal of failed surface material excluded 3.5(b). [n=3, medians=[0.0, 0.0, 0.0]] calc: excluded [ens base med 0.0, a/b 0.0/0.0] |
| 9 | 0.00 | 0.00 | 0 | 0.02 | Base plaster | Substrate renewal excluded under 3.5(b). [n=3, medians=[0.0, 0.0, 0.0]] calc: excluded [ens base med 0.0, a/b 0.0/0.0] |
| 10 | 0.00 | 0.00 | 0 | 0.02 | Additional work | Ancillary to excluded facade work. [n=3, medians=[0.0, 0.0, 0.0]] calc: excluded [ens base med 0.0, a/b 0.0/0.0] |
| 11 | 0.00 | 0.00 | 0 | 0.02 | Newly plastered substrate | Facade substrate work excluded. [n=3, medians=[0.0, 0.0, 0.0]] calc: excluded [ens base med 0.0, a/b 0.0/0.0] |
| 12 | 0.00 | 0.00 | 0 | 0.02 | Facade paint (4 coats) | Coats of new finish excluded 3.5(b). [n=3, medians=[0.0, 0.0, 0.0]] calc: excluded [ens base med 0.0, a/b 0.0/0.0] |
| 13 | 0.00 | 0.00 | 0 | 0.02 | Drying | Drying of excluded substrate not covered. [n=3, medians=[0.0, 0.0, 0.0]] calc: excluded [ens base med 0.0, a/b 0.0/0.0] |
| 14 | 0.00 | 0.00 | 0 | 0.02 | Priming | Priming excluded under 3.5(b). [n=3, medians=[0.0, 0.0, 0.0]] calc: excluded [ens base med 0.0, a/b 0.0/0.0] |
| 15 | 0.00 | 0.00 | 0 | 0.02 | Painter hours | Labour for non-covered facade work. [n=3, medians=[0.0, 0.0, 0.0]] calc: excluded [ens base med 0.0, a/b 0.0/0.0] |
| 16 | 0.00 | 0.00 | 0 | 0.02 | Flat rate | Lump sum for excluded work, 3.5(c)/7.1.8(b). [n=3, medians=[0.0, 0.0, 0.0]] calc: excluded [ens base med 0.0, a/b 0.0/0.0] |

## Game 17 (dry run) - 2026-11-21 16:42:43 UTC
- status: **dry run, not submitted**, elapsed 11.0s, model `claude-sonnet-5-5`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- lines: 15, sum a = 715.26, sum b = 819.30

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 281.30 | 318.62 | 250.0 | 0.9 | TV set (surge damaged) | Damaged appliance covered; standard grade; 50% reduction for missing surge protection; shared 5,000 sub-limit. [n=3, medians=[250.0, 250.0, 250.0]] calc: standard-grade 55in TV ~500 EUR gross; halved for no surge protector = 250 [ens base med 560.0, a/b 393.98/459.38] |
| 2 | 199.19 | 230.22 | 200.0 | 0.8866666666666667 | Speaker system (surge damaged) | Damaged appliance; standard grade; halved for no protection. [n=3, medians=[175.0, 200.0, 200.0]] calc: standard speaker set ~350 EUR; halved = 175 [ens base med 385.0, a/b 254.59/304.99] |
| 3 | 225.15 | 257.95 | 225.0 | 0.9 | AV receiver / amplifier (surge damaged) | Damaged appliance; halved for missing surge protection. [n=3, medians=[225.0, 225.0, 225.0]] calc: standard AV receiver ~450 EUR; halved = 225 [ens base med 420.0, a/b 285.04/337.62] |
| 4 | 9.62 | 12.51 | 12.0 | 0.85 | Melted mains plug and power lead | Physically damaged accessory; reduction applies. [n=3, medians=[10.0, 12.0, 13.0]] calc: strip/lead ~25 EUR gross; halved = 12.5 [ens base med 17.5, a/b 10.83/13.35] |
| 5 | 0.00 | 0.00 | 0 | 0.15 | HDMI cables and remote controls | No physical damage established; undamaged accessories not insured. [n=3, medians=[0.0, 0.0, 20.0]] calc: 3 pcs ~45 EUR; no damage established; halved if accepted = 20 [ens base med 28.0, a/b 10.1/0.0] |
| 6 | 0.00 | 0.00 | 0 | 0.05 | Wall-mount bracket | Passive bracket not damaged by surge; not insured appliance. [n=3, medians=[0.0, 0.0, 0.0]] calc: bracket ~30 EUR, passive, undamaged [ens base med 21.0, a/b 0.0/0.0] |
| 7 | 0.00 | 0.00 | 0 | 0.03 | DVD player (pre-existing failure) | Age-related defect excluded under 2.3.10(c). [n=3, medians=[0.0, 0.0, 0.0]] calc: wear/age excluded [ens base med 42.0, a/b 0.0/0.0] |
| 8 | 0.00 | 0.00 | 0 | 0.1 | Router (no diagnostic report) | Damage not established by loss investigation. [n=3, medians=[0.0, 0.0, 0.0]] calc: no physical damage established [ens base med 56.0, a/b 0.0/0.0] |
| 9 | 0.00 | 0.00 | 0 | 0.006666666666666667 | Shipping | Delivery excluded under 7.1.8(b). [n=3, medians=[0.0, 0.0, 0.0]] calc: excluded delivery charge [ens base med 0.0, a/b 0.0/0.0] |
| 10 | 0.00 | 0.00 | 0 | 0.006666666666666667 | Installation | Installation/commissioning excluded under 7.1.8(c). [n=3, medians=[0.0, 0.0, 0.0]] calc: excluded fitting/commissioning [ens base med 0.0, a/b 0.0/0.0] |
| 11 | 0.00 | 0.00 | 0 | 0.2833333333333333 | Diagnostic inspection and surge-failure report | Report/diagnostics not a repair cost; arrangement-related; likely not indemnifiable. [n=3, medians=[0.0, 0.0, 78.0]] calc: 2 x ~1h x 65 x 1.19 = 155 if accepted; classed as non-repair cost/service arrangement [ens base med 125.99999999999999, a/b 84.94/100.9] |
| 12 | 0.00 | 0.00 | 0 | 0.02666666666666667 | Vehicle costs – return visit | Attendance charge not indemnifiable; duplicate under 7.1.8(g). [n=3, medians=[0.0, 0.0, 0.0]] calc: duplicate attendance; work not indemnifiable [ens base med 0.0, a/b 0.0/0.0] |
| 13 | 0.00 | 0.00 | 0 | 0.06666666666666667 | Wiring safety check of distribution board | Unaffected building part; not repair cost. [n=3, medians=[0.0, 0.0, 0.0]] calc: general check of unaffected component [ens base med 62.99999999999999, a/b 0.0/0.0] |
| 14 | 0.00 | 0.00 | 0 | 0.006666666666666667 | Administrative and claim-processing fee | Admin/handling excluded under 7.1.8(e)/(f). [n=3, medians=[0.0, 0.0, 0.0]] calc: admin charge excluded [ens base med 0.0, a/b 0.0/0.0] |
| 15 | 0.00 | 0.00 | 0 | 0.24333333333333332 | Vehicle costs | Underlying invoice work not indemnifiable, so attendance not payable. [n=3, medians=[0.0, 0.0, 24.0]] calc: one call-out ~40 x 1.19 = 48 if underlying work indemnifiable [ens base med 31.499999999999996, a/b 22.26/25.91] |

## Game 18 - 2026-11-21 16:46:46 UTC
- status: **PHASE-1 fast submit 7 lines (1 sample; overwritten by final)**, elapsed 6.1s, model `claude-sonnet-5-5`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- lines: 7, sum a = 770.45, sum b = 864.57

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 109.19 | 126.88 | 154.0 | 0.85 | Copper pipe repair – fittings, pipe section, consumables (fl | Failed heating pipe joint; fracture damage covered, materials for 1 m pipe and fittings are repair costs. |
| 2 | 585.52 | 646.65 | 735.0 | 0.85 | Labour – service technician and helper (flat) | About 1.5 days technician plus partial helper; customary hourly rates incl. VAT. |
| 3 | 26.30 | 32.27 | 42.0 | 0.8 | Pipe re-insulation rock wool, 6 pcs | Re-insulating the repaired section is part of reinstatement; 6 pieces seems plausible for 1 m. |
| 4 | 29.33 | 34.31 | 42.0 | 0.85 | Vehicle costs | One call-out charge per contractor is indemnified under 7.1.7(f). |
| 5 | 20.11 | 24.46 | 31.499999999999996 | 0.8 | Construction waste disposal | Disposal of removed old pipe and insulation is covered (7.1.7(a)). |
| 6 | 0.00 | 0.00 | 0 | 0.03 | Processing flat fee | General administrative or handling charge is excluded under 7.1.8(b). |
| 7 | 0.00 | 0.00 | 0 | 0.12 | Tile cleaning, disinfection and coating, 5 hrs | Cleaning, disinfection and coating are general upkeep or improvement. Tiles were not physically damaged (7.1.8(a)). |

## Game 18 - 2026-11-21 16:46:48 UTC
- status: **submitted 7 lines**, elapsed 8.0s, model `claude-sonnet-5-5`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- lines: 7, sum a = 910.59, sum b = 1024.18

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 96.55 | 111.08 | 115.0 | 0.9 | Copper pipe repair – fittings, pipe section and consumables | Fracture of heating pipe inside the building; the repair material is covered under escape of water. [n=3, medians=[110.0, 115.0, 140.0]] calc: 1 m copper pipe ~15 + fittings ~60 + consumables ~25 = 100 net x1.19 [ens base med 154.0, a/b 109.19/126.88] |
| 2 | 723.71 | 795.68 | 1100.0 | 0.8666666666666667 | Labour – service technician and helper | 1.5 days on site is generous for a 1 m pipe repair, but part of it also covers drying and cleanup. Labour is covered. [n=3, medians=[1000.0, 1100.0, 1150.0]] calc: 12 h plumber x 65 = 780 + helper 5 h x 45 = 225; net 1005 x1.19 [ens base med 735.0, a/b 585.52/646.65] |
| 3 | 34.55 | 44.91 | 65.0 | 0.85 | Pipe re-insulation (rock wool) | Insulation of the repaired section is a covered pre-loss component. [n=3, medians=[60.0, 65.0, 85.0]] calc: 6 pcs x ~9 net x1.19 (insulation for about 1 m of pipe) [ens base med 42.0, a/b 27.77/33.27] |
| 4 | 34.84 | 45.29 | 48.0 | 0.9166666666666666 | Vehicle costs | One call-out charge per invoice is indemnified. [n=3, medians=[48.0, 48.0, 48.0]] calc: one call-out 40 net x1.19 [ens base med 42.0, a/b 30.71/35.21] |
| 5 | 20.94 | 27.22 | 30.0 | 0.85 | Construction waste disposal | Disposal of the removed pipe and insulation is covered; the volume is small. [n=3, medians=[30.0, 30.0, 30.0]] calc: one small bag of old pipe and insulation; ~25 net x1.19 [ens base med 35.0, a/b 23.14/27.73] |
| 6 | 0.00 | 0.00 | 0 | 0.03 | Processing flat fee | General administrative or processing charges are excluded under 7.1.8(b). [n=3, medians=[0.0, 0.0, 0.0]] calc: administrative charge, not a repair cost; 0 [ens base med 0.0, a/b 0.0/0.0] |
| 7 | 0.00 | 0.00 | 0 | 0.10666666666666667 | Tile cleaning, disinfection and coating | Cleaning, disinfection and coating are general upkeep (7.1.8(a)); the tiles were not damaged, only wet. [n=3, medians=[0.0, 0.0, 0.0]] calc: cleaning and disinfection are not repair; 5 h x 55 x1.19 if covered [ens base med 0.0, a/b 0.0/0.0] |

## Game 18 - result (alpha-only; first live game on claude-sonnet-5-5, A_Q 0.30, B_Q 0.40, RND ensemble)
- Net +950 (our income 10,527, paid as insurer 9,577). Phase 1 at 6.1s, final 8.0s, no errors. 7 lines: pipe repair 96.55/111.08, labour 723.71/795.68 (median 1,100), insulation 34.55/44.91, vehicle 34.84/45.29, disposal 20.94/27.22, fee and tile cleaning 0/0.
- Labour line made the game: income 8,323 (10 of 11 accepted). Insurer-side leak persists: we rejected 9 of 11 incoming bills on the labour line (paid 6,135), 5 of 11 on the pipe line (1,847), 6 of 11 on insulation (790), 7 of 11 on vehicle costs (724).

## Game 19 - 2026-11-21 17:00:18 UTC
- status: **PHASE-1 fast submit 11 lines (1 sample; overwritten by final)**, elapsed 18.3s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- lines: 11, sum a = 434.59, sum b = 570.87

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 210.55 | 294.97 | 280.0 | 0.9 | Speaker system (surge damaged) | Surge damage is covered, but missing surge protection halves equivalent replacement cost; appliance sub-limit applies. |
| 2 | 224.04 | 275.90 | 262.5 | 0.95 | Premium replacement TV set (larger, higher-end than the dama | Covered only at equivalent ordinary 55-inch standard, about four-year-old TV replacement cost, halved for missing protection. |
| 3 | 0.00 | 0.00 | 0 | 0.05 | HDMI cables and connectors | No physical damage to cables or connectors was established; listed accessories are not automatically indemnifiable. |
| 4 | 0.00 | 0.00 | 0 | 0.02 | Wall-mount bracket | No bracket damage was established, and replacement mounting hardware is not caused by surge damage. |
| 5 | 0.00 | 0.00 | 0 | 0.05 | Remote control | No physical remote damage was established; replacement of an undamaged accessory is excluded. |
| 6 | 0.00 | 0.00 | 0 | 0.0 | Games console (switched off and unplugged at the time) | Console was unplugged and across the room, so the reported surge did not affect it. |
| 7 | 0.00 | 0.00 | 0 | 0.0 | Shipping | Shipping replacement equipment is expressly non-indemnifiable, despite being connected with replacement. |
| 8 | 0.00 | 0.00 | 0 | 0.0 | Installation | Installation, mounting, connecting and commissioning replacement equipment are expressly excluded. |
| 9 | 0.00 | 0.00 | 0 | 0.0 | Diagnostic inspection and surge-failure report for damaged e | Inspection and reporting assess damage but are not physical repair costs or an insured cost head. |
| 10 | 0.00 | 0.00 | 0 | 0.0 | Wiring safety check of property distribution board | Safety checking the distribution board is inspection or maintenance, not repair of the damaged appliances. |
| 11 | 0.00 | 0.00 | 0 | 0.0 | Vehicle costs | Attendance costs are excluded because the invoiced underlying inspection and safety check are not indemnifiable. |

## Game 19 - 2026-11-21 17:00:24 UTC
- status: **submitted 11 lines**, elapsed 24.0s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- lines: 11, sum a = 408.75, sum b = 525.10

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 179.56 | 237.50 | 200.0 | 0.97 | Speaker system (surge damaged) | Physical surge damage established; standard replacement covered, but missing surge protection halves indemnity. [n=3, medians=[178.5, 200.0, 250.0]] calc: 1 x €336 net standard equivalent x 1.19 = €400 gross; 50% missing surge protection = €200 [ens base med 244.99999999999997, a/b 186.73/266.84] |
| 2 | 229.19 | 287.60 | 298.0 | 0.98 | Premium replacement TV set (larger, higher-end than the dama | TV was physically surge-damaged; indemnity limited to ordinary 55-inch equivalent and halved for absent protection. [n=3, medians=[275.0, 298.0, 327.25]] calc: 1 x €462 net standard 55-inch LED equivalent x 1.19 = €550 gross; 50% missing protection = €275 [ens base med 244.99999999999997, a/b 203.06/261.9] |
| 3 | 0.00 | 0.00 | 0 | 0.03333333333333333 | HDMI cables and connectors | Listed accessories are not shown damaged by the surge. [n=3, medians=[0.0, 0.0, 0.0]] calc: No indemnifiable physical damage established; no covered replacement value [ens base med 0.0, a/b 0.0/0.0] |
| 4 | 0.00 | 0.00 | 0 | 0.02 | Wall-mount bracket | Bracket was not established as physically damaged. [n=3, medians=[0.0, 0.0, 0.0]] calc: No indemnifiable physical damage established; no covered replacement value [ens base med 0.0, a/b 0.0/0.0] |
| 5 | 0.00 | 0.00 | 0 | 0.023333333333333334 | Remote control | Remote was not established as physically damaged. [n=3, medians=[0.0, 0.0, 0.0]] calc: No indemnifiable physical damage established; no covered replacement value [ens base med 0.0, a/b 0.0/0.0] |
| 6 | 0.00 | 0.00 | 0 | 0.0033333333333333335 | Games console (switched off and unplugged at the time) | Console was switched off, unplugged, and outside the affected setup. [n=3, medians=[0.0, 0.0, 0.0]] calc: No physical surge damage and no covered replacement value [ens base med 0.0, a/b 0.0/0.0] |
| 7 | 0.00 | 0.00 | 0 | 0.0 | Shipping | Shipping replacement equipment is excluded regardless of related covered replacement. [n=3, medians=[0.0, 0.0, 0.0]] calc: Replacement-equipment shipping is expressly non-indemnifiable under clause 7.1.8(b) [ens base med 0.0, a/b 0.0/0.0] |
| 8 | 0.00 | 0.00 | 0 | 0.0 | Installation | Installation of replacement equipment is expressly excluded. [n=3, medians=[0.0, 0.0, 0.0]] calc: Replacement-equipment installation is expressly non-indemnifiable under clause 7.1.8(c) [ens base med 0.0, a/b 0.0/0.0] |
| 9 | 0.00 | 0.00 | 0 | 0.056666666666666664 | Diagnostic inspection and surge-failure report for damaged e | Invoice relates to an excluded electronic-equipment service arrangement and order. [n=3, medians=[0.0, 0.0, 0.0]] calc: Inspection/report forms part of excluded service arrangement; no indemnifiable repair work priced [ens base med 0.0, a/b 0.0/0.0] |
| 10 | 0.00 | 0.00 | 0 | 0.02 | Wiring safety check of property distribution board | Safety inspection is service or maintenance, not a covered physical repair. [n=3, medians=[0.0, 0.0, 0.0]] calc: 1 inspection service; no physical repair or reinstatement work priced [ens base med 0.0, a/b 0.0/0.0] |
| 11 | 0.00 | 0.00 | 0 | 0.0033333333333333335 | Vehicle costs | Vehicle cost cannot be paid where the accompanying work is non-indemnifiable. [n=3, medians=[0.0, 0.0, 0.0]] calc: Attendance charge is non-indemnifiable because the underlying building-services work is excluded [ens base med 0.0, a/b 0.0/0.0] |
- **Result (game 19, alpha-only; luna + RND, A_Q 0.30, B_Q 0.40, B_Q_LARGE 0.60 first game):** net +673 (leaderboard). Still 5th overall, 21,335. 11 lines, 2 priced (speaker 179.56/237.50, TV 229.19/287.60), rest 0. Final submit 24.0s (phase 1 18.3s): slowest run so far, still inside the window.
  - Income 5,199, paid as insurer 4,526. Wrongful rejects dropped (we rejected 5 of 11 on the speaker and 4 of 11 on the TV, versus 8-9 of 11 on large lines in games 16-18) but the line-2 payout is still 3,277.

## Game 20 - 2026-11-21 17:13:40 UTC
- status: **PHASE-1 fast submit 6 lines (1 sample; overwritten by final)**, elapsed 20.1s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- lines: 6, sum a = 743.21, sum b = 883.30

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 274.18 | 338.38 | 350.0 | 0.93 | Damage assessment and inspection | Assessment is covered cause/extent investigation; reasonable German specialist fee is approximately €500 gross. |
| 2 | 469.03 | 544.92 | 560.0 | 0.92 | Indoor leak detection including measurement technician and v | Leak location remains covered despite gradual leakage; capped at €1,000 gross including admissible vehicle charge. |
| 3 | 0.00 | 0.00 | 0 | 0.04 | Floor covering removal including linoleum and skirting, surf | Gradual porous leakage excludes moisture repairs, dismantling, preparation and disposal under clause 7.1.10. |
| 4 | 0.00 | 0.00 | 0 | 0.0 | Catering for work crew, 3 pieces | Catering is neither a necessary repair cost nor an insured cost head. |
| 5 | 0.00 | 0.00 | 0 | 0.03 | Technical drying, including large-area, cavity and borehole  | Gradual leakage expressly excludes drying, disinfection and moisture damage; dust protection is ancillary. |
| 6 | 0.00 | 0.00 | 0 | 0.01 | Electricity for drying equipment, separately metered, 2,412. | Drying is excluded for gradual leakage; separately invoiced drying utilities are also non-indemnifiable. |

## Game 20 - 2026-11-21 17:13:47 UTC
- status: **submitted 6 lines**, elapsed 27.1s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- lines: 6, sum a = 531.05, sum b = 634.97

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 205.48 | 253.84 | 202.3 | 0.96 | Damage assessment and inspection | Assessment costs are covered under 5.2.6(b), including inspection and photographic loss assessment. [n=3, medians=[202.0, 202.3, 202.3]] calc: 2 h x EUR 65 net + EUR 40 net travel = EUR 170 net x 1.19 [ens base med 333.2, a/b 253.96/323.9] |
| 2 | 325.57 | 381.13 | 285.6 | 0.97 | Indoor leak detection incl. measurement technician and vehic | Leak location is covered under 5.2.6(a); one reasonable vehicle charge is admissible. [n=3, medians=[285.6, 285.6, 286.0]] calc: 3 h x EUR 65 net + EUR 45 net vehicle = EUR 240 net x 1.19 [ens base med 525.0, a/b 429.89/513.57] |
| 3 | 0.00 | 0.00 | 0 | 0.0033333333333333335 | Floor covering removal incl. linoleum and skirting, surface  | 7.1.10 confines gradual leakage cover to leaking pipe sections and cause-location costs; moisture damage repairs are excluded. [n=3, medians=[0.0, 0.0, 0.0]] calc: Gradual porous leakage: moisture repair, removal, preparation and disposal are excluded; fair covered value EUR 0. [ens base med 0.0, a/b 0.0/0.0] |
| 4 | 0.00 | 0.00 | 0 | 0.0 | Catering for work crew | Crew catering is business overhead, not a necessary repair or insured loss-establishment cost. [n=3, medians=[0.0, 0.0, 0.0]] calc: 3 pcs x EUR 0 indemnifiable = EUR 0 gross [ens base med 0.0, a/b 0.0/0.0] |
| 5 | 0.00 | 0.00 | 0 | 0.0033333333333333335 | Technical drying (large-area, cavity and borehole) incl. lab | Under 7.1.10, moisture damage measures and disinfection are not indemnified for gradual leakage. [n=3, medians=[0.0, 0.0, 0.0]] calc: Gradual leakage excludes drying, disinfection and moisture remediation; fair covered value EUR 0. [ens base med 0.0, a/b 0.0/0.0] |
| 6 | 0.00 | 0.00 | 0 | 0.0 | Electricity for drying equipment (separately metered) | Separately calculated drying utilities are expressly excluded under 7.1.7, independently of gradual-leakage exclusion. [n=3, medians=[0.0, 0.0, 0.0]] calc: 2,412.1 kWh x EUR 0 indemnifiable = EUR 0 gross [ens base med 0.0, a/b 0.0/0.0] |
- **Result (game 20, alpha-only; luna + RND, A_Q 0.30, B_Q 0.40, B_Q_LARGE 0.50):** net -3,890 (leaderboard), our worst game. 5th overall, 17,444. Income 6,801, paid as insurer 10,691. Final submit 27.1s (phase 1 at 20.1s).
  - Two priced lines: assessment 205.48/253.84 and leak detection 325.57/381.13. The single-sample phase 1 had medians 350 and 560 (a 274/469, b 338/545); the 3-sample ensemble pulled them to 202 and 286, so a and b ended up ~40% lower.
  - Incoming bills we received were mostly 200-500 on both lines, so b=254/381 rejected 8 of 11 on each (paid 4,526 + 6,165 as insurer, 1.5x on fair bills). Same leak as games 16-19: b too low, driven by an ensemble that averages down.

## Game 20 (dry run) - 2026-11-21 17:20:37 UTC
- status: **dry run, not submitted**, elapsed 10.0s, model `claude-opus-5-5`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 1.00, small-b x1.30)
- lines: 6, sum a = 998.82, sum b = 1237.35

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 442.03 | 567.42 | 600.0 | 0.85 | Damage assessment and inspection | Assessment costs covered under 5.2.6(b) even for gradual leakage, cap 3,000. [n=3, medians=[500.0, 600.0, 600.0]] calc: 5.2.6(b) assessment: ~4 h x 90 + report 150 = ~510 net x1.19 [ens base med 600.0, a/b 438.66/566.63] |
| 2 | 556.79 | 669.93 | 650.0 | 0.9 | Indoor leak detection incl. measurement technician and vehic | 5.2.6(a) leak location covered, cap 1,000 gross; vehicle charge admitted. [n=3, medians=[620.0, 650.0, 700.0]] calc: Detection 4 h x 95 + equipment 150 = 530 + vehicle 60 = 590 net x1.19 [ens base med 750.0, a/b 596.05/719.17] |
| 3 | 0.00 | 0.00 | 0 | 0.05 | Floor covering removal incl. linoleum and skirting, surface  | Material ageing; moisture damage to building not indemnified (7.1.10). [n=3, medians=[0.0, 0.0, 0.0]] calc: Excluded: gradual leakage, 7.1.10 bars 7.1.7 and 5.2.1 measures [ens base med 0.0, a/b 0.0/0.0] |
| 4 | 0.00 | 0.00 | 0 | 0.02 | Catering for work crew | Own business outlay, not a repair cost. [n=3, medians=[0.0, 0.0, 0.0]] calc: Contractor personnel provisioning excluded 7.1.8(b) [ens base med 0.0, a/b 0.0/0.0] |
| 5 | 0.00 | 0.00 | 0 | 0.05 | Technical drying incl. labour, dust protection and kitchen d | Porous copper ageing; drying/disinfection not indemnified. [n=3, medians=[0.0, 0.0, 0.0]] calc: Excluded: 7.1.10 removes drying and disinfection for gradual leakage [ens base med 0.0, a/b 0.0/0.0] |
| 6 | 0.00 | 0.00 | 0 | 0.02 | Electricity for drying equipment (separately metered) | Double exclusion: gradual leak and metered electricity rule. [n=3, medians=[0.0, 0.0, 0.0]] calc: Separate utility charge not indemnified 7.1.7; drying itself excluded [ens base med 0.0, a/b 0.0/0.0] |

## Game 21 - 2026-11-21 17:26:57 UTC
- status: **PHASE-1 fast submit 22 lines (1 sample; overwritten by final)**, elapsed 16.8s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- lines: 22, sum a = 2321.47, sum b = 2887.47

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 68.80 | 74.80 | 83.3 | 0.9 | Leak detection call-out | Necessary investigation of insured escape-of-water damage; one call-out per contractor is indemnifiable. |
| 2 | 167.43 | 205.10 | 210.0 | 0.95 | Electro-acoustic pinpointing of the leak beneath the kitchen | Necessary source-location investigation for the confirmed leaking supply pipe. |
| 3 | 118.19 | 149.81 | 154.0 | 0.95 | Moisture measurement of the kitchen floor and wall base | Policy covers necessary moisture measurements in affected, water-damaged building parts. |
| 4 | 503.23 | 631.98 | 665.0 | 0.65 | Service technician hours, 14 hours | Related investigation and exposure work, but fourteen hours may exceed customary time for this localized leak. |
| 5 | 11.28 | 22.08 | 52.5 | 0.65 | Vehicle costs | Potentially one permissible travel charge, but separate van billing may duplicate the call-out. |
| 6 | 185.89 | 238.05 | 244.99999999999997 | 0.95 | Freeing the affected pipe run beneath the kitchen sink | Necessary access work to repair the confirmed affected supply pipe. |
| 7 | 35.49 | 42.11 | 52.5 | 0.9 | Removal and disposal of damaged insulation, 2 pieces | Damaged insulation removal and disposal are necessary ancillary repair costs. |
| 8 | 284.85 | 359.99 | 364.0 | 0.98 | Repair of confirmed leak and replacement copper pipe section | Direct repair of the insured leaking pipe using standard-grade replacement materials. |
| 9 | 0.00 | 0.00 | 0 | 0.0 | Room drying line item for the roof space (Dachstuhl) | Roof space is not identified as affected; work beyond established damaged parts is excluded. |
| 10 | 63.46 | 73.80 | 87.5 | 0.95 | Condensation dryer (kitchen) | Necessary equipment for drying the water-damaged kitchen floor and wall base. |
| 11 | 280.50 | 372.51 | 385.0 | 0.95 | Room drying of the kitchen floor and wall base | Necessary drying of moisture-established affected building parts is covered. |
| 12 | 46.29 | 55.45 | 70.0 | 0.9 | Transition pieces and standard insulation for the repaired s | Standard ancillary materials required to reinstate the repaired pipe section. |
| 13 | 47.77 | 56.44 | 70.0 | 0.85 | Final site cleaning of the covered work area | Reasonable cleaning of repair debris in the covered work area is related and indemnifiable. |
| 14 | 11.28 | 22.08 | 52.5 | 0.65 | Vehicle costs | One travel charge may be allowed, subject to no duplication with other contractor charges. |
| 15 | 37.96 | 44.20 | 52.5 | 0.95 | Removal of the water-damaged wooden kitchen table | Water-damaged furnishing removal is an expressly covered replacement-related ancillary cost. |
| 16 | 58.65 | 68.61 | 84.0 | 0.9 | Transport and disposal of the damaged table, 2 pieces | Transport and disposal of the irreparably warped table are covered; quantity appears potentially duplicated. |
| 17 | 318.16 | 364.18 | 366.52 | 0.98 | Supply of replacement kitchen table, comparable specificatio | New-for-old applies; comparable table is anchored at EUR 440 net, EUR 523.60 gross. |
| 18 | 33.93 | 39.84 | 49.0 | 0.9 | Delivery of the replacement table | Delivery and setup of a covered replacement furnishing item are expressly included. |
| 19 | 37.03 | 44.36 | 56.0 | 0.8 | Assembly and cleaning of the installation area | Reasonable setup and cleaning at the table’s former location are replacement-related. |
| 20 | 11.28 | 22.08 | 52.5 | 0.6 | Vehicle costs | Potentially one travel charge, but separate vehicle billing may duplicate delivery or other charges. |
| 21 | 0.00 | 0.00 | 0 | 0.0 | Vehicle costs – return visit | Policy permits only one travel or call-out charge per contractor per invoice. |
| 22 | 0.00 | 0.00 | 0 | 0.0 | Inspection of further furniture items stored in the garden f | Inspection concerns unaffected property and is not necessary repair investigation under the policy. |

## Game 21 - 2026-11-21 17:27:03 UTC
- status: **submitted 22 lines**, elapsed 23.2s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- lines: 22, sum a = 2534.56, sum b = 3082.98

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 53.69 | 69.80 | 47.6 | 0.9533333333333334 | Leak detection call-out | Necessary attendance to locate the insured escape-of-water source; one call-out is indemnifiable. [n=3, medians=[47.6, 47.6, 53.55]] calc: 1 attendance x EUR 40 net x 1.19 [ens base med 83.3, a/b 70.81/76.36] |
| 2 | 141.83 | 162.55 | 138.0 | 0.9766666666666667 | Electro-acoustic pinpointing of the leak beneath the kitchen | Necessary source investigation under the affected kitchen sink. [n=3, medians=[77.35, 138.0, 184.45]] calc: 2 hours x EUR 65 net + EUR 25 equipment x 1.19 [ens base med 210.0, a/b 170.2/207.11] |
| 3 | 98.00 | 127.40 | 95.2 | 0.9666666666666667 | Moisture measurement of the kitchen floor and wall base | Necessary moisture measurement of documented water-damaged areas. [n=3, medians=[77.35, 95.2, 128.52]] calc: 1.5 hours x EUR 65 net + EUR 10 materials x 1.19 [ens base med 147.0, a/b 117.06/130.69] |
| 4 | 679.74 | 818.80 | 1082.3 | 0.94 | Service technician hours | Technician labour plausibly covers detection, measurement and associated source investigation. [n=3, medians=[1071.7, 1082.3, 1082.3]] calc: 14 hours x EUR 65 net x 1.19 [ens base med 665.0, a/b 503.23/631.98] |
| 5 | 0.00 | 0.00 | 0 | 0.42 | Vehicle costs | Policy allows one travel or call-out charge per contractor invoice; call-out is already allowed. [n=3, medians=[0.0, 0.0, 47.6]] calc: No additional vehicle charge; one attendance charge already allowed on this invoice [ens base med 0.0, a/b 0.0/0.0] |
| 6 | 159.09 | 190.82 | 166.6 | 0.9733333333333333 | Freeing the affected pipe run beneath the kitchen sink | Necessary access to the confirmed affected pipe run. [n=3, medians=[138.0, 166.6, 178.5]] calc: 2 hours x EUR 65 net + EUR 15 consumables x 1.19 [ens base med 224.0, a/b 175.63/220.43] |
| 7 | 38.16 | 49.61 | 42.8 | 0.95 | Removal and disposal of damaged insulation | Removal and disposal of water-damaged insulation is ancillary repair work. [n=3, medians=[35.7, 42.8, 47.6]] calc: 2 pcs x EUR 20 net each x 1.19 [ens base med 59.49999999999999, a/b 44.63/51.01] |
| 8 | 257.11 | 306.81 | 261.8 | 0.9833333333333333 | Repair of the confirmed leak and replacement copper pipe sec | Direct repair of the leaking supply pipe using standard-grade materials. [n=3, medians=[232.05, 261.8, 380.8]] calc: 3 hours x EUR 65 net + EUR 70 copper, fittings and insulation x 1.19 [ens base med 364.0, a/b 290.37/361.48] |
| 9 | 0.00 | 0.00 | 0 | 0.0033333333333333335 | Room drying line item for the roof space (Dachstuhl) | Description identifies an unaffected roof space, outside the established damage. [n=3, medians=[0.0, 0.0, 0.0]] calc: No covered quantity: roof space was not affected by the kitchen leak [ens base med 0.0, a/b 0.0/0.0] |
| 10 | 66.49 | 86.44 | 89.25 | 0.94 | Condensation dryer (kitchen) | Equipment hire is necessary for documented moisture in the kitchen floor and wall base. [n=3, medians=[71.4, 89.25, 89.25]] calc: 1 dryer x 3 days x EUR 25 net/day x 1.19 [ens base med 87.5, a/b 63.72/74.01] |
| 11 | 337.37 | 416.65 | 464.1 | 0.9666666666666667 | Room drying of the kitchen floor and wall base | Necessary drying of affected kitchen surfaces before reinstatement. [n=3, medians=[232.1, 464.1, 619.8]] calc: 8 technician hours x EUR 65 net + EUR 20 consumables x 1.19 [ens base med 385.0, a/b 288.07/378.45] |
| 12 | 0.00 | 0.00 | 0 | 0.3233333333333333 | Transition pieces and standard insulation for the repaired s | Duplicate material charge; line 8 expressly includes standard insulation. [n=3, medians=[0.0, 0.0, 41.65]] calc: EUR 0: standard insulation already included in plumbing repair line 8 [ens base med 70.0, a/b 47.77/56.44] |
| 13 | 53.04 | 68.95 | 77.4 | 0.8966666666666667 | Final site cleaning of the covered work area | Reasonable cleaning of residues from covered repair work in the affected area. [n=3, medians=[65.45, 77.4, 110.67]] calc: 1.5 hours x EUR 55 net + EUR 10 cleaning materials x 1.19 [ens base med 70.0, a/b 47.77/56.44] |
| 14 | 36.17 | 47.02 | 47.6 | 0.5733333333333334 | Vehicle costs | Only one travel, mileage or call-out charge per contractor invoice is indemnifiable. [n=3, medians=[0.0, 47.6, 47.6]] calc: No additional vehicle charge; one plumbing attendance is already included in permitted travel [ens base med 45.5, a/b 33.27/38.14] |
| 15 | 44.03 | 57.24 | 53.6 | 0.9666666666666667 | Removal of the water-damaged wooden kitchen table | Warped table was damaged beyond repair; removal is expressly covered for replacement. [n=3, medians=[53.55, 53.6, 71.4]] calc: 1 hour x EUR 60 net x 1.19 [ens base med 56.0, a/b 44.04/49.54] |
| 16 | 60.79 | 79.03 | 71.4 | 0.9233333333333333 | Transport and disposal of the damaged table | One damaged table requires removal and disposal; invoiced quantity of two is not necessary. [n=3, medians=[71.4, 71.4, 71.4]] calc: 1 table transport EUR 40 net + disposal EUR 20 net x 1.19; second unit excluded [ens base med 91.0, a/b 69.87/78.94] |
| 17 | 381.63 | 436.22 | 523.6 | 0.9866666666666667 | Supply of replacement kitchen table, comparable specificatio | New-for-old furnishing option applies; documented same-model price is EUR 440 net. [n=3, medians=[523.6, 523.6, 523.6]] calc: EUR 440 original replacement price net x 1.19 [ens base med 366.52, a/b 319.29/364.97] |
| 18 | 41.17 | 53.52 | 47.6 | 0.9366666666666666 | Delivery of the replacement table | Delivery is expressly covered when replacing a damaged furnishing item. [n=3, medians=[41.65, 47.6, 47.6]] calc: 1 delivery x EUR 40 net x 1.19 [ens base med 56.0, a/b 42.65/48.37] |
| 19 | 50.08 | 65.10 | 83.3 | 0.8966666666666667 | Assembly and cleaning of the installation area | Reasonable setting up and cleaning of the replacement table position. [n=3, medians=[77.35, 83.3, 107.1]] calc: 1 hour x EUR 60 net + EUR 10 cleaning materials x 1.19 [ens base med 56.0, a/b 37.03/44.36] |
| 20 | 36.17 | 47.02 | 47.6 | 0.5533333333333333 | Vehicle costs | Separate vehicle charge duplicates the permitted attendance or delivery cost. [n=3, medians=[0.0, 47.6, 47.6]] calc: No additional charge; one delivery attendance is included in the allowed transport cost [ens base med 45.5, a/b 33.27/38.14] |
| 21 | 0.00 | 0.00 | 0 | 0.08666666666666667 | Vehicle costs – return visit | Policy allows only the first travel, mileage or call-out charge on an invoice. [n=3, medians=[0.0, 0.0, 0.0]] calc: No additional vehicle charge; only one travel charge per contractor invoice allowed [ens base med 0.0, a/b 0.0/0.0] |
| 22 | 0.00 | 0.00 | 0 | 0.013333333333333334 | Inspection of further furniture items stored in the garden f | No reported damage to garden-stored furniture; inspections beyond affected property are excluded. [n=3, medians=[0.0, 0.0, 0.0]] calc: EUR 0: inspection concerns unaffected furniture and is not necessary repair work [ens base med 0.0, a/b 0.0/0.0] |
- **Result (game 21, alpha-only; first live game back on gpt-5.6-luna, RND ensemble, A_Q 0.30, B_Q 0.40, B_Q_LARGE 0.50):** net +185 (leaderboard matrix and our own rows agree; the transactions API pages at 100 rows, so a 22-line game needs all 5 pages). 5th overall, 17,629; leader +20,315 in this game alone (22 lines). Final submit 23.2s, no errors.
  - Income 20,759, paid as insurer 20,574. Largest line 17 (replacement kitchen table, a 381.63 / b 436.22): income 4,961 but 3,836 paid (we rejected 6 of 11 incoming bills). Lines 5 and 12 earned 0 (a>t, all 11 accepted at a mispriced level or excluded lines mis-set); lines 1-3 and 5 paid 1.2k, 3.8k, 0.9k, 0.5k.
  - Same story as games 16-20: income roughly equals payouts, the b side still rejects 4-9 of 11 incoming bills on most lines. Opus (backtest +50.6k vs luna +38.3k) was not used this game.
- **Data note:** earlier per-game notes for games 16-20 used the first page of transactions only (100 rows); those games had at most 100 rows for alpha, so their totals match the leaderboard.
- **Result (game 22, run by the VM; alpha-only from our own rows, the VM's own log is not in this repo):** net -1,244 (leaderboard), 2 lines. 5th overall, 16,385. Line 1: our a about 72 was above t (accepted by 1 of 11, income 72) while we paid 523 on 11 rival bills of 26-68 that we accepted. Line 2: a about 594 was at or below t (3 of 11 accepted, 8 rejected at 1.5x, income 1,781) but we paid 2,574 on rival bills of 313-560, rejecting 3 of 11 of them. Total income 1,853, paid 3,097.

## Game 20 (dry run) - 2026-11-21 17:50:29 UTC
- status: **FAILED**, elapsed 1.3s, model `claude-opus-5-5`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 1.00, small-b x1.30), calib k_a=1.000 k_b=1.000
- error: `RuntimeError('all LLM samples failed: AuthenticationError("Error code: 401 - {\'type\': \'error\', \'error\': {\'type\': \'authentication_error\', \'message\': \'Invalid bearer token\'}, \'request_id\': \'req_011ChGVmRaiFUY8Hovf1NbAV\'}")')`
- **Result (game 23, run by the VM; alpha-only from our own rows):** net +103 (leaderboard). 5th overall, 16,488 (404 102,151). 13 lines: lines 1-8 zero (all excluded), lines 9-13 priced small (a about 34 / 29 / 9 / 36 / 54). Income 1,644, paid 1,541.
  - Line 10: our a about 29 was accepted by 10 of 11, but we rejected 10 of 11 incoming rival bills of 43-100 and paid 1,088 (b too low again). Lines 12 and 13 paid 212 and 178. The VM's own game log is not in this repo, so the model, k_a/k_b and a/b per line were not checked.
- **R&D note on game 23, line 10 (alpha-only):** our a about 28.7 was accepted by 10 of 11 insurers; the 10 rival bills we rejected were fair (we paid 1,088 = 1.5x bills of about 43-100, so t >= 100) and our b was about 37. We were roughly 3.5x under t on this one line, a bad estimate, not a price-level or small-line-guard problem: the guard would need about 2.7x b and calib k is capped at 1.5. Lines 12 and 13 payments were normal accepted bills at or below 40 and 70, line 9 was fair, line 11 was all rejected at 0.
- **To check from the VM log:** the first settings line for game 23 (does it show k_a / k_b? if not, calibration was off and the VM needs switch.py after game 24) and the sample medians for line 10.
- **Result (game 24, run by the VM; alpha-only from our own rows):** net +918 (leaderboard), our best since game 15. 4th overall, 17,406 (404 108,113, Humble Legends 21,565). 13 lines, income 6,402, paid 5,484.
  - Line 1: a about 690, 5 of 11 accepted, 6 rejected at 1.5x, income 3,449 (best line). Lines 2-9, 13 earned 80-800 each.
  - Leaks: line 10 we zeroed (a=b=0) but the 9 rival bills of about 30-97 we rejected were fair, so t >= 97 and we paid 945 (a coverage miss: the line was covered); line 5 we rejected 10 of 11 incoming bills of 57-106 and paid 1,018; line 2 paid 958.
  - The VM's own log is not in this repo; PR #11 says the VM runs gpt-6-luna with calib k_a 0.914 / k_b 0.869 fitted on 7 lines (not the 1.28 / 1.15 fitted here on gpt-5.6-luna).
- **Result (game 25, run by the VM; alpha-only from our own rows):** net -1,710 (leaderboard). 5th overall, 15,696 (FDN passed us at 16,243; 404 107,762). 6 lines, income 3,021, paid 4,731.
  - Signature of under-pricing on every covered line: our a was accepted by 9-10 of 11 insurers (lines 1, 2, 3, 5) and we rejected 9-10 of 11 incoming bills, which were fair. Line 3: a about 155, 10 of 11 accepted, income 1,783; the bills we rejected were 195-279 (so t >= 279, our a about 1.8x low) and we paid 3,699. Line 1: a about 29 vs rejected bills 41-51 (paid 565). Line 2: a about 14 vs bills 18-26. Lines 4-6 small.
  - First game after the calibration guard? No: the push to main (3b3b989) landed at 18:21, after this game; the VM still ran the old code (calib k 0.914 / 0.869 from n_a 7 if gpt-6-luna calibration was active).
- **Result (game 26, run by the VM; alpha-only from our own rows):** net -646 (leaderboard). 5th overall, 15,050 (FDN 16,297, 404 108,863). Income 948, paid 1,594. Only three lines carried money (lines 9-11); the others were zero.
  - Line 10: a about 34 accepted by 10 of 11; we rejected 9 of 11 incoming bills of 43-99 (all fair) and paid 1,099. Almost the same numbers as game 23 line 10 (a about 29, bills 43-100, paid 1,088): the same line shape came back with t >= 99 again, so a past-lines memory of our own bounds would have fixed this one. Line 9: a about 44, paid 248; line 11: a about 50, paid 246.
  - VM settings line (base K 0.85, k_a=1.000) not visible from this repo; first game after main 0a168de was pushed at 18:23, so the VM should have been on it.


## Game 22 - 2026-11-21 17:40:07 UTC
- status: **PHASE-1 fast submit 2 lines (1 sample; overwritten by final)**, elapsed 6.9s, model `gpt-6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- lines: 2, sum a = 544.55, sum b = 642.82

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 86.31 | 97.34 | 110.0 | 0.98 | Diagnostic inspection of the cracked laptop | Necessary examination after insured impact damage; reimbursable under 5.2.3, subject to EUR 250 per-event cap. |
| 2 | 458.24 | 545.48 | 550.0 | 0.98 | Laptop screen and lower-right corner repair | Swerve caused covered external impact; 84% battery health exceeds the 80% cutoff. Allow standard-grade screen and corner repair only. |

## Game 22 - 2026-11-21 17:40:10 UTC
- status: **submitted 2 lines**, elapsed 9.1s, model `gpt-6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- lines: 2, sum a = 665.87, sum b = 773.44

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 72.36 | 94.07 | 80.0 | 0.9733333333333333 | Diagnostic inspection of the cracked laptop | Covered examination after a proven insured impact; battery capacity is above the 80% threshold. [n=3, medians=[77.0, 80.0, 89.0]] calc: 1 diagnostic examination x €65 net; €65 x 1.19 = €77 gross (within €250 event cap) [ens base med 89.25, a/b 76.58/82.63] |
| 2 | 593.51 | 679.37 | 850.0 | 0.9733333333333333 | Laptop screen and lower-right corner repair | Both cracked screen and dented corner match the covered impact; repair limited to affected parts and pre-loss grade. [n=3, medians=[549.0, 850.0, 960.0]] calc: Display and corner-housing parts €550 + 2.5 h skilled labour x €65 = €712.50 net; x 1.19 = €848 gross [ens base med 550.0, a/b 479.13/547.68] |

## Game 23 - 2026-11-21 17:53:31 UTC
- status: **PHASE-1 fast submit 13 lines (1 sample; overwritten by final)**, elapsed 11.1s, model `gpt-6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- lines: 13, sum a = 161.77, sum b = 177.69

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 0.00 | 0.00 | 0 | 0.0 | Bicycle frame replacement | Road bike is excluded movable transport; replacement relates to the reported theft damage. |
| 2 | 0.00 | 0.00 | 0 | 0.0 | Bicycle brake replacement | Bike brakes are excluded movable-property parts, despite reported brake damage. |
| 3 | 0.00 | 0.00 | 0 | 0.0 | Shipping | Shipping is for the excluded bicycle and is expressly non-indemnifiable. |
| 4 | 0.00 | 0.00 | 0 | 0.0 | Vehicle costs | This attendance belongs to the bicycle trade, whose work concerns excluded property. |
| 5 | 0.00 | 0.00 | 0 | 0.0 | Assembly costs | Assembly is directed at the excluded bicycle, not insured building property. |
| 6 | 0.00 | 0.00 | 0 | 0.0 | Miscellaneous items | Sundries belong to repair of the excluded bicycle. |
| 7 | 0.00 | 0.00 | 0 | 0.0 | Apprentice hours | Labour is for the excluded bicycle repair. |
| 8 | 0.00 | 0.00 | 0 | 0.0 | Skilled worker hours | Labour is for the excluded bicycle repair. |
| 9 | 29.49 | 31.96 | 35.0 | 0.95 | Vehicle costs | One locksmith attendance to secure the damaged door is covered; allow customary local travel. |
| 10 | 28.22 | 32.32 | 38.5 | 0.9 | Assembly costs | Fitting the replacement door lock is covered repair work; amount should reflect ordinary installation, not an upgrade. |
| 11 | 9.63 | 11.34 | 14.0 | 0.9 | Miscellaneous items | Reasonable small fixings for fitting the door lock are covered; exclude unrelated supplies. |
| 12 | 34.69 | 37.71 | 42.0 | 0.9 | Apprentice hours | One apprentice hour supporting the covered lock repair is indemnifiable at customary trade rates. |
| 13 | 59.74 | 64.36 | 70.0 | 0.95 | Skilled worker hours | One skilled hour to replace and secure the damaged door lock is covered at customary rates. |

## Game 23 - 2026-11-21 17:53:33 UTC
- status: **submitted 13 lines**, elapsed 13.3s, model `gpt-6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30)
- lines: 13, sum a = 162.21, sum b = 210.87

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 0.00 | 0.00 | 0 | 0.0 | Bicycle frame replacement | Bike damage is related to the event but the bicycle is excluded property. [n=3, medians=[0.0, 0.0, 0.0]] calc: Not priced: bicycle is a means of transport excluded under 4.3(b). [ens base med 0.0, a/b 0.0/0.0] |
| 2 | 0.00 | 0.00 | 0 | 0.0 | Bicycle brake replacement | Brake damage is related but belongs to the excluded bicycle. [n=3, medians=[0.0, 0.0, 0.0]] calc: Not priced: bicycle is a means of transport excluded under 4.3(b). [ens base med 0.0, a/b 0.0/0.0] |
| 3 | 0.00 | 0.00 | 0 | 0.0 | Shipping | Shipping relates to the repair but is directed at excluded property. [n=3, medians=[0.0, 0.0, 0.0]] calc: Not priced: shipping serves transport of the excluded bicycle. [ens base med 0.0, a/b 0.0/0.0] |
| 4 | 0.00 | 0.00 | 0 | 0.0 | Vehicle costs | The attendance charge is for work on the excluded bicycle. [n=3, medians=[0.0, 0.0, 0.0]] calc: Not priced: attendance belongs to the bicycle repair invoice. [ens base med 0.0, a/b 0.0/0.0] |
| 5 | 0.00 | 0.00 | 0 | 0.0 | Assembly costs | Assembly is directed at excluded property. [n=3, medians=[0.0, 0.0, 0.0]] calc: Not priced: assembly serves the excluded bicycle repair. [ens base med 0.0, a/b 0.0/0.0] |
| 6 | 0.00 | 0.00 | 0 | 0.0 | Miscellaneous items | Sundries belong to the excluded bicycle work. [n=3, medians=[0.0, 0.0, 0.0]] calc: Not priced: sundries serve the excluded bicycle repair. [ens base med 0.0, a/b 0.0/0.0] |
| 7 | 0.00 | 0.00 | 0 | 0.0 | Apprentice hours | Labour on the excluded bicycle is not indemnifiable. [n=3, medians=[0.0, 0.0, 0.0]] calc: Not priced: labour serves the excluded bicycle repair. [ens base med 0.0, a/b 0.0/0.0] |
| 8 | 0.00 | 0.00 | 0 | 0.0 | Skilled worker hours | Labour on the excluded bicycle is not indemnifiable. [n=3, medians=[0.0, 0.0, 0.0]] calc: Not priced: labour serves the excluded bicycle repair. [ens base med 0.0, a/b 0.0/0.0] |
| 9 | 34.35 | 44.66 | 47.6 | 0.9433333333333334 | Vehicle costs | One attendance is allowable for indemnifiable building work. [n=3, medians=[47.6, 47.6, 48.0]] calc: One locksmith attendance: €40 net × 1.19 = €47.60 gross. [ens base med 35.0, a/b 29.16/31.7] |
| 10 | 28.71 | 37.32 | 36.0 | 0.85 | Assembly costs | Fitting the replacement door lock restores security after forced entry. [n=3, medians=[29.75, 36.0, 38.68]] calc: Lock fitting operation, separate from stated hours: €25 net × 1.19 = €29.75 gross. [ens base med 38.5, a/b 28.22/32.32] |
| 11 | 9.00 | 11.70 | 17.85 | 0.8166666666666667 | Miscellaneous items | Reasonable small materials support the covered lock installation. [n=3, medians=[11.9, 17.85, 21.0]] calc: Lock-installation sundries: €15 net × 1.19 = €17.85 gross. [ens base med 10.5, a/b 6.15/7.77] |
| 12 | 35.88 | 46.64 | 53.55 | 0.9333333333333333 | Apprentice hours | Apprentice labour on the affected door lock is indemnifiable. [n=3, medians=[47.6, 53.55, 57.0]] calc: 1 apprentice hour × €40 net × 1.19 = €47.60 gross. [ens base med 35.0, a/b 28.46/31.15] |
| 13 | 54.27 | 70.55 | 77.35 | 0.96 | Skilled worker hours | Skilled labour to replace and secure the damaged lock is reasonable. [n=3, medians=[77.35, 77.35, 80.0]] calc: 1 skilled hour × €65 net × 1.19 = €77.35 gross. [ens base med 52.5, a/b 44.35/47.91] |
- **Result (game 22, run by the VM; alpha-only from our own rows, the VM's own log is not in this repo):** net -1,244 (leaderboard), 2 lines. 5th overall, 16,385. Line 1: our a about 72 was above t (accepted by 1 of 11, income 72) while we paid 523 on 11 rival bills of 26-68 that we accepted. Line 2: a about 594 was at or below t (3 of 11 accepted, 8 rejected at 1.5x, income 1,781) but we paid 2,574 on rival bills of 313-560, rejecting 3 of 11 of them. Total income 1,853, paid 3,097.
- note: entries for games 22 and 23 were written by the VM runner (gpt-6-luna) and copied here from /opt/c2f/GAME_LOG.md; main had none.
- **Result (game 27, run by the VM; alpha-only from our own rows):** net +1,008 (leaderboard), the best of our last six games. 6th overall, 16,057 (Kiebler jumped to 18,840 with +20,488 in this game; FDN 24,800, 404 107,949). 4 lines, income 18,052, paid 17,044.
  - Line 1: a about 861 accepted by 5 of 11, income 12,058, but we also paid 10,775 on rival bills of 407-1,400 (rejected 3 of 11). Line 2: a about 319, 9 of 11 accepted (income 3,823); we rejected 8 of 11 incoming bills of 270-494 and paid 4,971 (the under-pricing signature again, t >= 494 vs a 319). Line 3: a about 38, paid 757 (rejected 6 of 11 bills of 41-74). Line 4: a about 244, 7 of 11 accepted.
  - First game with PR #11's per-model calibration reference on the VM (expected k_a about 1.46 / k_b about 1.31 for gpt-6-luna); the VM's settings line is not visible from this repo.
- **Game 28 (19:00:00 UTC) has not been played yet at the time of this entry.** K_INSPECT 1.5 (main 950922e) should show in its settings line.
- **Result (game 28, run by the VM; alpha-only from our own rows):** net 0 (leaderboard); no priced line carried money (a single zero-priced line, 22 transaction rows). 5th overall afterwards.
- **Result (game 29, run by the VM, first game on gpt-5.6-luna with C2F_CALIB=0 per the VM change at 19:03 UTC, K_OTHER_BASE 0.85, K_INSPECT 1.5):** net +5,718 (leaderboard), our best game since game 5. 5th overall, 21,775 (404 120,170; TRINNERS 38,976; Kiebler 30,306; Humble 27,659). 2 lines, income 17,538, paid 11,820.
  - Line 1: a about 1,015, 3 of 11 accepted and 8 rejected at 1.5x (income 15,218); we paid 9,588 on rival bills of 400-1,532 (rejected 2 of 11). Line 2: a about 387, 6 of 11 accepted (income 2,320); paid 2,232 on bills of 250-452 (rejected 3 of 11).
  - Both lines priced at or below t on the issuer side, and the insurer side rejected only 2-3 of 11 incoming bills, the first game in a while without the heavy wrongful-reject leak.
- **Result (game 30, run by the VM; alpha-only from our own rows):** net 0 (leaderboard). 10 lines, all priced a = b = 0 (110 of our bills at 0, 110 bills received, none above 0 after rejection, 24 accepted at 0). No loss, no gain. 5th overall, 21,775 (404 122,486; TRINNERS 41,165; Kiebler 32,756; Humble 30,272). Five other teams made +2.0k to +2.6k in this game.
  - Likely cause of the others' gain (not verifiable from our own rows): they billed lines that were excluded and some insurers accepted. That is the "charge-all" idea from PR #6, which we left out on honesty grounds; the leaderboard now shows it paying, so it is a team/pitch decision to revisit.
  - main now contains PR #13 (merge bced796); PR #14 (calibration fix) is still open and unmerged.



## Game 24 - 2026-11-21 18:06:55 UTC
- status: **PHASE-1 fast submit 13 lines (1 sample; overwritten by final)**, elapsed 13.8s, model `gpt-6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30), calib k_a=0.914 k_b=0.869
- lines: 13, sum a = 1113.51, sum b = 1232.58

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 604.19 | 660.45 | 770.0 | 0.96 | Bicycle frame replacement | The stated theft damage requires a standard-grade replacement; scheduled agreed value is EUR 3,500. [calib k_a 0.914 k_b 0.869: a/b 661.04/760.01 -> 604.19/660.45] |
| 2 | 166.21 | 191.21 | 224.0 | 0.96 | Bicycle brake replacement | Brakes are stated as damaged; estimate reflects standard e-bike brake components and replacement. [calib k_a 0.914 k_b 0.869: a/b 181.85/220.04 -> 166.21/191.21] |
| 3 | 20.75 | 22.76 | 31.499999999999996 | 0.85 | Shipping | Reasonable delivery of replacement repair parts is indemnifiable under repair-cost rules. [calib k_a 0.914 k_b 0.869: a/b 22.7/26.19 -> 20.75/22.76] |
| 4 | 28.96 | 31.14 | 42.0 | 0.82 | Vehicle costs | A reasonable trade attendance/travel charge for the bicycle repair is ancillary to covered work. [calib k_a 0.914 k_b 0.869: a/b 31.69/35.84 -> 28.96/31.14] |
| 5 | 124.22 | 145.21 | 175.0 | 0.9 | Assembly costs | Fitting and adjustment of the replacement frame and brakes are necessary repair work. [calib k_a 0.914 k_b 0.869: a/b 135.91/167.1 -> 124.22/145.21] |
| 6 | 10.21 | 11.81 | 17.5 | 0.8 | Miscellaneous items | Modest consumed fixings or sundries are allowable when attributable to the covered repair. [calib k_a 0.914 k_b 0.869: a/b 11.17/13.59 -> 10.21/11.81] |
| 7 | 31.71 | 32.77 | 42.0 | 0.9 | Apprentice hours | One hour of apprentice labour is allowable for necessary repair work at customary trade rates. [calib k_a 0.914 k_b 0.869: a/b 34.69/37.71 -> 31.71/32.77] |
| 8 | 51.57 | 52.90 | 66.5 | 0.94 | Skilled worker hours | One skilled hour is plausible for frame and brake replacement; estimate uses customary German rates. [calib k_a 0.914 k_b 0.869: a/b 56.42/60.87 -> 51.57/52.9] |
| 9 | 28.96 | 31.14 | 42.0 | 0.9 | Vehicle costs | Reasonable locksmith travel to the recovery location is expressly covered recovery attendance. [calib k_a 0.914 k_b 0.869: a/b 31.69/35.84 -> 28.96/31.14] |
| 10 | 3.12 | 6.06 | 17.5 | 0.76 | Assembly costs | Only modest assembly or removal directly needed to release the bicycle is recoverable; broader work is not. [calib k_a 0.914 k_b 0.869: a/b 3.41/6.97 -> 3.12/6.06] |
| 11 | 5.62 | 6.75 | 10.5 | 0.86 | Miscellaneous items | Cutting consumables used to remove the seized lock are necessary recovery sundries. [calib k_a 0.914 k_b 0.869: a/b 6.15/7.77 -> 5.62/6.75] |
| 12 | 0.00 | 0.00 | 0 | 0.75 | Apprentice hours | Recovery labour is covered, but an apprentice hour is not established by the described locksmith attendance. |
| 13 | 37.99 | 40.38 | 52.5 | 0.96 | Skilled worker hours | Skilled locksmith labour to cut the seized lock is directly necessary to recover the bicycle. [calib k_a 0.914 k_b 0.869: a/b 41.57/46.47 -> 37.99/40.38] |

## Game 24 - 2026-11-21 18:07:01 UTC
- status: **submitted 13 lines**, elapsed 20.4s, model `gpt-6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30), calib k_a=0.914 k_b=0.869
- lines: 13, sum a = 1122.94, sum b = 1279.37

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 689.80 | 756.13 | 1012.0 | 0.9566666666666667 | Bicycle frame replacement | Frame damage is reported; price assumes standard-grade e-bike frame, not an upgrade. [n=3, medians=[833.0, 1012.0, 1071.0]] calc: 1 frame x €900 net = €900; x 1.19 = €1,071 gross [ens base med 770.0, a/b 656.84/758.83] [calib k_a 0.914 k_b 0.869: a/b 754.7/870.12 -> 689.8/756.13] |
| 2 | 160.62 | 186.42 | 214.2 | 0.9533333333333333 | Bicycle brake replacement | Brake damage is reported; replacement is limited to pre-loss grade. [n=3, medians=[142.8, 214.2, 262.0]] calc: 1 brake set x €180 net = €180; x 1.19 = €214.20 gross [ens base med 224.0, a/b 176.83/219.18] [calib k_a 0.914 k_b 0.869: a/b 175.73/214.52 -> 160.62/186.42] |
| 3 | 20.45 | 25.27 | 30.0 | 0.8566666666666667 | Shipping | Reasonable delivery of replacement parts for covered repair. [n=3, medians=[29.75, 30.0, 35.7]] calc: One parts delivery x €25 net = €25; x 1.19 = €29.75 gross [ens base med 31.499999999999996, a/b 22.42/26.01] [calib k_a 0.914 k_b 0.869: a/b 22.37/29.08 -> 20.45/25.27] |
| 4 | 29.98 | 37.05 | 41.65 | 0.8566666666666667 | Vehicle costs | One necessary attendance for the bicycle repair; travel charged once. [n=3, medians=[41.65, 41.65, 48.0]] calc: One repair visit x €35 net = €35; x 1.19 = €41.65 gross [ens base med 42.0, a/b 31.69/35.84] [calib k_a 0.914 k_b 0.869: a/b 32.8/42.64 -> 29.98/37.05] |
| 5 | 43.52 | 53.78 | 30.0 | 0.7733333333333333 | Assembly costs | Assembly and fitting of the replaced frame and brakes are repair work. [n=3, medians=[0.0, 30.0, 116.03]] calc: 1.5 skilled hours x €65 net = €97.50; x 1.19 = €116.03 gross [ens base med 133.0, a/b 91.48/107.72] [calib k_a 0.914 k_b 0.869: a/b 47.61/61.89 -> 43.52/53.78] |
| 6 | 9.98 | 12.34 | 17.85 | 0.8066666666666666 | Miscellaneous items | Reasonable small consumables supporting the covered repair. [n=3, medians=[12.0, 17.85, 17.85]] calc: Repair sundries allowance €15 net; x 1.19 = €17.85 gross [ens base med 17.5, a/b 10.83/13.35] [calib k_a 0.914 k_b 0.869: a/b 10.92/14.2 -> 9.98/12.34] |
| 7 | 30.83 | 38.11 | 48.0 | 0.8933333333333333 | Apprentice hours | One hour of assisting repair labour is plausibly needed. [n=3, medians=[41.65, 48.0, 53.55]] calc: 1 apprentice hour x €35 net = €35; x 1.19 = €41.65 gross [ens base med 35.0, a/b 28.7/31.3] [calib k_a 0.914 k_b 0.869: a/b 33.73/43.85 -> 30.83/38.11] |
| 8 | 55.07 | 68.07 | 77.35 | 0.94 | Skilled worker hours | Skilled labour is appropriate for frame and brake replacement. [n=3, medians=[77.0, 77.35, 77.35]] calc: 1 skilled hour x €65 net = €65; x 1.19 = €77.35 gross [ens base med 66.5, a/b 55.32/60.01] [calib k_a 0.914 k_b 0.869: a/b 60.25/78.33 -> 55.07/68.07] |
| 9 | 30.21 | 37.33 | 41.65 | 0.92 | Vehicle costs | On-site attendance was necessary to release the recovered bicycle. [n=3, medians=[41.65, 41.65, 48.0]] calc: One locksmith attendance x €35 net = €35; x 1.19 = €41.65 gross [ens base med 42.0, a/b 31.69/35.84] [calib k_a 0.914 k_b 0.869: a/b 33.05/42.96 -> 30.21/37.33] |
| 10 | 0.00 | 0.00 | 0 | 0.3166666666666667 | Assembly costs | Recovery work to remove the lock is covered; no unrelated fitting assumed. [n=3, medians=[0.0, 0.0, 38.68]] calc: Cutting and releasing seized lock, 0.5 skilled hour x €65 net = €32.50; x 1.19 = €38.68 gross [ens base med 17.5, a/b 3.41/6.97] |
| 11 | 5.18 | 6.40 | 10.0 | 0.7666666666666667 | Miscellaneous items | Consumables plausibly used to cut the seized lock. [n=3, medians=[9.52, 10.0, 11.9]] calc: Cutting-disc and small consumables €10 net; x 1.19 = €11.90 gross [ens base med 10.5, a/b 5.88/7.57] [calib k_a 0.914 k_b 0.869: a/b 5.67/7.37 -> 5.18/6.4] |
| 12 | 0.00 | 0.00 | 48.0 | 0.8 | Apprentice hours | Limited assisting time plausible; recovery costs remain subject to €1,000 cap. [n=3, medians=[10.41, 48.0, 53.55]] calc: 0.25 apprentice hour x €35 net = €8.75; x 1.19 = €10.41 gross [ens base med 0.0, a/b 0.0/0.0] |
| 13 | 47.30 | 58.47 | 77.0 | 0.9266666666666666 | Skilled worker hours | Skilled locksmith work to cut and release the lock is recovery cost. [n=3, medians=[38.68, 77.0, 77.35]] calc: 0.5 skilled hour x €65 net = €32.50; x 1.19 = €38.68 gross [ens base med 52.5, a/b 41.35/46.05] [calib k_a 0.914 k_b 0.869: a/b 51.75/67.28 -> 47.3/58.47] |

## Game 25 - 2026-11-21 18:20:14 UTC
- status: **PHASE-1 fast submit 16 lines (1 sample; overwritten by final)**, elapsed 14.6s, model `gpt-6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30), calib k_a=0.800 k_b=0.800
- lines: 16, sum a = 325.37, sum b = 399.02

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 50.18 | 65.23 | 80.0 | 0.96 | Filling valve (internal frost-burst fitting) | Frost-fractured internal fitting and necessary renewal are covered; price includes valve and fitting labour. calc: 1 valve €35 net + 0.5 h × €65 net labour = €67.50 net × 1.19 [calib k_a 0.800 k_b 0.800: a/b 62.73/81.54 -> 50.18/65.23] |
| 2 | 20.18 | 26.23 | 37.0 | 0.85 | Connection hose | Renewal is covered if required with the fractured fitting; the description makes that plausible. calc: 1 hose €15 net + 0.25 h × €65 net labour = €31.25 net × 1.19 [calib k_a 0.800 k_b 0.800: a/b 25.23/32.79 -> 20.18/26.23] |
| 3 | 159.34 | 183.19 | 232.0 | 0.96 | Senior installer hours | Three hours of repair labour is plausible for fitting renewal and related leak-location work. calc: 3 h × €65 net/h = €195 net × 1.19 [calib k_a 0.800 k_b 0.800: a/b 199.17/228.99 -> 159.34/183.19] |
| 4 | 7.75 | 10.08 | 14.0 | 0.9 | Auxiliary and cleaning material | Consumables used in the covered fitting repair are indemnifiable. calc: 1 materials allowance €12 net × 1.19 [calib k_a 0.800 k_b 0.800: a/b 9.69/12.6 -> 7.75/10.08] |
| 5 | 31.72 | 41.23 | 48.0 | 0.9 | Vehicle costs | One attendance supporting covered repair work is indemnifiable; travel is charged once. calc: 1 attendance/vehicle charge €40 net × 1.19 [calib k_a 0.800 k_b 0.800: a/b 39.65/51.54 -> 31.72/41.23] |
| 6 | 56.20 | 73.06 | 95.0 | 0.97 | Thermal imaging camera (leak detection) | Thermal imaging is leak location; investigation is covered and within the shared event cap. calc: 1 camera-use charge €80 net × 1.19; leak-location total subject to €2,500 gross event cap [calib k_a 0.800 k_b 0.800: a/b 70.25/91.33 -> 56.2/73.06] |
| 7 | 0.00 | 0.00 | 0 | 0.0 | Facade frost damage from outdoor freeze-thaw | External frost peril is optional and the schedule does not show it agreed. calc: Not covered; €0 |
| 8 | 0.00 | 0.00 | 0 | 0.0 | Loose plaster removal | Removal follows excluded external frost damage. calc: Not covered; €0 |
| 9 | 0.00 | 0.00 | 0 | 0.0 | Base plaster | Substrate work is consequential to excluded facade damage. calc: Not covered; €0 |
| 10 | 0.00 | 0.00 | 0 | 0.0 | Premium insulated render system (upgrade on former plain pla | Underlying frost damage is excluded; the premium system is also an upgrade. calc: Not covered; €0 |
| 11 | 0.00 | 0.00 | 0 | 0.0 | Newly plastered substrate | Substrate work serves excluded external surface reinstatement. calc: Not covered; €0 |
| 12 | 0.00 | 0.00 | 0 | 0.0 | Facade paint (4 coats) | Finish coats on the excluded facade work are not indemnifiable. calc: Not covered; €0 |
| 13 | 0.00 | 0.00 | 0 | 0.0 | Repaint of undamaged elevations | Undamaged elevations are outside the affected area and are explicitly excluded. calc: Not covered; €0 |
| 14 | 0.00 | 0.00 | 0 | 0.0 | Priming | Priming supports excluded external surface work. calc: Not covered; €0 |
| 15 | 0.00 | 0.00 | 0 | 0.0 | Painter hours | Painter labour supports the excluded facade reinstatement. calc: Not covered; €0 |
| 16 | 0.00 | 0.00 | 0 | 0.0 | Flat rate | Unspecified bundled facade work cannot be indemnified where its principal work is excluded. calc: Not covered; €0 |

## Game 25 - 2026-11-21 18:20:17 UTC
- status: **submitted 16 lines**, elapsed 16.9s, model `gpt-6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.70, small-b x1.30), calib k_a=0.800 k_b=0.800
- lines: 16, sum a = 296.43, sum b = 362.22

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 29.35 | 38.16 | 42.0 | 0.96 | Filling valve (internal frost-burst fitting) | Frost-fractured internal fitting and necessary renewal are covered; price includes valve and fitting labour. [n=3, medians=[41.65, 42.0, 80.0]] calc: 1 valve €35 net + 0.5 h × €65 net labour = €67.50 net × 1.19 [ens base med 45.5, a/b 37.8/41.35] [calib k_a 0.800 k_b 0.800: a/b 36.69/47.7 -> 29.35/38.16] |
| 2 | 14.29 | 18.58 | 22.0 | 0.9 | Connection hose | Renewal is covered if required with the fractured fitting; the description makes that plausible. [n=3, medians=[17.85, 22.0, 37.0]] calc: 1 hose €15 net + 0.25 h × €65 net labour = €31.25 net × 1.19 [ens base med 24.5, a/b 18.19/20.92] [calib k_a 0.800 k_b 0.800: a/b 17.86/23.22 -> 14.29/18.58] |
| 3 | 155.02 | 178.38 | 232.0 | 0.9666666666666667 | Senior installer hours | Three hours of repair labour is plausible for fitting renewal and related leak-location work. [n=3, medians=[232.0, 232.0, 232.05]] calc: 3 h × €65 net/h = €195 net × 1.19 [ens base med 220.5, a/b 187.82/216.64] [calib k_a 0.800 k_b 0.800: a/b 193.78/222.98 -> 155.02/178.38] |
| 4 | 8.72 | 11.34 | 17.0 | 0.9166666666666666 | Auxiliary and cleaning material | Consumables used in the covered fitting repair are indemnifiable. [n=3, medians=[14.0, 17.0, 17.85]] calc: 1 materials allowance €12 net × 1.19 [ens base med 14.0, a/b 9.4/11.21] [calib k_a 0.800 k_b 0.800: a/b 10.9/14.17 -> 8.72/11.34] |
| 5 | 24.91 | 32.38 | 48.0 | 0.8933333333333333 | Vehicle costs | One attendance supporting covered repair work is indemnifiable; travel is charged once. [n=3, medians=[47.6, 48.0, 48.0]] calc: 1 attendance/vehicle charge €40 net × 1.19 [ens base med 31.499999999999996, a/b 24.46/27.32] [calib k_a 0.800 k_b 0.800: a/b 31.14/40.48 -> 24.91/32.38] |
| 6 | 64.14 | 83.38 | 95.2 | 0.9633333333333333 | Thermal imaging camera (leak detection) | Thermal imaging is leak location; investigation is covered and within the shared event cap. [n=3, medians=[95.0, 95.2, 137.0]] calc: 1 camera-use charge €80 net × 1.19; leak-location total subject to €2,500 gross event cap [ens base med 125.99999999999999, a/b 87.48/103.83] [calib k_a 0.800 k_b 0.800: a/b 80.17/104.22 -> 64.14/83.38] |
| 7 | 0.00 | 0.00 | 0 | 0.0 | Facade frost damage from outdoor freeze-thaw | External frost peril is optional and the schedule does not show it agreed. [n=3, medians=[0.0, 0.0, 0.0]] calc: Not covered; €0 [ens base med 0.0, a/b 0.0/0.0] |
| 8 | 0.00 | 0.00 | 0 | 0.0 | Loose plaster removal | Removal follows excluded external frost damage. [n=3, medians=[0.0, 0.0, 0.0]] calc: Not covered; €0 [ens base med 0.0, a/b 0.0/0.0] |
| 9 | 0.00 | 0.00 | 0 | 0.0 | Base plaster | Substrate work is consequential to excluded facade damage. [n=3, medians=[0.0, 0.0, 0.0]] calc: Not covered; €0 [ens base med 0.0, a/b 0.0/0.0] |
| 10 | 0.00 | 0.00 | 0 | 0.0 | Premium insulated render system (upgrade on former plain pla | Underlying frost damage is excluded; the premium system is also an upgrade. [n=3, medians=[0.0, 0.0, 0.0]] calc: Not covered; €0 [ens base med 0.0, a/b 0.0/0.0] |
| 11 | 0.00 | 0.00 | 0 | 0.0 | Newly plastered substrate | Substrate work serves excluded external surface reinstatement. [n=3, medians=[0.0, 0.0, 0.0]] calc: Not covered; €0 [ens base med 0.0, a/b 0.0/0.0] |
| 12 | 0.00 | 0.00 | 0 | 0.0 | Facade paint (4 coats) | Finish coats on the excluded facade work are not indemnifiable. [n=3, medians=[0.0, 0.0, 0.0]] calc: Not covered; €0 [ens base med 0.0, a/b 0.0/0.0] |
| 13 | 0.00 | 0.00 | 0 | 0.0 | Repaint of undamaged elevations | Undamaged elevations are outside the affected area and are explicitly excluded. [n=3, medians=[0.0, 0.0, 0.0]] calc: Not covered; €0 [ens base med 0.0, a/b 0.0/0.0] |
| 14 | 0.00 | 0.00 | 0 | 0.0 | Priming | Priming supports excluded external surface work. [n=3, medians=[0.0, 0.0, 0.0]] calc: Not covered; €0 [ens base med 0.0, a/b 0.0/0.0] |
| 15 | 0.00 | 0.00 | 0 | 0.0 | Painter hours | Painter labour supports the excluded facade reinstatement. [n=3, medians=[0.0, 0.0, 0.0]] calc: Not covered; €0 [ens base med 0.0, a/b 0.0/0.0] |
| 16 | 0.00 | 0.00 | 0 | 0.0 | Flat rate | Unspecified bundled facade work cannot be indemnified where its principal work is excluded. [n=3, medians=[0.0, 0.0, 0.0]] calc: Not covered; €0 [ens base med 0.0, a/b 0.0/0.0] |
- **Result (game 24, run by the VM; alpha-only from our own rows):** net +918 (leaderboard), our best since game 15. 4th overall, 17,406 (404 108,113, Humble Legends 21,565). 13 lines, income 6,402, paid 5,484.
  - Line 1: a about 690, 5 of 11 accepted, 6 rejected at 1.5x, income 3,449 (best line). Lines 2-9, 13 earned 80-800 each.
  - Leaks: line 10 we zeroed (a=b=0) but the 9 rival bills of about 30-97 we rejected were fair, so t >= 97 and we paid 945 (a coverage miss: the line was covered); line 5 we rejected 10 of 11 incoming bills of 57-106 and paid 1,018; line 2 paid 958.
  - The VM's own log is not in this repo; PR #11 says the VM runs gpt-6-luna with calib k_a 0.914 / k_b 0.869 fitted on 7 lines (not the 1.28 / 1.15 fitted here on gpt-5.6-luna).
- **Result (game 25, run by the VM; alpha-only from our own rows):** net -1,710 (leaderboard). 5th overall, 15,696 (FDN passed us at 16,243; 404 107,762). 6 lines, income 3,021, paid 4,731.
  - Signature of under-pricing on every covered line: our a was accepted by 9-10 of 11 insurers (lines 1, 2, 3, 5) and we rejected 9-10 of 11 incoming bills, which were fair. Line 3: a about 155, 10 of 11 accepted, income 1,783; the bills we rejected were 195-279 (so t >= 279, our a about 1.8x low) and we paid 3,699. Line 1: a about 29 vs rejected bills 41-51 (paid 565). Line 2: a about 14 vs bills 18-26. Lines 4-6 small.
  - First game after the calibration guard? No: the push to main (3b3b989) landed at 18:21, after this game; the VM still ran the old code (calib k 0.914 / 0.869 from n_a 7 if gpt-6-luna calibration was active).

## Game 26 - 2026-11-21 18:33:31 UTC
- status: **PHASE-1 fast submit 11 lines (1 sample; overwritten by final)**, elapsed 11.0s, model `gpt-6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), calib k_a=0.800 k_b=0.800
- lines: 11, sum a = 137.98, sum b = 150.41

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 0.00 | 0.00 | 0 | 0.0 | Upgrade to premium carbon frame (elective, bicycle recovered | Elective premium upgrade; recovered bicycle was undamaged, so no repair cost is insured. |
| 2 | 0.00 | 0.00 | 0 | 0.0 | Brake replacement as part of routine service | Routine service, not theft damage; the bicycle was recovered undamaged. |
| 3 | 0.00 | 0.00 | 0 | 0.0 | Full drivetrain service and tune-up | Servicing and tuning are excluded, and no theft damage to the bicycle is established. |
| 4 | 0.00 | 0.00 | 0 | 0.0 | Shipping | Shop shipping relates to elective work, not the covered recovery transport. |
| 5 | 0.00 | 0.00 | 0 | 0.0 | Vehicle costs | Shop vehicle costs relate to elective work; recovery-site attendance is separately invoiced. |
| 6 | 0.00 | 0.00 | 0 | 0.0 | Assembly costs | Assembly supports elective frame/service work on an undamaged bicycle. |
| 7 | 0.00 | 0.00 | 0 | 0.0 | Apprentice hours | Labour belongs to the predominantly elective service and upgrade invoice. |
| 8 | 0.00 | 0.00 | 0 | 0.0 | Skilled worker hours | Labour belongs to the predominantly elective service and upgrade invoice. |
| 9 | 55.14 | 59.39 | 80.75 | 0.95 | Locksmith call-out to recovery site | Necessary attendance to release the recovered stolen bicycle; recovery costs share the €500 mobility cap. [calib k_a 0.800 k_b 0.800: a/b 68.92/74.24 -> 55.14/59.39] |
| 10 | 35.24 | 39.20 | 55.25 | 0.95 | Cut and remove seized lock to release bicycle | Cutting the lock was necessary to recover the bicycle; estimate allows for two units and VAT. [calib k_a 0.800 k_b 0.800: a/b 44.05/49.0 -> 35.24/39.2] |
| 11 | 47.60 | 51.82 | 72.25 | 0.9 | Skilled worker hours | One skilled hour plausibly performs recovery work; capped with other mobility-class recovery costs. [calib k_a 0.800 k_b 0.800: a/b 59.5/64.77 -> 47.6/51.82] |

## Game 26 - 2026-11-21 18:33:36 UTC
- status: **submitted 11 lines**, elapsed 16.1s, model `gpt-6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), calib k_a=0.800 k_b=0.800
- lines: 11, sum a = 127.62, sum b = 165.90

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 0.00 | 0.00 | 0 | 0.0 | Upgrade to premium carbon frame (elective, bicycle recovered | The bike was recovered undamaged; the frame change was elective. [n=3, medians=[0.0, 0.0, 0.0]] calc: Elective upgrade to an undamaged recovered bike; no indemnifiable work. [ens base med 0.0, a/b 0.0/0.0] |
| 2 | 0.00 | 0.00 | 0 | 0.0 | Brake replacement as part of routine service | Routine service is excluded; no theft-related brake damage is reported. [n=3, medians=[0.0, 0.0, 0.0]] calc: Routine servicing, not theft damage repair. [ens base med 0.0, a/b 0.0/0.0] |
| 3 | 0.00 | 0.00 | 0 | 0.0 | Full drivetrain service and tune-up | The work is servicing, not making good theft damage. [n=3, medians=[0.0, 0.0, 0.0]] calc: Service and tune-up are excluded upkeep. [ens base med 0.0, a/b 0.0/0.0] |
| 4 | 0.00 | 0.00 | 41.65 | 0.4 | Shipping | Ancillary charges share the fate of the excluded work. [n=3, medians=[0.0, 41.65, 47.6]] calc: Shipping supports excluded frame upgrade and servicing. [ens base med 0.0, a/b 0.0/0.0] |
| 5 | 0.00 | 0.00 | 0 | 0.049999999999999996 | Vehicle costs | Ancillary charges share the fate of the excluded work. [n=3, medians=[0.0, 0.0, 0.0]] calc: Vehicle costs support excluded frame upgrade and servicing. [ens base med 0.0, a/b 0.0/0.0] |
| 6 | 0.00 | 0.00 | 0 | 0.0 | Assembly costs | The assembly relates to elective, non-indemnifiable work. [n=3, medians=[0.0, 0.0, 0.0]] calc: Assembly supports elective frame replacement and servicing. [ens base med 0.0, a/b 0.0/0.0] |
| 7 | 0.00 | 0.00 | 0 | 0.0 | Apprentice hours | Labour on the elective upgrade and service is excluded. [n=3, medians=[0.0, 0.0, 0.0]] calc: 1 h x €35 net/h x 1.19 = €41.65, but allocated to excluded work. [ens base med 0.0, a/b 0.0/0.0] |
| 8 | 0.00 | 0.00 | 0 | 0.0 | Skilled worker hours | Labour on the elective upgrade and service is excluded. [n=3, medians=[0.0, 0.0, 0.0]] calc: 1 h x €65 net/h x 1.19 = €77.35, but allocated to excluded work. [ens base med 0.0, a/b 0.0/0.0] |
| 9 | 44.01 | 57.21 | 47.6 | 0.9633333333333333 | Locksmith call-out to recovery site | Necessary attendance to release the recovered bicycle; within the €500 mobility limit. [n=3, medians=[47.6, 47.6, 47.6]] calc: 1 attendance x €40 net x 1.19 = €47.60 gross. [ens base med 89.25, a/b 73.92/80.76] [calib k_a 0.800 k_b 0.800: a/b 55.01/71.51 -> 44.01/57.21] |
| 10 | 34.06 | 44.27 | 47.6 | 0.9566666666666667 | Cut and remove seized lock to release bicycle | Cutting the seized lock was necessary to recover the bicycle. [n=3, medians=[35.7, 47.6, 53.55]] calc: 2 pcs x €20 net each x 1.19 = €47.60 gross; locksmith labour priced separately. [ens base med 55.25, a/b 44.42/49.3] [calib k_a 0.800 k_b 0.800: a/b 42.57/55.34 -> 34.06/44.27] |
| 11 | 49.55 | 64.42 | 77.35 | 0.9133333333333333 | Skilled worker hours | Recovery labour is covered; reasonable for the lock-release work. [n=3, medians=[77.35, 77.35, 77.35]] calc: 1 h x €65 net/h x 1.19 = €77.35 gross. [ens base med 72.25, a/b 59.5/64.77] [calib k_a 0.800 k_b 0.800: a/b 61.94/80.52 -> 49.55/64.42] |
- **Result (game 26, run by the VM; alpha-only from our own rows):** net -646 (leaderboard). 5th overall, 15,050 (FDN 16,297, 404 108,863). Income 948, paid 1,594. Only three lines carried money (lines 9-11); the others were zero.
  - Line 10: a about 34 accepted by 10 of 11; we rejected 9 of 11 incoming bills of 43-99 (all fair) and paid 1,099. Almost the same numbers as game 23 line 10 (a about 29, bills 43-100, paid 1,088): the same line shape came back with t >= 99 again, so a past-lines memory of our own bounds would have fixed this one. Line 9: a about 44, paid 248; line 11: a about 50, paid 246.
  - VM settings line (base K 0.85, k_a=1.000) not visible from this repo; first game after main 0a168de was pushed at 18:23, so the VM should have been on it.

## Game 27 - 2026-11-21 18:46:48 UTC
- status: **PHASE-1 fast submit 4 lines (1 sample; overwritten by final)**, elapsed 7.8s, model `gpt-6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), calib k_a=0.800 k_b=0.800
- lines: 4, sum a = 1122.13, sum b = 1307.67

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 528.37 | 606.10 | 765.0 | 0.97 | Leak detection and moisture measurement for the kitchen sink | Necessary source location and moisture measurements; two technicians for seven hours support the labour allowance. [calib k_a 0.800 k_b 0.800: a/b 660.46/757.62 -> 528.37/606.1] |
| 2 | 313.73 | 372.48 | 467.5 | 0.99 | Freeing, repair and re-insulation of the leaking kitchen sin | Pinhole leak and matching 1.5-metre-plus copper replacement documented; includes necessary access and like-for-like lagging. [calib k_a 0.800 k_b 0.800: a/b 392.16/465.6 -> 313.73/372.48] |
| 3 | 22.05 | 25.44 | 38.25 | 0.9 | Vehicle costs | One customary contractor travel charge is indemnifiable; duplicate or excessive vehicle charges are not. [calib k_a 0.800 k_b 0.800: a/b 27.56/31.8 -> 22.05/25.44] |
| 4 | 257.98 | 303.65 | 382.5 | 0.98 | Drying of the kitchen floor and wall base, incl. condensatio | Moisture damage is documented and normal readings followed seven days of necessary condensation drying. [calib k_a 0.800 k_b 0.800: a/b 322.47/379.56 -> 257.98/303.65] |

## Game 27 - 2026-11-21 18:46:52 UTC
- status: **submitted 4 lines**, elapsed 11.9s, model `gpt-6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), calib k_a=0.800 k_b=0.800
- lines: 4, sum a = 1462.54, sum b = 1683.62

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 861.27 | 985.86 | 1131.0 | 0.9833333333333333 | Leak detection and moisture measurement for the kitchen sink | Necessary source investigation and moisture measurement; description records two technicians present 7 hours. [n=3, medians=[1131.0, 1131.0, 1131.0]] calc: 2 technicians × 7 h × €65 + €40 attendance = €950 net; × 1.19 [ens base med 1360.0, a/b 1178.45/1349.86] [calib k_a 0.800 k_b 0.800: a/b 1076.59/1232.32 -> 861.27/985.86] |
| 2 | 318.57 | 364.23 | 315.0 | 0.99 | Freeing, repair and re-insulation of the leaking kitchen sin | Pinhole leak and 1.5 m pipe replacement are documented; reasonable access and matching insulation included. [n=3, medians=[309.0, 315.0, 428.0]] calc: 4 h × €65 + €100 copper, fittings, lagging = €360 net; × 1.19 [ens base med 663.0, a/b 576.84/660.17] [calib k_a 0.800 k_b 0.800: a/b 398.21/455.29 -> 318.57/364.23] |
| 3 | 38.50 | 50.06 | 48.0 | 0.95 | Vehicle costs | One reasonable travel charge is indemnifiable; only one per contractor invoice. [n=3, medians=[48.0, 48.0, 48.0]] calc: 1 vehicle attendance × €40 net; × 1.19 [ens base med 76.5, a/b 56.54/64.87] [calib k_a 0.800 k_b 0.800: a/b 48.13/62.57 -> 38.5/50.06] |
| 4 | 244.20 | 283.47 | 333.0 | 0.9833333333333333 | Drying of the kitchen floor and wall base, incl. condensatio | Moisture from the escape was established; one dryer ran seven days until readings normalized. [n=3, medians=[321.0, 333.0, 411.0]] calc: 7 days dryer × €20 + 2 h labour × €65 = €270 net; × 1.19 [ens base med 382.5, a/b 321.77/379.06] [calib k_a 0.800 k_b 0.800: a/b 305.25/354.34 -> 244.2/283.47] |
- **Result (game 27, run by the VM; alpha-only from our own rows):** net +1,008 (leaderboard), the best of our last six games. 6th overall, 16,057 (Kiebler jumped to 18,840 with +20,488 in this game; FDN 24,800, 404 107,949). 4 lines, income 18,052, paid 17,044.
  - Line 1: a about 861 accepted by 5 of 11, income 12,058, but we also paid 10,775 on rival bills of 407-1,400 (rejected 3 of 11). Line 2: a about 319, 9 of 11 accepted (income 3,823); we rejected 8 of 11 incoming bills of 270-494 and paid 4,971 (the under-pricing signature again, t >= 494 vs a 319). Line 3: a about 38, paid 757 (rejected 6 of 11 bills of 41-74). Line 4: a about 244, 7 of 11 accepted.
  - First game with PR #11's per-model calibration reference on the VM (expected k_a about 1.46 / k_b about 1.31 for gpt-6-luna); the VM's settings line is not visible from this repo.
- **Game 28 (19:00:00 UTC) has not been played yet at the time of this entry.** K_INSPECT 1.5 (main 950922e) should show in its settings line.

## Game 28 - 2026-11-21 19:00:05 UTC
- status: **PHASE-1 fast submit 1 lines (1 sample; overwritten by final)**, elapsed 5.0s, model `gpt-6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), calib k_a=0.811 k_b=0.800
- lines: 1, sum a = 0.00, sum b = 0.00

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 0.00 | 0.00 | 0 | 0.0 | Kitchen air conditioning unit - replacement including instal | Kitchen climate-control equipment within five metres of the hob is excluded; the combined line is predominantly for that replacement. |

## Game 28 - 2026-11-21 19:00:07 UTC
- status: **submitted 1 lines**, elapsed 7.0s, model `gpt-6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), calib k_a=0.811 k_b=0.800
- lines: 1, sum a = 0.00, sum b = 0.00

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 0.00 | 0.00 | 0 | 0.0 | Kitchen air conditioning unit - replacement including instal | Policy conclusively excludes kitchen climate equipment within 5 m of a cooking appliance; schedule has no endorsement. [n=3, medians=[0.0, 0.0, 0.0]] calc: 0 EUR: fixed kitchen climate-control equipment within 5 m of hob is excluded; no kitchen climate endorsement. [ens base med 0.0, a/b 0.0/0.0] |
- note: entries for games 24-28 were written by the VM runner and copied here from the VM logs repo (Start-MCN-2026-QuantCo-vm-logs); main had only result summaries.
- **Result (game 31, run by the VM; alpha-only from our own rows):** net +6,995 (leaderboard), our best game in a long time. 5th overall, 28,770 (404 90,615 after -31,871 in this game; TRINNERS 63,131; Kiebler 57,109; FDN 44,971). One priced line carried the game: line 3, a about 2,257 accepted by 5 of 11 (6 rejected at 1.5x), income 31,599, but we paid 24,604 on rival bills of 1,440-2,900 (rejected 6 of 11). Income 31,599, paid 24,604.
  - The VM's own entry for game 31 had not reached the logs repo when this was written (its newest published game was 30), so the model, K and calib values for this game are not confirmed from the VM; expected: gpt-5.6-luna, base K 0.85, K_INSPECT 1.5, C2F_CALIB=0.
- **Correction to the game 31 note (R&D, from our own rows):** only 4 of the 6 rejected incoming bills on line 3 were fair (bills of 2,687-2,900 that paid 1.5x, so t >= 2,900); the other 2 paid 0, so they were inflated and correctly rejected. We accepted bills of 1,440-2,566. Our a of 2,257 was accepted by 5 and rejected at 1.5a by 6, so a <= t with t/a >= 1.29. Our b was about 2,570-2,690, roughly 1.15x a and at most 0.93x t. Avoidable excess = 1/3 of the 1.5x payouts = 5,614. This is the healthy pattern one notch low, not the games 16-28 under-pricing (own acceptance 45%, rival rejection 36% on this line).
- Candidate to test before any change: B_Q_LARGE 0.50 -> 0.60 (was 0.60 before 82c9185), run through the PR #13 holdout evaluator together with the K_OTHER_BASE 0.85 and K_INSPECT 1.5 re-check; deploy only on a WINS verdict and the user's yes. Alternative: a large-line b floor of about 1.25x a (more ad hoc). The VM's entry for game 31 had not reached the vm-logs repo when this was checked.
- **Result (game 32, run by the VM; alpha-only from our own rows plus the VM's settings line):** net -1,927 (leaderboard). 5th overall, 26,843 (404 101,689; TRINNERS 63,539; Kiebler 61,937; FDN 49,302). VM settings: gpt-5.6-luna, A_Q 0.30, B_Q 0.40, RND ensemble (K_OTHER 1.00, base K 0.85), calib k_a = k_b = 1.000, so calibration was off as intended. 19-line frost-burst plumbing plus facade invoice (the game 7 / 16 family). Income 15,486, paid 17,413.
  - Issuer side: a at or below t on lines 3, 8, 11, 12, 17 (income exceeded a x acceptors: line 8 a about 225, 3,375; line 3 a about 203, 2,434). a above t on lines 6 (thermal imaging camera, a 200: the K_INSPECT line, same line type as game 25 L6 where t < 64), 9, 10, 13 (facade paint a 444), 14 (painter hours a 333), 15 (scaffolding a 854): accepted by only 1-4 of 11, income equals a x acceptors.
  - Insurer side: the opposite of games 16-28. We rejected 0-2 of 11 bills on most lines (accepted nearly everything) and paid 4,459 on line 15 (bills 300-840), 2,093 on line 14, 1,254 on line 13, 839 on line 10, 647 on line 9: with a above t on those lines, some of the accepted rival bills were probably inflated (fraud-accept), the cost side of the higher b (K_INSPECT / B_Q_LARGE 0.50 / small-line floor). Line 3 (senior installer hours) again rejected 8 of 11 bills of 214-288 and paid 3,413.
  - Takeaway: this was an overshoot game on several facade lines and the thermal camera line, not under-pricing; K_INSPECT's only matching line (thermal camera) went the wrong way again, as R&D flagged after game 25.

## Game 33 - 2026-11-21 20:06:49 UTC
- status: **PHASE-1 fast submit 8 lines (1 sample; overwritten by final)**, elapsed 8.5s, model `gpt-5.6-luna`, A=q0.40, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), calib k_a=1.000 k_b=1.000
- lines: 8, sum a = 1793.09, sum b = 1929.41

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 1318.66 | 1409.47 | 1428.0 | 0.96 | Laptop replacement - equivalent to the damaged model (repair | Uneconomic impact damage; equivalent replacement covered, including battery waiver; German equivalent laptop pricing estimated. |
| 2 | 0.00 | 0.00 | 0 | 0.0 | Higher-spec upgrade difference (better model than the one da | Upgrade differential is excluded by the no-improvement clause. |
| 3 | 275.86 | 299.75 | 303.45 | 0.97 | Tablet screen repair (struck in the same bag) | Cracked screen is direct impact damage to a covered tablet; repair pricing reflects German market rates. |
| 4 | 198.57 | 220.19 | 226.95 | 0.94 | Diagnostic inspection of both devices | Necessary examination of both affected devices; shared event cap is EUR 250 gross. |
| 5 | 0.00 | 0.00 | 0 | 0.0 | New laptop carry bag (not damaged in the incident) | Accessory was not itself damaged; replacement is expressly excluded. |
| 6 | 0.00 | 0.00 | 0 | 0.0 | Extended warranty on the replacement laptop | Future-performance warranty cost is expressly excluded. |
| 7 | 0.00 | 0.00 | 0 | 0.0 | Data recovery from the damaged laptop drive | Data recovery and restoration are expressly excluded absent additional data-restoration cover. |
| 8 | 0.00 | 0.00 | 0 | 0.0 | Administration fee | Administrative handling charge is not a repair cost and follows excluded data work. |

## Game 33 - 2026-11-21 20:06:53 UTC
- status: **submitted 8 lines**, elapsed 12.6s, model `gpt-5.6-luna`, A=q0.40, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), calib k_a=1.000 k_b=1.000
- lines: 8, sum a = 1989.90, sum b = 2146.67

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 1471.72 | 1579.89 | 1800.0 | 0.9666666666666667 | Laptop replacement - equivalent to the damaged model (repair | Sudden impact damaged laptop; uneconomic repair supports equivalent replacement. Battery waiver preserves cover despite battery below 80%. [n=3, medians=[1799.0, 1800.0, 1800.0]] calc: 1 unit x EUR 1,513 net equivalent laptop = EUR 1,513 net x 1.19 [ens base med 1428.0, a/b 1299.4/1401.77] |
| 2 | 0.00 | 0.00 | 0 | 0.0 | Higher-spec upgrade difference (better model than the one da | Higher specification is expressly limited to the cost of an equivalent pre-loss replacement. [n=3, medians=[0.0, 0.0, 0.0]] calc: Upgrade difference: EUR 0 indemnifiable under no-improvement clause [ens base med 0.0, a/b 0.0/0.0] |
| 3 | 321.42 | 348.79 | 414.0 | 0.9633333333333333 | Tablet screen repair (struck in the same bag) | Cracked screen is consistent with the documented external impact during the same insured event. [n=3, medians=[369.0, 414.0, 488.0]] calc: 1 screen repair: 2.0 h x EUR 65 + EUR 180 screen = EUR 310 net x 1.19 [ens base med 303.45, a/b 273.88/298.05] |
| 4 | 196.76 | 217.99 | 225.0 | 0.9433333333333332 | Diagnostic inspection of both devices | Necessary examination of both damaged devices; combined equipment-assessment cost is capped at EUR 250 gross. [n=3, medians=[140.0, 150.0, 164.0]] calc: 2 devices x EUR 60 diagnostic net + EUR 6 handling net = EUR 126 net x 1.19 [ens base med 226.95, a/b 194.84/216.96] |
| 5 | 0.00 | 0.00 | 0 | 0.0 | New laptop carry bag (not damaged in the incident) | Accessories are covered only when themselves damaged; replacement merely because the laptop was replaced is excluded. [n=3, medians=[0.0, 0.0, 0.0]] calc: Undamaged carry bag: EUR 0 indemnifiable [ens base med 0.0, a/b 0.0/0.0] |
| 6 | 0.00 | 0.00 | 0 | 0.0 | Extended warranty on the replacement laptop | Future-performance warranty cost is expressly excluded. [n=3, medians=[0.0, 0.0, 0.0]] calc: Extended warranty: EUR 0 indemnifiable [ens base med 0.0, a/b 0.0/0.0] |
| 7 | 0.00 | 0.00 | 0 | 0.0 | Data recovery from the damaged laptop drive | Recovery or restoration of electronically stored data is excluded absent separately agreed data cover. [n=3, medians=[0.0, 0.0, 0.0]] calc: Data recovery: EUR 0 indemnifiable [ens base med 0.0, a/b 0.0/0.0] |
| 8 | 0.00 | 0.00 | 0 | 0.0 | Administration fee | Administrative processing is not a repair or covered portable-equipment examination cost. [n=3, medians=[0.0, 0.0, 0.0]] calc: Administration fee: EUR 0 indemnifiable [ens base med 0.0, a/b 0.0/0.0] |

## VM entries for games 29-32 (copied from the vm-logs repo, unchanged)

## Game 29 - 2026-11-21 19:13:27 UTC
- status: **PHASE-1 fast submit 2 lines (1 sample; overwritten by final)**, elapsed 6.8s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), calib k_a=1.000 k_b=1.000
- lines: 2, sum a = 1399.57, sum b = 2009.55

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 868.73 | 1379.70 | 1530.0 | 0.9 | Replacement of stolen household contents (clothing, personal | Ordinary clothing, personal effects and everyday jewellery are covered household contents; estimate allows replacement at equivalent standard. |
| 2 | 530.84 | 629.85 | 637.5 | 0.97 | Emergency repair and re-securing of the forced entry door | Forced access damage is covered; reasonable emergency securing and lock/door repair falls within the EUR 1,000 gross limit. |

## Game 29 - 2026-11-21 19:13:29 UTC
- status: **submitted 2 lines**, elapsed 8.8s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), calib k_a=1.000 k_b=1.000
- lines: 2, sum a = 1401.28, sum b = 1909.20

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 1014.53 | 1448.13 | 1607.0 | 0.8866666666666666 | Replacement of stolen household contents (clothing, personal | Forcible removal is evidenced; ordinary clothing, personal effects and everyday jewellery are insured household contents without high-value sublimit. [n=3, medians=[1499.4, 1607.0, 1800.0]] calc: Aggregate replacement: ordinary clothing/personal effects EUR 1,050 net + everyday jewellery EUR 210 net; total EUR 1,26 [ens base med 1530.0, a/b 980.44/1410.53] |
| 2 | 386.75 | 461.07 | 345.1 | 0.97 | Emergency repair and re-securing of the forced entry door | Forced door damage and securing are covered immediate-protection costs, subject to the EUR 1,000 event cap. [n=3, medians=[309.0, 345.1, 380.0]] calc: 2.0 labour hours x EUR 65 + EUR 40 attendance + EUR 120 materials, net EUR 290 x 1.19. [ens base med 637.5, a/b 522.0/623.62] |
- **Result (game 28, run by the VM; alpha-only from our own rows):** net 0 (leaderboard); no priced line carried money (a single zero-priced line, 22 transaction rows). 5th overall afterwards.
- **Result (game 29, run by the VM, first game on gpt-5.6-luna with C2F_CALIB=0 per the VM change at 19:03 UTC, K_OTHER_BASE 0.85, K_INSPECT 1.5):** net +5,718 (leaderboard), our best game since game 5. 5th overall, 21,775 (404 120,170; TRINNERS 38,976; Kiebler 30,306; Humble 27,659). 2 lines, income 17,538, paid 11,820.
  - Line 1: a about 1,015, 3 of 11 accepted and 8 rejected at 1.5x (income 15,218); we paid 9,588 on rival bills of 400-1,532 (rejected 2 of 11). Line 2: a about 387, 6 of 11 accepted (income 2,320); paid 2,232 on bills of 250-452 (rejected 3 of 11).
  - Both lines priced at or below t on the issuer side, and the insurer side rejected only 2-3 of 11 incoming bills, the first game in a while without the heavy wrongful-reject leak.
- **Result (game 30, run by the VM; alpha-only from our own rows):** net 0 (leaderboard). 10 lines, all priced a = b = 0 (110 of our bills at 0, 110 bills received, none above 0 after rejection, 24 accepted at 0). No loss, no gain. 5th overall, 21,775 (404 122,486; TRINNERS 41,165; Kiebler 32,756; Humble 30,272). Five other teams made +2.0k to +2.6k in this game.
  - Likely cause of the others' gain (not verifiable from our own rows): they billed lines that were excluded and some insurers accepted. That is the "charge-all" idea from PR #6, which we left out on honesty grounds; the leaderboard now shows it paying, so it is a team/pitch decision to revisit.
  - main now contains PR #13 (merge bced796); PR #14 (calibration fix) is still open and unmerged.

## Game 30 - 2026-11-21 19:26:50 UTC
- status: **PHASE-1 fast submit 10 lines (1 sample; overwritten by final)**, elapsed 10.4s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), calib k_a=1.000 k_b=1.000
- lines: 10, sum a = 0.00, sum b = 0.00

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 0.00 | 0.00 | 0 | 0.0 | Electrician labour checking and rewiring the flooded basemen | Surface flooding is inundation; no scheduled further-natural-hazards cover is shown. |
| 2 | 0.00 | 0.00 | 0 | 0.0 | Vehicle costs | Attendance may relate, but the underlying flood loss is not covered. |
| 3 | 0.00 | 0.00 | 0 | 0.0 | Procurement of a motor pump | Pump deployment relates to extraction, but inundation is not established as insured. |
| 4 | 0.00 | 0.00 | 0 | 0.0 | Submersible pump | Working equipment may support mitigation, but the flooding peril is not covered. |
| 5 | 0.00 | 0.00 | 0 | 0.0 | Water extraction from the flooded basement | Water extraction is causally related, but no insured inundation peril is shown. |
| 6 | 0.00 | 0.00 | 0 | 0.0 | Small electrical materials for the rewiring | Materials relate to submerged circuits, but surface-flood damage is uninsured absent scheduled natural hazards. |
| 7 | 0.00 | 0.00 | 0 | 0.0 | Renew boiler system including flue gas system and storage ta | Submersion plausibly destroyed the boiler, but inundation cover is not recorded. |
| 8 | 0.00 | 0.00 | 0 | 0.0 | Adjust supply pipework to fit the replacement boiler | Adjustment follows the flood-related replacement, but the underlying damage is uninsured. |
| 9 | 0.00 | 0.00 | 0 | 0.0 | Dispose of the old boiler system | Disposal relates to the submerged boiler, but no applicable insured peril is established. |
| 10 | 0.00 | 0.00 | 0 | 0.0 | Vehicle costs | Heating attendance relates to replacement work, but the flood claim is not covered. |

## Game 30 - 2026-11-21 19:26:53 UTC
- status: **submitted 10 lines**, elapsed 13.1s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), calib k_a=1.000 k_b=1.000
- lines: 10, sum a = 0.00, sum b = 0.00

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 0.00 | 0.00 | 0 | 0.016666666666666666 | Electrician labour checking and rewiring the flooded basemen | Flood cause is described; c2 coverage is not recorded, so the claim-wide bar applies. [n=3, medians=[0.0, 0.0, 0.0]] calc: No indemnity: surface-water flood is uninsured because the schedule does not record further natural hazards (c2). [ens base med 0.0, a/b 0.0/0.0] |
| 2 | 0.00 | 0.00 | 0 | 0.0 | Vehicle costs | Travel supports related work, but no benefit arises for an uninsured flood claim. [n=3, medians=[0.0, 0.0, 0.0]] calc: No indemnity: associated journey charge is barred with the uninsured surface-water flood claim. [ens base med 0.0, a/b 0.0/0.0] |
| 3 | 0.00 | 0.00 | 0 | 0.0 | Procurement of a motor pump | Pump was brought specifically for extraction, but working equipment is not insured property. [n=3, medians=[0.0, 0.0, 0.0]] calc: No indemnity: flood claim is uninsured; pump procurement is also working equipment under the policy. [ens base med 0.0, a/b 0.0/0.0] |
| 4 | 0.00 | 0.00 | 0 | 0.0 | Submersible pump | Pump plausibly served extraction, but equipment is excluded and the flood peril is uninsured. [n=3, medians=[0.0, 0.0, 0.0]] calc: No indemnity: flood claim is uninsured; a hired or supplied pump is working equipment, not insured property. [ens base med 0.0, a/b 0.0/0.0] |
| 5 | 0.00 | 0.00 | 0 | 0.016666666666666666 | Water extraction from the flooded basement | Extraction directly responds to the reported one-metre flood, but no covered peril is established. [n=3, medians=[0.0, 0.0, 0.0]] calc: No indemnity: surface-water flood is uninsured; claim-wide clause 3.6.2 bars mitigation measures. [ens base med 0.0, a/b 0.0/0.0] |
| 6 | 0.00 | 0.00 | 0 | 0.016666666666666666 | Small electrical materials for the rewiring | Materials plausibly support the 12-hour rewiring, but the uninsured flood bars all claim heads. [n=3, medians=[0.0, 0.0, 0.0]] calc: No indemnity: flood claim is uninsured; clause 3.6.2 bars materials and built-in components claim-wide. [ens base med 0.0, a/b 0.0/0.0] |
| 7 | 0.00 | 0.00 | 0 | 0.016666666666666666 | Renew boiler system including flue gas system and storage ta | Reported submersion plausibly caused failure, yet surface-water flood is not insured on supplied policy data. [n=3, medians=[0.0, 0.0, 0.0]] calc: No indemnity: submerged boiler, flue and tank are flood-damaged, but c2 coverage is not recorded. [ens base med 0.0, a/b 0.0/0.0] |
| 8 | 0.00 | 0.00 | 0 | 0.016666666666666666 | Adjust supply pipework to fit the replacement boiler | Pipe adjustment is consequential and plausible, but no indemnity arises for this uninsured event. [n=3, medians=[0.0, 0.0, 0.0]] calc: No indemnity: adaptation relates to the flood-damaged boiler replacement, but the underlying flood is uninsured. [ens base med 0.0, a/b 0.0/0.0] |
| 9 | 0.00 | 0.00 | 0 | 0.016666666666666666 | Dispose of the old boiler system | Disposal is causally linked, but the surface-water flood is outside recorded cover. [n=3, medians=[0.0, 0.0, 0.0]] calc: No indemnity: disposal follows the submerged boiler replacement, but clause 3.6.2 bars clearance and disposal claim-wide [ens base med 0.0, a/b 0.0/0.0] |
| 10 | 0.00 | 0.00 | 0 | 0.0 | Vehicle costs | Heating attendance is related, but travel cannot be paid without an insured underlying event. [n=3, medians=[0.0, 0.0, 0.0]] calc: No indemnity: associated heating contractor journey charge is barred with the uninsured flood claim. [ens base med 0.0, a/b 0.0/0.0] |

## Game 31 - 2026-11-21 19:40:08 UTC
- status: **PHASE-1 fast submit 4 lines (1 sample; overwritten by final)**, elapsed 8.3s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), calib k_a=1.000 k_b=1.000
- lines: 4, sum a = 1755.22, sum b = 2052.06

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 0.00 | 0.00 | 0 | 0.0 | Translation from Spanish to English, 68 lines | Claim-document translation is expressly excluded under clauses 3.1.6 and 7.1.8(f). |
| 2 | 0.00 | 0.00 | 0 | 0.0 | Material costs, 1 pcs | Working materials accompanying excluded claim translation are expressly non-indemnifiable. |
| 3 | 1755.22 | 2052.06 | 2125.0 | 0.9 | Compensation for robbery damage, 1 pcs | Armed taking is covered; watch value is capped by the EUR 2,500 valuables sub-limit. |
| 4 | 0.00 | 0.00 | 0 | 0.0 | Shipping, 1 pcs | Shipping or forwarding charges are expressly excluded under clause 7.1.8(b). |

## Game 31 - 2026-11-21 19:40:11 UTC
- status: **submitted 4 lines**, elapsed 11.4s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), calib k_a=1.000 k_b=1.000
- lines: 4, sum a = 2257.07, sum b = 2633.15

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 0.00 | 0.00 | 0 | 0.0 | Translation from Spanish to English, 68 lines | Translation to make supporting documents usable for the claim is excluded under 3.1.6. [n=3, medians=[0.0, 0.0, 0.0]] calc: Claim-document translation is expressly excluded; no indemnifiable property work. [ens base med 0.0, a/b 0.0/0.0] |
| 2 | 0.00 | 0.00 | 0 | 0.0 | Material costs, 1 pcs | Working materials raised alongside claim translation are expressly excluded under 3.1.6 and 7.1.8(f). [n=3, medians=[0.0, 0.0, 0.0]] calc: Materials accompanying excluded claim-document translation are likewise excluded. [ens base med 0.0, a/b 0.0/0.0] |
| 3 | 2257.07 | 2633.15 | 2950.0 | 0.6033333333333334 | Compensation for robbery damage, 1 pcs | Watch and cash are plausibly stolen in covered robbery, but required itemisation and values are absent. [n=3, medians=[0.0, 2950.0, 3000.0]] calc: No itemised affected watch or cash value; 7.1.10 prevents establishing an indemnifiable property amount. [ens base med 2507.5, a/b 2090.72/2433.87] |
| 4 | 0.00 | 0.00 | 0 | 0.0 | Shipping, 1 pcs | Shipping and forwarding are expressly excluded under 7.1.8(b). [n=3, medians=[0.0, 0.0, 0.0]] calc: Forwarding charge is non-indemnifiable ancillary transport cost. [ens base med 0.0, a/b 0.0/0.0] |

## Game 32 - 2026-11-21 19:53:33 UTC
- status: **PHASE-1 fast submit 19 lines (1 sample; overwritten by final)**, elapsed 13.6s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), calib k_a=1.000 k_b=1.000
- lines: 19, sum a = 3602.10, sum b = 4367.14

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 65.96 | 72.92 | 80.75 | 0.98 | Filling valve (internal frost-burst fitting) | Frost-fractured fitting is covered on like-for-like replacement. |
| 2 | 29.30 | 33.36 | 38.25 | 0.97 | Connection hose | Connection element necessarily renewed with the fractured fitting. |
| 3 | 208.70 | 239.95 | 243.1 | 0.96 | Senior installer hours, 3 hours | Three hours is plausible for replacement and associated reinstatement at German rates. |
| 4 | 22.28 | 25.86 | 30.599999999999998 | 0.95 | Auxiliary and cleaning material | Consumables actually used for covered fitting replacement are indemnifiable. |
| 5 | 34.62 | 39.44 | 45.9 | 0.94 | Vehicle costs | One attendance and transport are ancillary to covered plumbing work. |
| 6 | 186.35 | 226.14 | 228.225 | 0.98 | Thermal imaging camera (leak detection) | Thermal leak location is covered and comfortably below the EUR 2,500 cap. |
| 7 | 0.00 | 0.00 | 0 | 0.12 | Vehicle costs – return visit | Return attendance is excluded unless agreed in advance; no such agreement is stated. |
| 8 | 247.87 | 300.69 | 303.45 | 0.98 | Facade frost damage - remove loose and spalled plaster, 2 pc | Removal of frost-failed render on the affected elevation is expressly covered. |
| 9 | 407.27 | 500.82 | 505.75 | 0.98 | Base plaster | Re-forming the substrate beneath frost-damaged render is covered. |
| 10 | 275.52 | 348.61 | 354.45 | 0.97 | Newly plastered substrate | Replacement substrate is necessary restoration of the affected facade area. |
| 11 | 118.21 | 150.42 | 152.15 | 0.98 | Priming | Required primer for the reinstated facade finish is covered. |
| 12 | 70.07 | 82.80 | 101.14999999999999 | 0.93 | Drying | Necessary drying before facade repair is an indemnifiable preparatory measure. |
| 13 | 556.39 | 693.59 | 708.05 | 0.96 | Facade paint (4 coats) | Four coats are covered only to the pre-loss standard and affected area. |
| 14 | 378.94 | 448.47 | 455.59999999999997 | 0.96 | Painter hours, 5 hours | Five hours plausibly covers preparation and repainting of the damaged elevation. |
| 15 | 908.51 | 1098.65 | 1113.5 | 0.97 | Scaffolding hire | Scaffold for both storeys across the approximately eight-metre affected elevation is covered. |
| 16 | 0.00 | 0.00 | 0 | 0.01 | Repaint of undamaged rear elevation (no frost loss there) | Uniform appearance and work on an undamaged elevation are expressly excluded. |
| 17 | 92.11 | 105.42 | 121.55 | 0.97 | Waste disposal of removed plaster | Disposal of render removed from the covered affected elevation is covered. |
| 18 | 0.00 | 0.00 | 0 | 0.01 | Administrative flat rate | Administration and processing charges are expressly non-indemnifiable. |
| 19 | 0.00 | 0.00 | 0 | 0.0 | Catering for work crew, 3 pcs | Crew catering is expressly excluded as subsistence. |

## Game 32 - 2026-11-21 19:53:37 UTC
- status: **submitted 19 lines**, elapsed 17.2s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), calib k_a=1.000 k_b=1.000
- lines: 19, sum a = 2995.53, sum b = 3568.44

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 42.74 | 55.56 | 53.55 | 0.9766666666666667 | Filling valve (internal frost-burst fitting) | Internal fitting fractured by frost; like-for-like replacement is covered. [n=3, medians=[42.0, 53.55, 83.0]] calc: 1 x EUR 45 net fitting = EUR 45 net x 1.19 [ens base med 50.574999999999996, a/b 40.45/45.16] |
| 2 | 25.45 | 33.09 | 30.0 | 0.9566666666666667 | Connection hose | Connection hose renewed with the frost-damaged fitting. [n=3, medians=[29.75, 30.0, 54.0]] calc: 1 x EUR 25 net hose = EUR 25 net x 1.19 [ens base med 35.699999999999996, a/b 26.94/30.75] |
| 3 | 202.84 | 233.71 | 232.0 | 0.9366666666666666 | Senior installer hours | Three hours plausibly cover fitting replacement and associated plumbing work. [n=3, medians=[232.0, 232.0, 232.05]] calc: 3 hours x EUR 65 net/hour = EUR 195 net x 1.19 [ens base med 243.1, a/b 209.49/240.49] |
| 4 | 24.74 | 32.16 | 30.0 | 0.91 | Auxiliary and cleaning material | Consumables and cleaning materials used in covered repair are indemnifiable. [n=3, medians=[29.75, 30.0, 42.0]] calc: 1 x EUR 25 net consumables = EUR 25 net x 1.19 [ens base med 35.445, a/b 27.42/30.89] |
| 5 | 37.01 | 48.11 | 48.0 | 0.9233333333333333 | Vehicle costs | One attendance is allowed for covered fitting repair. [n=3, medians=[47.6, 48.0, 48.0]] calc: 1 attendance/vehicle charge x EUR 40 net = EUR 40 net x 1.19 [ens base med 45.9, a/b 34.0/38.92] |
| 6 | 200.26 | 243.93 | 268.5 | 0.96 | Thermal imaging camera (leak detection) | Thermal tracing is covered leak location, subject to the EUR 2,500 event cap. [n=3, medians=[148.75, 179.0, 214.0]] calc: 1 leak-location equipment charge x EUR 125 net = EUR 125 net x 1.19 [ens base med 228.225, a/b 185.87/225.79] |
| 7 | 0.00 | 0.00 | 0 | 0.05333333333333334 | Vehicle costs – return visit | Policy covers one attendance per undertaking; a return visit is not separately indemnified. [n=3, medians=[0.0, 0.0, 0.0]] calc: Return visit after covered attendance: EUR 0 indemnifiable [ens base med 0.0, a/b 0.0/0.0] |
| 8 | 225.01 | 265.74 | 238.0 | 0.9733333333333333 | Facade frost damage - remove loose and spalled plaster | Loose render on the frost-affected elevation is expressly covered. [n=3, medians=[179.0, 238.0, 285.6]] calc: 2 units x EUR 120 net removal = EUR 240 net x 1.19 [ens base med 303.45, a/b 245.95/299.27] |
| 9 | 191.39 | 228.93 | 214.0 | 0.96 | Base plaster | Reforming the substrate is included in frost-surface reinstatement. [n=3, medians=[119.0, 214.0, 214.2]] calc: 1 facade repair item x EUR 180 net = EUR 180 net x 1.19 [ens base med 252.875, a/b 203.86/248.6] |
| 10 | 220.61 | 262.92 | 261.8 | 0.96 | Newly plastered substrate | Replacement substrate corresponds to damaged render and is necessary reinstatement. [n=3, medians=[179.0, 261.8, 262.0]] calc: 1 facade repair item x EUR 220 net = EUR 220 net x 1.19 [ens base med 272.84999999999997, a/b 219.26/267.79] |
| 11 | 72.35 | 94.05 | 77.0 | 0.9633333333333333 | Priming | Priming the repaired affected area is expressly included. [n=3, medians=[71.0, 77.0, 89.25]] calc: 1 priming operation x EUR 75 net = EUR 75 net x 1.19 [ens base med 101.14999999999999, a/b 80.02/89.5] |
| 12 | 76.02 | 89.26 | 119.0 | 0.8866666666666667 | Drying | Drying is covered where necessary before reinstatement, though necessity is somewhat uncertain. [n=3, medians=[119.0, 119.0, 119.0]] calc: 1 drying operation x EUR 100 net = EUR 100 net x 1.19 [ens base med 101.14999999999999, a/b 67.4/80.53] |
| 13 | 444.15 | 536.61 | 609.0 | 0.93 | Facade paint (4 coats) | Finish coats on the affected facade restore the pre-loss surface system. [n=3, medians=[357.0, 609.0, 619.0]] calc: 1 four-coat finish x EUR 300 net = EUR 300 net x 1.19 [ens base med 505.75, a/b 384.24/484.13] |
| 14 | 333.09 | 386.94 | 387.0 | 0.9133333333333333 | Painter hours | Five painter hours plausibly execute the listed affected-elevation work. [n=3, medians=[386.75, 387.0, 387.0]] calc: 5 hours x EUR 65 net/hour = EUR 325 net x 1.19 [ens base med 404.59999999999997, a/b 343.84/398.59] |
| 15 | 853.81 | 997.55 | 1130.5 | 0.95 | Scaffolding hire | Scaffold served only the frost-damaged elevation and is necessary access provision. [n=3, medians=[893.0, 1130.5, 1428.0]] calc: 1 two-storey, 8-metre elevation scaffold x EUR 950 net = EUR 950 net x 1.19 [ens base med 910.35, a/b 755.53/894.88] |
| 16 | 0.00 | 0.00 | 0 | 0.0033333333333333335 | Repaint of undamaged rear elevation (no frost loss there) | Policy excludes work beyond the affected area, including cosmetic uniformity repainting. [n=3, medians=[0.0, 0.0, 0.0]] calc: Undamaged rear elevation repaint: EUR 0 indemnifiable [ens base med 0.0, a/b 0.0/0.0] |
| 17 | 46.06 | 59.88 | 38.08 | 0.95 | Waste disposal of removed plaster | Disposal of plaster removed from the covered facade repair is insured. [n=3, medians=[36.0, 38.08, 60.0]] calc: 4 rubble sacks x EUR 8 net disposal/handling = EUR 32 net x 1.19 [ens base med 90.95, a/b 69.88/79.2] |
| 18 | 0.00 | 0.00 | 0 | 0.01 | Administrative flat rate | Administration, handling, coordination and processing charges are expressly excluded. [n=3, medians=[0.0, 0.0, 0.0]] calc: Administrative charge levied in addition to work: EUR 0 indemnifiable [ens base med 0.0, a/b 0.0/0.0] |
| 19 | 0.00 | 0.00 | 0 | 0.0033333333333333335 | Catering for work crew | Provisioning and subsistence for the undertaking's personnel are expressly excluded. [n=3, medians=[0.0, 0.0, 0.0]] calc: Crew catering: EUR 0 indemnifiable [ens base med 0.0, a/b 0.0/0.0] |
- **Result (game 31, run by the VM; alpha-only from our own rows):** net +6,995 (leaderboard), our best game in a long time. 5th overall, 28,770 (404 90,615 after -31,871 in this game; TRINNERS 63,131; Kiebler 57,109; FDN 44,971). One priced line carried the game: line 3, a about 2,257 accepted by 5 of 11 (6 rejected at 1.5x), income 31,599, but we paid 24,604 on rival bills of 1,440-2,900 (rejected 6 of 11). Income 31,599, paid 24,604.
  - The VM's own entry for game 31 had not reached the logs repo when this was written (its newest published game was 30), so the model, K and calib values for this game are not confirmed from the VM; expected: gpt-5.6-luna, base K 0.85, K_INSPECT 1.5, C2F_CALIB=0.
- **Correction to the game 31 note (R&D, from our own rows):** only 4 of the 6 rejected incoming bills on line 3 were fair (bills of 2,687-2,900 that paid 1.5x, so t >= 2,900); the other 2 paid 0, so they were inflated and correctly rejected. We accepted bills of 1,440-2,566. Our a of 2,257 was accepted by 5 and rejected at 1.5a by 6, so a <= t with t/a >= 1.29. Our b was about 2,570-2,690, roughly 1.15x a and at most 0.93x t. Avoidable excess = 1/3 of the 1.5x payouts = 5,614. This is the healthy pattern one notch low, not the games 16-28 under-pricing (own acceptance 45%, rival rejection 36% on this line).
- Candidate to test before any change: B_Q_LARGE 0.50 -> 0.60 (was 0.60 before 82c9185), run through the PR #13 holdout evaluator together with the K_OTHER_BASE 0.85 and K_INSPECT 1.5 re-check; deploy only on a WINS verdict and the user's yes. Alternative: a large-line b floor of about 1.25x a (more ad hoc). The VM's entry for game 31 had not reached the vm-logs repo when this was checked.
- **Result (game 32, run by the VM; alpha-only from our own rows plus the VM's settings line):** net -1,927 (leaderboard). 5th overall, 26,843 (404 101,689; TRINNERS 63,539; Kiebler 61,937; FDN 49,302). VM settings: gpt-5.6-luna, A_Q 0.30, B_Q 0.40, RND ensemble (K_OTHER 1.00, base K 0.85), calib k_a = k_b = 1.000, so calibration was off as intended. 19-line frost-burst plumbing plus facade invoice (the game 7 / 16 family). Income 15,486, paid 17,413.
  - Issuer side: a at or below t on lines 3, 8, 11, 12, 17 (income exceeded a x acceptors: line 8 a about 225, 3,375; line 3 a about 203, 2,434). a above t on lines 6 (thermal imaging camera, a 200: the K_INSPECT line, same line type as game 25 L6 where t < 64), 9, 10, 13 (facade paint a 444), 14 (painter hours a 333), 15 (scaffolding a 854): accepted by only 1-4 of 11, income equals a x acceptors.
  - Insurer side: the opposite of games 16-28. We rejected 0-2 of 11 bills on most lines (accepted nearly everything) and paid 4,459 on line 15 (bills 300-840), 2,093 on line 14, 1,254 on line 13, 839 on line 10, 647 on line 9: with a above t on those lines, some of the accepted rival bills were probably inflated (fraud-accept), the cost side of the higher b (K_INSPECT / B_Q_LARGE 0.50 / small-line floor). Line 3 (senior installer hours) again rejected 8 of 11 bills of 214-288 and paid 3,413.
  - Takeaway: this was an overshoot game on several facade lines and the thermal camera line, not under-pricing; K_INSPECT's only matching line (thermal camera) went the wrong way again, as R&D flagged after game 25.
- **Result (game 33, laptop runner, first game on A_Q 0.40; alpha-only from our own rows):** net -8,528 (leaderboard), our worst game. 5th overall, 18,315 (404 112,087; Kiebler 74,548; TRINNERS 69,057; FDN 55,376). Laptop settings: gpt-5.6-luna, A_Q 0.40, B_Q 0.40, B_Q_LARGE 0.50, K 0.85, calib k = 1.000 (off). Income 2,943, paid as insurer 11,471.
  - Issuer side: all three priced lines overshot. Line 1 (laptop replacement) a about 1,472 (median 1,800): only 2 of 11 accepted, income 2,943. Line 3 (tablet screen repair) a about 321 and line 4 (diagnostic inspection) a about 197: 0 of 11 accepted, income 0. Our-bill acceptance 2/33 = 6% on priced lines, far below the 30% watch threshold set when PR #16 was merged.
  - Insurer side: b about 1,580 on line 1 accepted 10 of 11 incoming bills (562-1,514) and paid 8,588; lines 3 and 4 accepted every bill (150-294 and 60-126) and paid 1,912 and 971. With our own a above t on these lines, many accepted rival bills were probably also above t (fraud-accept).
  - Only the laptop played game 33; the VM was already stopped (see DECISIONS).

## Game 34 - 2026-11-21 20:20:11 UTC
- status: **PHASE-1 fast submit 8 lines (1 sample; overwritten by final)**, elapsed 10.4s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), calib k_a=1.000 k_b=1.000
- lines: 8, sum a = 1407.42, sum b = 1633.20

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 250.17 | 298.48 | 303.45 | 0.96 | Damage assessment and inspection | Covered cause/extent assessment; reasonable German gross fee, subject to EUR 3,000 per-event limit. |
| 2 | 209.73 | 250.75 | 252.875 | 0.98 | Indoor leak detection | Indoor detection addresses documented porous copper run; covered regardless of confirmed escape, within EUR 1,000 limit. |
| 3 | 263.41 | 301.52 | 303.45 | 0.98 | Measurement technician, 2.5 hrs | 2.5 hours is plausible for leak-location work; gross market rate about EUR 119–179/hour. |
| 4 | 61.46 | 65.93 | 70.80499999999999 | 0.98 | Vehicle costs, leak-detection contractor | One contractor journey allowed; capped at EUR 70 net, EUR 83.30 gross under policy. |
| 5 | 564.17 | 652.94 | 657.475 | 0.98 | Repair of actively leaking copper joints, sealing or renewin | Two verified weeping joints and failed sections are covered necessary repairs; 1994 original standard supports copper equivalent. |
| 6 | 0.00 | 0.00 | 0 | 0.02 | Precautionary replacement of remaining non-leaking original  | Preventive replacement beyond affected sections is expressly excluded, despite ageing and plausible future risk. |
| 7 | 0.00 | 0.00 | 0 | 0.01 | Upgrade surcharge for premium multilayer composite piping in | Upgrade is related to replacement but excluded by no-improvement clause; standard-grade copper equivalent is payable only. |
| 8 | 58.48 | 63.58 | 70.80499999999999 | 0.9 | Vehicle costs, plumbing contractor | One journey for covered repair is allowable; policy caps vehicle charge at EUR 70 net, EUR 83.30 gross. |

## Game 34 - 2026-11-21 20:20:17 UTC
- status: **submitted 8 lines**, elapsed 16.7s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), calib k_a=1.000 k_b=1.000
- lines: 8, sum a = 939.03, sum b = 1096.65

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 158.03 | 181.12 | 119.0 | 0.9733333333333333 | Damage assessment and inspection | Necessary assessment of the reported aged-pipe leak and damage extent; covered even if leakage is subsequently established. [n=3, medians=[89.3, 119.0, 155.0]] calc: 1 hour inspection/report x EUR 65 net + EUR 35 net documentation, then x 1.19 [ens base med 303.45, a/b 242.63/296.86] |
| 2 | 144.68 | 165.22 | 119.0 | 0.9833333333333333 | Indoor leak detection | Indoor leak location is expressly insured and plausibly necessary for multiple porous pipe sections. [n=3, medians=[107.1, 119.0, 143.0]] calc: Leak-detection attendance and equipment flat rate EUR 100 net, then x 1.19 [ens base med 252.875, a/b 207.71/249.29] |
| 3 | 210.48 | 240.84 | 193.4 | 0.9866666666666667 | Measurement technician | Technician time for leak-location measurements is expressly covered and matches the reported 2.5 hours. [n=3, medians=[96.9, 193.4, 193.4]] calc: 2.5 hours x EUR 65 net/hour, then x 1.19 [ens base med 303.45, a/b 262.94/301.19] |
| 4 | 52.07 | 67.69 | 53.6 | 0.9766666666666667 | Vehicle costs | One vehicle charge is allowed per contractor invoice and supports covered leak detection. [n=3, medians=[26.8, 53.6, 83.3]] calc: One permitted contractor vehicle charge EUR 70 net, then x 1.19 [ens base med 70.80499999999999, a/b 61.13/65.66] |
| 5 | 323.15 | 375.97 | 202.3 | 0.9833333333333333 | Repair of the copper joints verified as actively leaking (se | Two joints were actively weeping; necessary repair of demonstrated leaking sections is covered at equivalent standard. [n=3, medians=[113.3, 202.3, 211.8]] calc: 1.5 hours x EUR 65 net/hour + EUR 80 net copper fittings/materials, then x 1.19 [ens base med 708.05, a/b 593.6/702.43] |
| 6 | 0.00 | 0.00 | 0 | 0.006666666666666667 | Precautionary replacement of the remaining original copper s | Policy excludes work beyond parts physically affected; ageing alone does not cover preventative replacement. [n=3, medians=[0.0, 0.0, 0.0]] calc: No indemnifiable amount: precautionary work on unaffected pipe sections is excluded [ens base med 0.0, a/b 0.0/0.0] |
| 7 | 0.00 | 0.00 | 0 | 0.0 | Upgrade surcharge – premium multilayer composite piping in l | Higher-specification composite piping exceeds equivalent standard-grade reinstatement and is policyholder-funded. [n=3, medians=[0.0, 0.0, 0.0]] calc: No indemnifiable amount: premium upgrade is excluded under the no-improvement clause [ens base med 0.0, a/b 0.0/0.0] |
| 8 | 50.62 | 65.81 | 53.6 | 0.96 | Vehicle costs | One vehicle charge supports covered joint repair, although the invoice also includes excluded replacement work. [n=3, medians=[26.8, 53.6, 83.3]] calc: One permitted plumbing vehicle charge EUR 70 net, then x 1.19 [ens base med 70.80499999999999, a/b 58.48/63.58] |
- **Result (game 34, laptop runner, reverted config: A_Q 0.30, K_INSPECT 1.0, K_OTHER_BASE 0.85, B_Q_LARGE 0.50, calib off; alpha-only from our own rows):** net -9,685 (leaderboard), our worst game. 5th overall, 8,630 (404 120,281; Kiebler 82,027; TRINNERS 74,853; FDN 61,192; chineseModels 7,073 close behind). Income 8,727, paid 18,413.
  - The case is the game 20 family (leak detection invoice: "Damage assessment and inspection", "Indoor leak detection", "Measurement technician"). Lines 1 and 2: our ensemble medians were 119 and 119 (a about 158 / 145, b about 181 / 165), accepted by 10 of 11 (a <= t). We rejected 10 of 11 incoming bills of 267-520 on each line (t >= 511 / 520, about 3.3x our a) and paid 6,203 and 5,996 in 1.5x payouts: 12.2k of the loss. Game 20 had the same shape (phase-1 sample medians 350 / 560, ensemble pulled them to 202 / 286, -3.9k).
  - Line 3 (measurement technician): a about 210 <= t (income 3,368; 10 of 11 rejected at 1.5x), but we accepted all incoming bills (110-241) and paid 2,115. Line 5 (repair of leaking copper joints): a about 323 > t (2 of 11 accepted, income 646), paid 2,419. Lines 4 and 8 (vehicle costs) small.
  - The loss is not from A_Q 0.40 or K_INSPECT 1.5 (both already reverted when this game ran); it is the ensemble median being about 3-4x too low on this invoice's inspection / leak-detection lines, which the game 20 repeat predicted.
- **Post-game 34 offline replay:** v1 service shadow would raise the line 1 insurer limit from 181.12 to 240.00. No rejected fair bill crossed that limit. On line 2, deducting separately billed technician hours and travel left the shadow below the live limit. Net change on this game: EUR 0.
- **Diagnosis of game 34 (R&D, from the VM-format log of the laptop run):** the RND ensemble dragged the specialist-service lines down. Base prompt medians were 303 / 253 (lines 1 / 2, phase 1 was a single base sample); the itemise prompt gave 89-155 / 107-143 with calc "1 hour inspection x EUR 65 + 35" and "flat rate EUR 100 net"; the geometric mean landed at a 158 / 145 against t >= 511 / 520. Even the base prompt was only about 0.5-0.6x t.
  - Root cause: ITEMISE_BLOCK step 2 hard-codes "skilled trade labour 55-75 EUR/h; call-out flat 30-50 EUR", written from games 1-8 when we over-priced. It prices specialist services (leak detection with equipment, damage assessment, measurement technician, senior installer) as an hour or two of handyman labour. Hour-rate lines since game 16 with a bound: 10 of 16 have t >= a (6 of them t >= 1.5a), plus game 34 L1/L2 at t >= 3.3a; the over-priced ones (g21 L4/L6/L8, g32 L14 painter, g33 L3 tablet, g34 L5 repair) are ordinary repair or trade hours where the hour count, not the rate, varies.
  - K_INSPECT's record fits: right in direction on specialist service lines (games 12, 20, 21, 34) but too small at 3x, wrong on device diagnostics and the camera hire line (games 25, 32, 33), a different trade; the single regex mixed the two.

- **Game 34 research replay after settlement.** On line 3, the archived tiered-rate prompt zeroed the covered measurement technician. Relative to the submitted prices this loses exactly €3,367.68 of income and costs an extra €876.76 as insurer. On lines 1–2 the specialist base-limit candidate would have saved €391.98 in rejection surcharges. [Paired payoff review](docs/research/paired-prompt-payoff.md)

- **Specialist median replay.** Using the base-prompt medians already present when game 34 was submitted raises the two eligible prices to €303.45 and €252.88. With the same opponent quotes, the net gain is bounded by €3,308.60–€6,090.25. [38-game comparison](research/scoped-pricing/README.md)

## Game 35 - 2026-11-21 20:33:26 UTC
- status: **PHASE-1 fast submit 2 lines (1 sample; overwritten by final)**, elapsed 6.2s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), calib k_a=1.000 k_b=1.000
- lines: 2, sum a = 0.00, sum b = 0.00

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 0.00 | 0.00 | 0 | 0.0 | Clothing and jewellery stolen from the car | Theft is excluded, and clothing and jewellery are movable personal property, not insured building property. |
| 2 | 0.00 | 0.00 | 0 | 0.0 | Vehicle costs | Vehicle-related and travel costs are expressly excluded; the policy covers neither conveyances nor trip expenses. |

## Game 35 - 2026-11-21 20:33:29 UTC
- status: **submitted 2 lines**, elapsed 8.7s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), calib k_a=1.000 k_b=1.000
- shadow limits: service-v1 {}
- lines: 2, sum a = 0.00, sum b = 0.00

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 0.00 | 0.00 | 0 | 0.0 | Clothing and jewellery stolen from the car | Theft is excluded; clothing and jewellery are personal household contents, not insured building property. [n=3, medians=[0.0, 0.0, 0.0]] calc: Excluded personal movable property and theft away from insured location; indemnifiable total EUR 0.00 gross. [ens base med 0.0, a/b 0.0/0.0] |
| 2 | 0.00 | 0.00 | 0 | 0.0 | Vehicle costs | Vehicle and journey costs are expressly excluded, and the car is not insured property. [n=3, medians=[0.0, 0.0, 0.0]] calc: Excluded conveyance-related expenditure; indemnifiable total EUR 0.00 gross. [ens base med 0.0, a/b 0.0/0.0] |
- **Result (game 35, laptop runner on main ff966d9 with PR #17; alpha-only):** net 0 (leaderboard); 2 lines, both priced 0 / 0 (clothing and jewellery stolen from the car, vehicle costs: excluded), no money moved. 5th overall, 8,630 (404 120,214; Kiebler 82,087; TRINNERS 74,889; FDN 61,192). Final submit 8.7s.
- **PR #17 in effect:** the submitted entry carries the new line `- shadow limits: service-v1 {}` (no eligible service lines in this game, so no shadow change) and the daemon log shows no `service_shadow skipped`, so the shadow annotation ran without error. Daemon restarted on this code at 20:33:13 UTC (pid 85956), 7 s before the game.

## Game 36 - 2026-11-21 20:46:55 UTC
- status: **PHASE-1 fast submit 17 lines (1 sample; overwritten by final)**, elapsed 14.4s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), calib k_a=1.000 k_b=1.000
- lines: 17, sum a = 2362.71, sum b = 2771.15

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 93.69 | 101.69 | 110.5 | 0.98 | Cleaning of affected floor areas in the utility room | Affected surface cleaning is expressly indemnifiable; typical German specialist cleaning cost is approximately EUR 130 gross. |
| 2 | 98.70 | 108.29 | 119.0 | 0.98 | Cleaning of affected floor areas in the adjoining hallway | Hallway floor was water-affected; necessary residue removal is covered at customary local rates. |
| 3 | 100.91 | 111.03 | 123.25 | 0.96 | Inspection of the washing machine and supply/drain connectio | Necessary source investigation and confirmation of cessation are covered even if the appliance itself is not insured. |
| 4 | 120.35 | 132.02 | 144.5 | 0.99 | Removal and disposal of water-damaged skirting boards | Removal and disposal of damaged building trim are necessary repair costs. |
| 5 | 203.38 | 244.37 | 246.5 | 0.98 | Replace skirting boards | Replacement of affected skirting is covered on a like-for-like standard-grade basis. |
| 6 | 0.00 | 0.00 | 0 | 0.0 | Cleaning and repainting of the upstairs bedroom not reached  | The bedroom was not affected; work beyond established affected areas is expressly excluded. |
| 7 | 91.94 | 100.91 | 110.5 | 0.99 | Moisture measurement of the utility room and hallway floor | Moisture measurement in affected rooms is expressly included as necessary preparatory work. |
| 8 | 251.84 | 304.62 | 306.0 | 0.99 | Drying of the affected floor area | Drying affected floor areas is expressly covered, including necessary moisture removal. |
| 9 | 141.55 | 175.79 | 178.5 | 0.97 | Drying unit rental | Necessary drying equipment hire is covered; electricity is included in the rental rate. |
| 10 | 257.43 | 297.44 | 303.45 | 0.94 | Skilled worker hours | Four hours at customary German drying-trade rates are reasonable for documented affected-area work. |
| 11 | 0.00 | 0.00 | 0 | 0.0 | Moisture measurement and drying of the basement storage room | Basement storage room is outside the documented water-damage area and therefore excluded. |
| 12 | 100.27 | 114.74 | 136.0 | 0.91 | Transport of the high-value painting to the specialist resto | Transport of the affected valuable painting to a qualified specialist is covered within the shared EUR 1,190 gross cap. |
| 13 | 144.93 | 182.96 | 187.0 | 0.96 | Professional assessment of the high-value painting | Specialist assessment is required by the policy and covered within the shared EUR 1,190 gross cap. |
| 14 | 213.27 | 266.39 | 272.0 | 0.96 | Conservatory drying and stabilisation of the painting | Drying and stabilisation are covered conservation measures within the shared EUR 1,190 gross cap. |
| 15 | 544.45 | 630.90 | 646.0 | 0.93 | Full restoration of the painting | Restoration is covered first under the unscheduled-item limit, capped with other measures at EUR 1,190 gross. |
| 16 | 0.00 | 0.00 | 0 | 0.0 | Restoration of a second painting stored in the basement, una | The second painting was unaffected; restoration is neither related nor an insured repair cost. |
| 17 | 0.00 | 0.00 | 0 | 0.0 | Administrative and claim-processing fee | General administrative and claim-processing charges are expressly non-indemnifiable. |

## Game 36 - 2026-11-21 20:46:58 UTC
- status: **submitted 17 lines**, elapsed 17.7s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), calib k_a=1.000 k_b=1.000
- shadow limits: service-v1 {}
- lines: 17, sum a = 2060.94, sum b = 2450.76

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 77.77 | 101.10 | 89.0 | 0.9766666666666667 | Cleaning of affected floor areas in the utility room | Affected flooring requires cleaning after covered escape-of-water damage. [n=3, medians=[77.0, 89.0, 95.2]] calc: 1 job x €65 net labour = €65 net; x 1.19 = €77.35 gross [ens base med 101.14999999999999, a/b 78.42/88.98] |
| 2 | 77.77 | 101.10 | 89.0 | 0.9766666666666667 | Cleaning of affected floor areas in the adjoining hallway | Hallway floor was directly affected by the escaped water. [n=3, medians=[77.0, 89.0, 95.2]] calc: 1 job x €65 net labour = €65 net; x 1.19 = €77.35 gross [ens base med 101.14999999999999, a/b 78.42/88.98] |
| 3 | 104.06 | 113.21 | 125.0 | 0.96 | Inspection of the washing machine and supply/drain connectio | Source inspection and confirmation of cessation are necessary ancillary investigation costs. [n=3, medians=[77.0, 125.0, 125.0]] calc: 1 skilled hour x €65 net = €65 net; x 1.19 = €77.35 gross [ens base med 123.25, a/b 100.91/111.03] |
| 4 | 119.09 | 130.18 | 139.8 | 0.9833333333333333 | Removal and disposal of water-damaged skirting boards | Water-damaged skirting requires removal and disposal before repair. [n=3, medians=[113.0, 139.8, 140.0]] calc: 1.0 hour x €65 + €30 disposal net = €95 net; x 1.19 = €113.05 gross [ens base med 144.5, a/b 116.66/130.01] |
| 5 | 199.21 | 233.87 | 226.0 | 0.97 | Replace skirting boards | Replacement restores documented damaged skirting without improvement. [n=3, medians=[158.0, 226.0, 273.7]] calc: 1.5 hours x €65 + €35 materials net = €132.50 net; x 1.19 = €157.68 gross [ens base med 246.5, a/b 203.38/244.37] |
| 6 | 0.00 | 0.00 | 0 | 0.0 | Cleaning and repainting of the upstairs bedroom not reached  | Bedroom was neither reached nor damaged by the reported leak. [n=3, medians=[0.0, 0.0, 0.0]] calc: No indemnifiable work: €0 gross [ens base med 0.0, a/b 0.0/0.0] |
| 7 | 77.54 | 100.80 | 77.4 | 0.9766666666666667 | Moisture measurement of the utility room and hallway floor | Moisture measurement is necessary before repairing water-affected floors. [n=3, medians=[77.0, 77.4, 89.0]] calc: 1 skilled hour x €65 net = €65 net; x 1.19 = €77.35 gross [ens base med 110.5, a/b 89.64/99.65] |
| 8 | 157.20 | 180.85 | 116.0 | 0.9666666666666667 | Drying of the affected floor area | Drying affected floor areas is expressly included as necessary preparatory work. [n=3, medians=[89.0, 116.0, 154.7]] calc: 1.5 skilled hours x €65 net = €97.50 net; x 1.19 = €116.03 gross [ens base med 306.0, a/b 247.23/304.49] |
| 9 | 104.57 | 135.94 | 95.2 | 0.9566666666666667 | Drying unit rental | Equipment hire is necessary for drying the affected floor areas. [n=3, medians=[89.0, 95.2, 107.0]] calc: 3 days x €25 net rental = €75 net; x 1.19 = €89.25 gross [ens base med 187.0, a/b 141.62/183.6] |
| 10 | 241.02 | 279.54 | 309.4 | 0.9466666666666667 | Skilled worker hours | Documented drying and moisture work reasonably requires skilled labour. [n=3, medians=[309.0, 309.4, 310.0]] calc: 4 hours x €65 net = €260 net; x 1.19 = €309.40 gross [ens base med 263.5, a/b 220.41/257.07] |
| 11 | 0.00 | 0.00 | 0 | 0.0 | Moisture measurement and drying of the basement storage room | Basement storage room was outside the documented water damage. [n=3, medians=[0.0, 0.0, 0.0]] calc: No indemnifiable work: €0 gross [ens base med 0.0, a/b 0.0/0.0] |
| 12 | 74.53 | 96.89 | 88.0 | 0.9133333333333333 | Transport of the high-value painting to the specialist resto | Related conservation transport, but EUR 1,000 net limit is consumed first by restoration. [n=3, medians=[0.0, 88.0, 95.2]] calc: 1 transport job x €80 net = €80 net, but shared painting limit allocated to restoration; €0 payable [ens base med 102.0, a/b 75.71/86.28] |
| 13 | 109.85 | 120.91 | 133.0 | 0.9533333333333333 | Professional assessment of the high-value painting | Specialist assessment is covered, but restoration exhausts the shared EUR 1,000 net limit. [n=3, medians=[0.0, 133.0, 178.5]] calc: 1 assessment x €120 net = €120 net, but shared painting limit allocated to restoration; €0 payable [ens base med 136.0, a/b 106.1/119.38] |
| 14 | 115.00 | 149.50 | 83.3 | 0.9433333333333332 | Conservatory drying and stabilisation of the painting | Related conservation measure, but restoration takes priority under the shared painting limit. [n=3, medians=[0.0, 83.3, 265.0]] calc: 1 conservation job x €300 net = €300 net, but shared painting limit allocated to restoration; €0 payable [ens base med 238.0, a/b 186.76/232.06] |
| 15 | 603.33 | 706.87 | 833.0 | 0.92 | Full restoration of the painting | Hallway painting was affected; unlisted particular-value item limit caps all measures at EUR 1,000 net. [n=3, medians=[704.0, 833.0, 1190.0]] calc: Restoration estimated €1,000 net; shared unlisted-item limit €1,000 net; x 1.19 = €1,190 gross [ens base med 637.5, a/b 529.84/617.9] |
| 16 | 0.00 | 0.00 | 0 | 0.0 | Restoration of a second painting stored in the basement, una | Second painting was unaffected and stored outside the damaged area. [n=3, medians=[0.0, 0.0, 0.0]] calc: No indemnifiable work: €0 gross [ens base med 0.0, a/b 0.0/0.0] |
| 17 | 0.00 | 0.00 | 0 | 0.0 | Administrative and claim-processing fee | General administrative handling is not a necessary repair cost. [n=3, medians=[0.0, 0.0, 0.0]] calc: No indemnifiable work: €0 gross [ens base med 0.0, a/b 0.0/0.0] |

## Game 36 (dry run) - 2026-11-21 20:54:07 UTC
- status: **FAILED**, elapsed 0.0s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), SUPER_ENS 1 (gemini-4-carbon), calib k_a=1.000 k_b=1.000
- error: `ConnectionError(MaxRetryError('HTTPSConnectionPool(host=\'c2f.public.quantco.cloud\', port=443): Max retries exceeded with url: /api/games/36/key (Caused by NameResolutionError("HTTPSConnection(host=\'c2f.public.quantco.cloud\', port=443): Failed to resolve \'c2f.public.quantco.cloud\' ([Errno 8] no`

## Game 37 - 2026-11-21 21:00:07 UTC
- status: **PHASE-1 fast submit 2 lines (1 sample; overwritten by final)**, elapsed 6.4s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), SUPER_ENS 1 (gemini-4-carbon), calib k_a=1.000 k_b=1.000
- lines: 2, sum a = 0.00, sum b = 0.00

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 0.00 | 0.00 | 0 | 0.0 | Clothing and jewellery stolen from the car | Clothing and jewellery are personal property; theft and property away from the insured location are excluded. calc: 1 pcs × €0.00 net × 1.19 = €0.00 gross; personal property and third-party theft excluded. [super p_cov=0.00 -> 0] |
| 2 | 0.00 | 0.00 | 0 | 0.0 | Vehicle costs | The car is a conveyance, and vehicle acquisition, use, repair, recovery and related costs are excluded. calc: 1 pcs × €0.00 net × 1.19 = €0.00 gross; conveyance-related expenditure is expressly excluded. [super p_cov=0.00 -> 0] |

## Game 37 - 2026-11-21 21:00:10 UTC
- status: **submitted 2 lines**, elapsed 9.1s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), SUPER_ENS 1 (gemini-4-carbon), calib k_a=1.000 k_b=1.000
- shadow limits: service-v1 {}
- lines: 2, sum a = 0.00, sum b = 0.00

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 0.00 | 0.00 | 0 | 0.0 | Clothing and jewellery stolen from the car | Buildings policy excludes theft (2.1, 3.1.4), personal belongings (4.3d), and off-site items in vehicles (4.3f, 4.5). calc: Not covered: 0 EUR. [super p_cov=0.00 -> 0] |
| 2 | 0.00 | 0.00 | 0 | 0.0 | Vehicle costs | Conveyances, vehicle repairs, and vehicle-related costs are excluded under 1.3, 3.1.4, 4.3e, and 5.2.5. calc: Not covered: 0 EUR. [super p_cov=0.00 -> 0] |

## Game 38 - 2026-11-21 21:13:29 UTC
- status: **PHASE-1 fast submit 6 lines (1 sample; overwritten by final)**, elapsed 9.6s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), SUPER_ENS 1 (gemini-4-carbon), calib k_a=1.000 k_b=1.000
- lines: 6, sum a = 1997.63, sum b = 2124.85

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 1367.06 | 1439.39 | 1488.0 | 0.98 | Air conditioning unit - living room (surge damaged, replaced | Fixed building climate installation; lightning overvoltage covered and unit was physically damaged. calc: 1 unit x EUR 1,250 net = EUR 1,250 net x 1.19 [super arms=['lu_i'] med=1488.0 sig=0.22 p_cov=0.98] |
| 2 | 0.00 | 0.00 | 0 | 0.0 | Air conditioning unit - kitchen (wall-mounted a couple of me | Climate-control equipment within five metres of cooking appliance is conclusively excluded for overvoltage damage. calc: 1 unit x EUR 1,250 net = EUR 1,250 net x 1.19; excluded under five-metre cooking-appliance rule [super p_cov=0.00 -> 0] |
| 3 | 316.27 | 336.96 | 351.0 | 0.94 | Installation - living-room unit | Necessary removal, fitting, connection and commissioning of covered replacement unit. calc: 3 labour hours x EUR 65 + EUR 100 materials = EUR 295 net x 1.19 [super arms=['lu_i'] med=351.0 sig=0.27 p_cov=0.94] |
| 4 | 0.00 | 0.00 | 0 | 0.0 | Installation - kitchen unit | Installation is ancillary to the excluded kitchen climate-control replacement. calc: 3 labour hours x EUR 65 + EUR 100 materials = EUR 295 net x 1.19; follows excluded unit [super p_cov=0.00 -> 0] |
| 5 | 261.92 | 283.02 | 297.5 | 0.9 | Floor console (equivalent stand for the living-room unit) | Existing console was scorched and unusable; equivalent support is part of covered replacement. calc: 1 console x EUR 250 net = EUR 250 net x 1.19 [super arms=['lu_i'] med=297.5 sig=0.33 p_cov=0.90] |
| 6 | 52.38 | 65.48 | 59.5 | 0.9 | Freight shipping | Ordinary freight follows covered living unit; half allocated because shipment also served excluded kitchen unit. calc: EUR 100 net shared freight x 50% covered allocation = EUR 50 net x 1.19 [super arms=['lu_i'] med=59.5 sig=0.33 p_cov=0.90] |

## Game 38 - 2026-11-21 21:13:35 UTC
- status: **submitted 6 lines**, elapsed 15.3s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), SUPER_ENS 1 (gemini-4-carbon), calib k_a=1.000 k_b=1.000
- shadow limits: service-v1 {}
- shadow limits: service-base-v1 {}
- role shadow: role-v1 2ba8133e1199143446fab2b81592bec4e17cd55da943e896b8ad8367caaab13d {"1": [1089.69, 1089.69], "2": [0.0, 0.0], "3": [360.07, 360.07], "4": [0.0, 0.0], "5": [119.95, 119.95], "6": [67.64, 67.64]}
- lines: 6, sum a = 1797.51, sum b = 1941.90

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 1188.82 | 1265.92 | 1318.22 | 0.961 | Air conditioning unit - living room (surge damaged, replaced | Fixed climate unit >5m from hob damaged by lightning surge; covered under 2.3.3 and 7.1.9(a). calc: 1 floor-console indoor AC unit ~965 EUR net x 1.19 VAT [super arms=['g4_i', 'g4_b', 'lu_i', 'lu_b'] med=1318.2 sig=0.27 p_cov=0.96] |
| 2 | 0.00 | 0.00 | 0 | 0.013 | Air conditioning unit - kitchen (wall-mounted a couple of me | Excluded under 2.3.10(c): climate-control unit within 5m of cooking appliance without kitchen climate endorsement. calc: Excluded under clause 2.3.10(c) -> 0 EUR [super p_cov=0.01 -> 0] |
| 3 | 361.58 | 394.02 | 416.44 | 0.95 | Installation - living-room unit | Covered installation, connection, commissioning and attendance for covered living-room unit under 7.1.9(c) and 7.1.13. calc: 3.5h HVAC technician x 75 EUR + 45 EUR call-out + 12 EUR sundries = 320 EUR net x 1.19 [super arms=['g4_i', 'g4_b', 'lu_i', 'lu_b'] med=416.4 sig=0.37 p_cov=0.95] |
| 4 | 0.00 | 0.00 | 0 | 0.013 | Installation - kitchen unit | Ancillary installation charge for excluded kitchen unit is not covered under 7.1.11. calc: Ancillary to excluded item 2 under 7.1.11 -> 0 EUR [super p_cov=0.01 -> 0] |
| 5 | 182.19 | 200.81 | 213.81 | 0.924 | Floor console (equivalent stand for the living-room unit) | Equivalent replacement stand for scorched original living-room console covered under 7.1.9(b). calc: 1 floor-mounting console/stand ~130 EUR net x 1.19 VAT [super arms=['g4_i', 'g4_b', 'lu_i', 'lu_b'] med=213.8 sig=0.42 p_cov=0.92] |
| 6 | 64.92 | 81.15 | 76.04 | 0.9 | Freight shipping | Shared freight apportioned under 7.1.11 to covered items only (~55-60% share of two-unit pallet shipment). calc: Two-unit freight ~110 EUR net x ~57% covered share = 63 EUR net x 1.19 VAT [super arms=['g4_i', 'g4_b', 'lu_i', 'lu_b'] med=76.0 sig=0.41 p_cov=0.90] |

- The six game 38 lines contain no eligible assessment or leak-detection package. The specialist candidate has zero effect on this round. [Scoring method](research/scoped-pricing/README.md)

- **Result (game 38, public leaderboard):** alpha net **+6,158.23 EUR**. Cumulative alpha net **15,211.80 EUR**, rank **6** after 38 completed games. The super-ensemble submission was positive; no configuration change recommended before the next game.

## Game 39 - 2026-11-21 21:26:56 UTC
- status: **PHASE-1 fast submit 15 lines (1 sample; overwritten by final)**, elapsed 16.1s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), SUPER_ENS 1 (gemini-4-carbon), calib k_a=1.000 k_b=1.000
- lines: 15, sum a = 788.99, sum b = 911.23

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 180.83 | 196.35 | 196.35 | 0.98 | Painting the disturbed wall area and closing the wall openin | Necessary reinstatement of the opened, affected wall; standard-grade patching and repainting only. calc: 2 hours x €65 + €35 materials, net €165 x 1.19 [super arms=['lu_i'] med=196.4 sig=0.32 p_cov=0.98] |
| 2 | 45.02 | 56.27 | 47.6 | 0.95 | Vehicle costs | One travel charge is payable for the repair contractor; shared once across the invoice. calc: One contractor attendance charge €40 net x 1.19 [super arms=['lu_i'] med=47.6 sig=0.22 p_cov=0.95] |
| 3 | 21.35 | 26.69 | 23.8 | 0.9 | Sealing material | Reasonable consumable for repairing the leaking cold-water connection. calc: 1 lot sealing consumables €20 net x 1.19 [super arms=['lu_i'] med=23.8 sig=0.43 p_cov=0.90] |
| 4 | 19.57 | 24.46 | 21.42 | 0.97 | Stainless steel pipe | One metre replacement pipe matches the described failed cold-water line. calc: 1 m x €18 net x 1.19 [super arms=['lu_i'] med=21.4 sig=0.36 p_cov=0.97] |
| 5 | 12.68 | 15.85 | 14.28 | 0.9 | Rock wool pipe insulation | Insulation is a plausible reinstatement material for the opened wall installation. calc: 1 m x €12 net x 1.19 [super arms=['lu_i'] med=14.3 sig=0.47 p_cov=0.90] |
| 6 | 72.69 | 90.86 | 77.35 | 0.9 | Installer hours | Necessary skilled labour, but the invoice's overall labour allocation appears excessive. calc: 1 hour x €65 net x 1.19 [super arms=['lu_i'] med=77.3 sig=0.25 p_cov=0.90] |
| 7 | 0.00 | 0.00 | 0 | 0.0 | Measuring device | Own diagnostic and measuring equipment is expressly excluded as contractor business overhead. calc: No indemnifiable amount: contractor diagnostic equipment is non-repair business equipment [super p_cov=0.00 -> 0] |
| 8 | 224.19 | 249.90 | 249.9 | 0.9 | Service technician hours | Repair and drying-related visits are plausible, but nine hours on this localized loss is not reasonable. calc: 3 hours x €70 net x 1.19 [super arms=['lu_i'] med=249.9 sig=0.43 p_cov=0.90] |
| 9 | 0.00 | 0.00 | 0 | 0.0 | Vehicle costs | Policy allows only the first travel, mileage, or call-out charge per contractor invoice. calc: €0: duplicate vehicle charge; one contractor travel charge already allowed [super p_cov=0.00 -> 0] |
| 10 | 50.00 | 62.51 | 53.55 | 0.95 | Construction dryer flat-rate charge | Drying the opened wall before closure is supported by the description and image. calc: One drying-operation deployment €45 net x 1.19 [super arms=['lu_i'] med=53.6 sig=0.27 p_cov=0.95] |
| 11 | 0.00 | 0.00 | 0 | 0.0 | Short saw blade | Tools and comparable contractor business equipment are not repair costs under the policy. calc: No indemnifiable amount: reusable or contractor tool consumable [super p_cov=0.00 -> 0] |
| 12 | 17.39 | 21.74 | 19.04 | 0.9 | Gunmetal, 2 pcs | Two standard fittings are plausible for reconnecting the repaired supply pipe. calc: 2 pcs x €8 net x 1.19 [super arms=['lu_i'] med=19.0 sig=0.36 p_cov=0.90] |
| 13 | 0.00 | 0.00 | 0 | 0.0 | Stainless steel pipe | The description supports one one-metre replacement, making this duplicate material non-indemnifiable. calc: €0: duplicate one-metre pipe charge for the same localized repair [super p_cov=0.00 -> 0] |
| 14 | 0.00 | 0.00 | 0 | 0.0 | Pipe insulation shell, 100 cm long | One metre of insulation is already listed and matches the stated immediate wall area. calc: €0: duplicate one-metre insulation charge for the same repaired section [super p_cov=0.00 -> 0] |
| 15 | 145.27 | 166.60 | 166.6 | 0.9 | Service technician hours | Some additional attendance is plausible, but the invoiced nine hours substantially exceeds the localized scope. calc: 2 hours x €70 net x 1.19 [super arms=['lu_i'] med=166.6 sig=0.54 p_cov=0.90] |

## Game 39 - 2026-11-21 21:27:22 UTC
- status: **submitted 15 lines**, elapsed 42.3s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), SUPER_ENS 1 (gemini-4-carbon), calib k_a=1.000 k_b=1.000
- shadow limits: service-v1 {}
- shadow limits: service-base-v1 {}
- role shadow: role-v1 cdb296c50a4438dad0405e1293cc611c3a1d911fb4294ab9871b9a08b09dbcb6 {"1": [237.59, 237.59], "2": [65.15, 65.15], "3": [10.36, 10.36], "4": [19.93, 19.93], "5": [11.63, 11.63], "6": [73.47, 80.1], "7": [0.0, 0.0], "8": [253.81, 253.81], "9": [0.0, 0.0], "10": [72.45, 72.45], "11": [0.0, 0.0], "12": [21.57, 21.57], "13": [0.0, 0.0], "14": [0.0, 0.0], "15": [210.69, 210.69]}
- lines: 15, sum a = 971.29, sum b = 1140.16

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 243.06 | 259.81 | 259.81 | 0.967 | Painting the disturbed wall area and closing the wall openin | Necessary reinstatement of the opened, affected wall; standard-grade patching and repainting only. [n=2, medians=[196.35, 297.5]] calc: 2 hours x €65 + €35 materials, net €165 x 1.19 [super arms=['lu_i', 'lu_b'] med=259.8 sig=0.26 p_cov=0.97] |
| 2 | 51.10 | 63.87 | 55.53 | 0.934 | Vehicle costs | One travel charge is payable for the repair contractor; shared once across the invoice. [n=2, medians=[47.6, 47.6]] calc: One contractor attendance charge €40 net x 1.19 [super arms=['lu_i', 'lu_b'] med=55.5 sig=0.33 p_cov=0.93] |
| 3 | 15.22 | 19.02 | 17.41 | 0.902 | Sealing material | Reasonable consumable for repairing the leaking cold-water connection. [n=2, medians=[17.85, 23.8]] calc: 1 lot sealing consumables €20 net x 1.19 [super arms=['lu_i', 'lu_b'] med=17.4 sig=0.53 p_cov=0.90] |
| 4 | 22.73 | 28.42 | 25.32 | 0.929 | Stainless steel pipe | One metre replacement pipe matches the described failed cold-water line. [n=2, medians=[21.42, 21.42]] calc: 1 m x €18 net x 1.19 [super arms=['lu_i', 'lu_b'] med=25.3 sig=0.43 p_cov=0.93] |
| 5 | 13.43 | 16.79 | 15.21 | 0.9 | Rock wool pipe insulation | Insulation is a plausible reinstatement material for the opened wall installation. [n=2, medians=[11.9, 14.28]] calc: 1 m x €12 net x 1.19 [super arms=['lu_i', 'lu_b'] med=15.2 sig=0.49 p_cov=0.90] |
| 6 | 72.84 | 91.05 | 77.34 | 0.9 | Installer hours | Necessary skilled labour, but the invoice's overall labour allocation appears excessive. [n=2, medians=[77.35, 77.35]] calc: 1 hour x €65 net x 1.19 [super arms=['lu_i', 'lu_b'] med=77.3 sig=0.24 p_cov=0.90] |
| 7 | 0.00 | 0.00 | 0 | 0.01 | Measuring device | Own diagnostic and measuring equipment is expressly excluded as contractor business overhead. [n=2, medians=[0.0, 0.0]] calc: No indemnifiable amount: contractor diagnostic equipment is non-repair business equipment [super p_cov=0.01 -> 0] |
| 8 | 298.95 | 344.62 | 344.62 | 0.9 | Service technician hours | Repair and drying-related visits are plausible, but nine hours on this localized loss is not reasonable. [n=2, medians=[232.05, 249.9]] calc: 3 hours x €70 net x 1.19 [super arms=['lu_i', 'lu_b'] med=344.6 sig=0.56 p_cov=0.90] |
| 9 | 0.00 | 0.00 | 0 | 0.032 | Vehicle costs | Policy allows only the first travel, mileage, or call-out charge per contractor invoice. [n=2, medians=[0.0, 0.0]] calc: €0: duplicate vehicle charge; one contractor travel charge already allowed [super p_cov=0.03 -> 0] |
| 10 | 87.79 | 109.74 | 98.51 | 0.943 | Construction dryer flat-rate charge | Drying the opened wall before closure is supported by the description and image. [n=2, medians=[53.55, 101.15]] calc: One drying-operation deployment €45 net x 1.19 [super arms=['lu_i', 'lu_b'] med=98.5 sig=0.45 p_cov=0.94] |
| 11 | 0.00 | 0.00 | 0 | 0.065 | Short saw blade | Tools and comparable contractor business equipment are not repair costs under the policy. [n=2, medians=[0.0, 7.14]] calc: No indemnifiable amount: reusable or contractor tool consumable [super p_cov=0.07 -> 0] |
| 12 | 21.96 | 27.45 | 24.4 | 0.9 | Gunmetal, 2 pcs | Two standard fittings are plausible for reconnecting the repaired supply pipe. [n=2, medians=[19.04, 28.56]] calc: 2 pcs x €8 net x 1.19 [super arms=['lu_i', 'lu_b'] med=24.4 sig=0.42 p_cov=0.90] |
| 13 | 0.00 | 0.00 | 0 | 0.036 | Stainless steel pipe | The description supports one one-metre replacement, making this duplicate material non-indemnifiable. [n=2, medians=[0.0, 0.0]] calc: €0: duplicate one-metre pipe charge for the same localized repair [super p_cov=0.04 -> 0] |
| 14 | 0.00 | 0.00 | 0 | 0.034 | Pipe insulation shell, 100 cm long | One metre of insulation is already listed and matches the stated immediate wall area. [n=2, medians=[0.0, 0.0]] calc: €0: duplicate one-metre insulation charge for the same repaired section [super p_cov=0.03 -> 0] |
| 15 | 144.21 | 179.39 | 199.32 | 0.593 | Service technician hours | Some additional attendance is plausible, but the invoiced nine hours substantially exceeds the localized scope. [n=2, medians=[166.6, 232.05]] calc: 2 hours x €70 net x 1.19 [super arms=['lu_i', 'lu_b'] med=199.3 sig=0.40 p_cov=0.59] |

- **Result (game 39, public leaderboard):** alpha net **-7,076.73 EUR**. Cumulative alpha net **8,135.07 EUR**, rank **7** after 39 completed games. The live Gemini/Luna configuration submitted successfully in 42.3s; no key or configuration change was made in this log update.

## Game 39 settlement audit

- Alpha received €13,453.94 and paid €20,530.67 for a net loss of €7,076.73. Lines 8 and 15 each billed nine technician hours. Together they lost €6,019.89 and incurred €3,994.23 in wrongful-rejection surcharges.
- All ten positive final lines name only the two Luna arms although Gemini was enabled. The older log omits provider names on the five zero lines. The technician calculations used three and two hours out of nine on each invoice line.
- The released 15-line invoice contained painting and building services. The specialist median proposal would have changed zero quotes. [Research and next test](research/scoped-pricing/README.md#first-game-after-the-rule-was-frozen) · [Alpha’s receipts](https://c2f.public.quantco.cloud/leaderboard/api/transactions?game_id=39&team=alpha)

## Game 40 - 2026-11-21 21:40:19 UTC
- status: **PHASE-1 fast submit 17 lines (1 sample; overwritten by final)**, elapsed 17.5s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), SUPER_ENS 1 (gemini-4-carbon), calib k_a=1.000 k_b=1.000
- lines: 17, sum a = 712.87, sum b = 805.04

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 33.75 | 42.19 | 38.0 | 0.9 | Profipress elbow 90° copper 15mm, 4 pcs | Fitting is consistent with reconnecting the failed copper heating pipe. calc: 4 pcs x €8 net = €32 net; x 1.19 = €38 gross [super arms=['lu_i'] med=38.0 sig=0.31 p_cov=0.90] |
| 2 | 95.90 | 95.90 | 107.0 | 0.9 | Profipress elbow 90° copper 28mm, 5 pcs | Larger fittings plausibly serve the documented plant-room pipe repair, though quantity is somewhat high. calc: 5 pcs x €18 net = €90 net; x 1.19 = €107 gross [super arms=['lu_i'] med=107.0 sig=0.28 p_cov=0.90] |
| 3 | 27.03 | 33.79 | 30.0 | 0.9 | Profipress elbow 45° copper 28mm, 1 pc | A bend fitting is plausibly required to reconnect the cut heating pipe. calc: 1 pc x €25 net = €25 net; x 1.19 = €30 gross [super arms=['lu_i'] med=30.0 sig=0.27 p_cov=0.90] |
| 4 | 5.01 | 6.26 | 6.0 | 0.9 | Grub screw, 8 pcs | Small fixings are allowable consumables for the covered pipe work. calc: 8 pcs x €0.60 net = €4.80 net; x 1.19 = €6 gross [super arms=['lu_i'] med=6.0 sig=0.47 p_cov=0.90] |
| 5 | 8.63 | 10.79 | 10.0 | 0.9 | Two-screw pipe clamp 25 mm, 4 pcs | Clamps plausibly support reinstatement of the repaired heating pipe. calc: 4 pcs x €2 net = €8 net; x 1.19 = €10 gross [super arms=['lu_i'] med=10.0 sig=0.38 p_cov=0.90] |
| 6 | 82.99 | 103.73 | 91.0 | 0.9 | Copper pipe 15x1, 6.4 m | Replacement pipe is directly attributable to the failed pipe repair. calc: 6.4 m x €12 net = €76.80 net; x 1.19 = €91 gross [super arms=['lu_i'] med=91.0 sig=0.24 p_cov=0.90] |
| 7 | 209.04 | 222.72 | 232.0 | 0.9 | Service technician hours, 6.75 hrs | Repair is described as straightforward; invoiced hours exceed a reasonable allowance. calc: 3.0 reasonable hours x €65 net = €195 net; x 1.19 = €232 gross [super arms=['lu_i'] med=232.0 sig=0.27 p_cov=0.90] |
| 8 | 93.90 | 93.90 | 107.0 | 0.9 | Helper hours, 5.75 hrs | Some assistance may be necessary, but 5.75 hours is excessive for this straightforward repair. calc: 2.0 reasonable hours x €45 net = €90 net; x 1.19 = €107 gross [super arms=['lu_i'] med=107.0 sig=0.34 p_cov=0.90] |
| 9 | 51.16 | 63.95 | 57.0 | 0.9 | Rock wool pipe insulation, 6 pcs | Re-insulation is expressly identified as part of restoring the affected pipe. calc: 6 pcs x €8 net = €48 net; x 1.19 = €57 gross [super arms=['lu_i'] med=57.0 sig=0.28 p_cov=0.90] |
| 10 | 10.41 | 13.01 | 12.0 | 0.9 | Binding wire, 2 kg | Binding wire can secure the replacement rock-wool insulation. calc: 2 kg x €5 net = €10 net; x 1.19 = €12 gross [super arms=['lu_i'] med=12.0 sig=0.37 p_cov=0.90] |
| 11 | 20.03 | 25.03 | 24.0 | 0.9 | Small parts and consumables, 1 pcs | Minor consumables supporting the covered repair are indemnifiable, but only at a modest allowance. calc: One reasonable consumables allowance €20 net; x 1.19 = €24 gross [super arms=['lu_i'] med=24.0 sig=0.47 p_cov=0.90] |
| 12 | 44.10 | 55.12 | 48.0 | 0.9 | Vehicle costs, 1 pc | One vehicle charge is permitted for the covered plumbing contractor's attendance. calc: 1 attendance charge x €40 net = €40 net; x 1.19 = €48 gross [super arms=['lu_i'] med=48.0 sig=0.22 p_cov=0.90] |
| 13 | 30.92 | 38.65 | 36.0 | 0.9 | Construction waste disposal, 1 pc | Disposal of removed pipe and insulation is a covered consequential repair cost. calc: One small disposal load €30 net; x 1.19 = €36 gross [super arms=['lu_i'] med=36.0 sig=0.39 p_cov=0.90] |
| 14 | 0.00 | 0.00 | 0 | 0.02 | Repainting of basement hallway (outside boiler room), 12 m² | The hallway was outside the affected plant room and repainting is unrelated maintenance. calc: No indemnifiable amount; unaffected hallway maintenance is excluded [super p_cov=0.02 -> 0] |
| 15 | 0.00 | 0.00 | 0 | 0.01 | Laminate flooring replacement – adjacent storage room (undam | Policy excludes work on unaffected parts, including an adjacent undamaged storage room. calc: No indemnifiable amount; replacement concerns an expressly undamaged room [super p_cov=0.01 -> 0] |
| 16 | 0.00 | 0.00 | 0 | 0.01 | Outdoor garden tap service, 1 flat rate | The outdoor tap was not affected by the escaping water or pipe failure. calc: No indemnifiable amount; garden-tap servicing is unrelated maintenance [super p_cov=0.01 -> 0] |
| 17 | 0.00 | 0.00 | 0 | 0.01 | Processing flat fee, 1 pcs | General processing charges are not repair costs under the policy. calc: No indemnifiable amount; separate processing or administration fee [super p_cov=0.01 -> 0] |

## Game 40 - 2026-11-21 21:40:28 UTC
- status: **submitted 17 lines**, elapsed 26.6s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), SUPER_ENS 1 (gemini-4-carbon), calib k_a=1.000 k_b=1.000
- provider coverage: {"lines": 17, "gemini": 17, "primary": 17, "both": 17}
- pricing draw: 402190c6381fefa14b2da3abf6bdd6cd34cc128de8d211f596caa20dc30ae5dc
- shadow limits: service-v1 {}
- shadow limits: service-base-v1 {}
- specialist shadow: specialist-median-v1 968fed73e805c0c9c34fcc075361fcba99c27d5b13ef73ac3faefc255f4e6dd8 {}
- role shadow: role-v1 c532ddaaa3e4b72bca1859c11101ffaa933b5b164c941526f2c609736b7eaa0e {"1": [36.22, 36.22], "2": [89.81, 89.81], "3": [24.64, 27.39], "4": [5.25, 5.25], "5": [10.09, 10.09], "6": [82.97, 82.97], "7": [490.45, 534.73], "8": [227.05, 227.05], "9": [68.6, 68.6], "10": [9.07, 9.07], "11": [12.73, 12.73], "12": [64.98, 64.98], "13": [23.28, 29.73], "14": [0.0, 0.0], "15": [0.0, 0.0], "16": [0.0, 0.0], "17": [0.0, 0.0]}
- lines: 17, sum a = 947.15, sum b = 1106.58

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 23.55 | 29.44 | 27.44 | 0.938 | Profipress elbow 90° copper 15mm | Covered pipe repair material under 2.4.3 and 7.1.7(c). calc: 4 pcs x 4.00 EUR net = 16.00 x 1.19 = 19.04 EUR [super arms=['g4_i', 'g4_b', 'lu_i', 'lu_b'] med=27.4 sig=0.40 p_cov=0.94] |
| 2 | 61.41 | 76.76 | 71.26 | 0.917 | Profipress elbow 90° copper 28mm | Covered copper press fittings for heating pipe repair in plant room. calc: 5 pcs x 8.00 EUR net = 40.00 x 1.19 = 47.60 EUR [super arms=['g4_i', 'g4_b', 'lu_i', 'lu_b'] med=71.3 sig=0.39 p_cov=0.92] |
| 3 | 12.70 | 15.88 | 15.18 | 0.919 | Profipress elbow 45° copper 28mm | Covered copper press fitting for heating pipe repair. calc: 1 pc x 8.00 EUR net = 8.00 x 1.19 = 9.52 EUR [super arms=['g4_i', 'g4_b', 'lu_i', 'lu_b'] med=15.2 sig=0.46 p_cov=0.92] |
| 4 | 5.41 | 6.77 | 6.55 | 0.917 | Grub screw | Covered pipe mounting hardware under 7.1.7(c). calc: 8 pcs x 0.80 EUR net = 6.40 x 1.19 = 7.62 EUR [super arms=['g4_i', 'g4_b', 'lu_i', 'lu_b'] med=6.5 sig=0.49 p_cov=0.92] |
| 5 | 12.84 | 16.05 | 15.38 | 0.917 | Two-screw pipe clamp 25 mm | Covered pipe clamps for repaired heating pipework. calc: 4 pcs x 3.50 EUR net = 14.00 x 1.19 = 16.66 EUR [super arms=['g4_i', 'g4_b', 'lu_i', 'lu_b'] med=15.4 sig=0.47 p_cov=0.92] |
| 6 | 77.22 | 96.53 | 85.54 | 0.934 | Copper pipe 15x1 | Covered replacement copper pipe for failed heating pipework. calc: 6.4 m x 10.00 EUR/m net = 64.00 x 1.19 = 76.16 EUR [super arms=['g4_i', 'g4_b', 'lu_i', 'lu_b'] med=85.5 sig=0.27 p_cov=0.93] |
| 7 | 378.64 | 419.77 | 448.61 | 0.93 | Service technician hours | Skilled SHK plumber labour for pipe replacement and re-insulation under 7.1.7(g). calc: 6.75 hrs x 68.00 EUR/h net = 459.00 x 1.19 = 546.21 EUR [super arms=['g4_i', 'g4_b', 'lu_i', 'lu_b'] med=448.6 sig=0.44 p_cov=0.93] |
| 8 | 196.83 | 222.19 | 240.23 | 0.9 | Helper hours | Helper labour supporting heating pipe repair and insulation work. calc: 5.75 hrs x 45.00 EUR/h net = 258.75 x 1.19 = 307.91 EUR [super arms=['g4_i', 'g4_b', 'lu_i', 'lu_b'] med=240.2 sig=0.52 p_cov=0.90] |
| 9 | 72.09 | 90.11 | 81.48 | 0.93 | Rock wool pipe insulation | Covered rock wool insulation shells as shown in plant room photo. calc: 6 pcs x 12.00 EUR net = 72.00 x 1.19 = 85.68 EUR [super arms=['g4_i', 'g4_b', 'lu_i', 'lu_b'] med=81.5 sig=0.32 p_cov=0.93] |
| 10 | 11.29 | 14.11 | 13.82 | 0.917 | Binding wire | Covered wire/fastening material for rock wool pipe insulation. calc: 2 kg x 6.50 EUR/kg net = 13.00 x 1.19 = 15.47 EUR [super arms=['g4_i', 'g4_b', 'lu_i', 'lu_b'] med=13.8 sig=0.53 p_cov=0.92] |
| 11 | 22.32 | 27.90 | 26.45 | 0.93 | Small parts and consumables | Covered minor consumables and installation material under 7.1.7(c) and 7.1.8(e). calc: 1 flat x 20.00 EUR net = 20.00 x 1.19 = 23.80 EUR [super arms=['g4_i', 'g4_b', 'lu_i', 'lu_b'] med=26.5 sig=0.44 p_cov=0.93] |
| 12 | 43.80 | 54.76 | 48.91 | 0.95 | Vehicle costs | One call-out/vehicle charge per contractor invoice covered under 7.1.7(f). calc: 1 flat x 40.00 EUR net = 40.00 x 1.19 = 47.60 EUR [super arms=['g4_i', 'g4_b', 'lu_i', 'lu_b'] med=48.9 sig=0.29 p_cov=0.95] |
| 13 | 29.05 | 36.31 | 35.22 | 0.9 | Construction waste disposal | Disposal of old pipe/insulation debris covered under 5.2.1 and 7.1.7(a). calc: Small repair waste disposal 25.00 EUR net x 1.19 = 29.75 EUR [super arms=['g4_i', 'g4_b', 'lu_i', 'lu_b'] med=35.2 sig=0.50 p_cov=0.90] |
| 14 | 0.00 | 0.00 | 0 | 0.009 | Repainting of basement hallway (outside boiler room) 12 m² | Excluded under 3.5 and 7.1.5: hallway outside boiler room was unaffected by leak. calc: Not covered / unrelated; fair indemnity 0 EUR [super p_cov=0.01 -> 0] |
| 15 | 0.00 | 0.00 | 0 | 0.005 | Laminate flooring replacement – adjacent storage room (undam | Excluded under 3.5 and 7.1.5: adjacent storage room was undamaged by leak. calc: Not covered / unrelated; fair indemnity 0 EUR [super p_cov=0.00 -> 0] |
| 16 | 0.00 | 0.00 | 0 | 0.005 | Outdoor garden tap service | Excluded under 7.1.8(a) and 7.1.5: unrelated general home maintenance. calc: Not covered / unrelated maintenance; fair indemnity 0 EUR [super p_cov=0.00 -> 0] |
| 17 | 0.00 | 0.00 | 0 | 0.008 | Processing flat fee | Excluded under 7.1.8(b): administrative/processing fees are not indemnified. calc: Excluded overhead charge under 7.1.8(b); fair indemnity 0 EUR [super p_cov=0.01 -> 0] |

- **Result (game 40, public leaderboard):** alpha net **-4,458.45 EUR**. Cumulative alpha net **3,676.62 EUR**, rank **8** after 40 completed games. PR 20 ran in shadow mode: `specialist-median-v1` made no candidate changes, while provider coverage was complete (Gemini and primary arms returned for all 17 lines).

## Game 40 settlement review

Alpha lost €4,458.45 on the 17-line plumbing invoice. The 6.75-hour service technician line lost €2,646 and the 5.75-hour helper line lost €1,342. Alpha charged €378.64 and €196.83 respectively. On those lines it rejected nine and seven fair bills, incurring €3,376.41 in surcharges. These figures come from the released invoice and alpha’s own receipts. The final received both providers on all 17 lines. Its written calculations used all 6.75 and 5.75 hours and yielded €546.21 and €307.91 gross. The final limits fell to €419.77 and €222.19. Using those two written totals as insurer limits would have saved exactly €2,431.39, including 12 avoided wrongful rejections. [Game 40 receipts](https://c2f.public.quantco.cloud/leaderboard/api/transactions?game_id=40&team=alpha)

Games 39 and 40 lost €11,535.18 combined. Games 32–40 lost €25,093.40. The earlier losses include an overpricing failure on game 33 and a specialist-service underpricing failure on game 34. Game 40 contained zero eligible specialist packages under PR #20.

### Hourly reviewer-limit replay

The comparison includes all 40 released invoices. It matches payable rows named service technician hours, measurement technician or helper hours with explicit hour quantities. Six lines qualify across games 21, 34, 39 and 40. Each candidate retains the actual charge and raises the insurer limit to at least billed hours × hourly rate × 1.19. The technician range comes from the incumbent prompt. The helper rates are exploratory assumptions. Bounds use alpha’s own settled matches and fixed rival bills. For game 40, every rejected bill on the two tested lines was fair and its amount is recoverable from the settlement, so the savings are exact at the recorded final limits.

| Technician / helper net €/hour | Incremental net, games 1–38 | Game 39 | Game 40 |
|---|---:|---:|---:|
| 55 / 40 | −€3,665 to €0 | +€1,360 | +€134 |
| 65 / 45 | −€4,332 to €0 | +€3,262 | +€2,162 |
| 75 / 55 | −€4,998 to €0 | +€3,191 to +€3,994 | +€3,183 |

Game 21 accounts for the earlier downside. Four rejected zero-payment bills on the 14-hour technician line have hidden amounts. Raising the limit can admit inflated bills. The original game 21 calculation already used 14 hours. Game 39 explicitly reduced nine to three and two. Testing whether a reduction has support in the policy or an identifiable duplicate is more promising than raising all hourly limits.

## Game 41 - 2026-11-21 21:53:40 UTC
- status: **PHASE-1 fast submit 18 lines (1 sample; overwritten by final)**, elapsed 20.1s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), SUPER_ENS 1 (gemini-4-carbon), calib k_a=1.000 k_b=1.000
- lines: 18, sum a = 441.65, sum b = 519.61

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 129.89 | 129.89 | 142.0 | 0.9 | Bicycle frame replacement | Frame damage is expressly reported; standard-grade replacement and fitting are repair costs, subject to EUR 500 mobility limit. calc: 1 x 250 EUR net frame + 1 x 25 EUR net fitting, then x 1.19; rateably reduced by mobility sub-limit [super arms=['lu_i'] med=142.0 sig=0.23 p_cov=0.90] |
| 2 | 45.05 | 56.32 | 50.0 | 0.95 | Bicycle brake replacement | Genuine theft damage to brakes is reported; necessary standard-grade repair is covered. calc: 1 x 70 EUR net brake assembly + 0.5 h x 65 EUR, then x 1.19; rateably reduced [super arms=['lu_i'] med=50.0 sig=0.27 p_cov=0.95] |
| 3 | 0.00 | 0.00 | 0 | 0.02 | Replacement AirTag tracker | Tracker was used to locate the bicycle but is not reported stolen or damaged. calc: No indemnifiable amount: tracker replacement is not damage to an affected item [super p_cov=0.02 -> 0] |
| 4 | 0.00 | 0.00 | 0 | 0.0 | Service second household bicycle (not stolen) | Maintenance of the second, unaffected bicycle is expressly excluded. calc: No indemnifiable amount: service of unaffected property [super p_cov=0.00 -> 0] |
| 5 | 0.00 | 0.00 | 0 | 0.0 | New helmet and lights | Helmet and lights were newly bought and are not reported as affected items. calc: No indemnifiable amount: new supplementary equipment, neither taken nor damaged [super p_cov=0.00 -> 0] |
| 6 | 9.74 | 12.18 | 12.0 | 0.9 | Shipping | Reasonable carriage supporting the covered repair is ancillary repair cost. calc: 1 x 20 EUR net carriage, then x 1.19; allocated to covered bicycle repair and rateably reduced [super arms=['lu_i'] med=12.0 sig=0.54 p_cov=0.90] |
| 7 | 18.98 | 23.73 | 22.0 | 0.9 | Vehicle costs | One reasonable vehicle charge can support the covered repair; duplicate travel is not allowed. calc: 1 x 35 EUR net vehicle charge, then x 1.19; one shared attendance allocation, rateably reduced [super arms=['lu_i'] med=22.0 sig=0.38 p_cov=0.90] |
| 8 | 18.02 | 22.53 | 20.0 | 0.9 | Assembly costs | Assembly of replacement frame and brakes is part of necessary repair. calc: 0.5 h x 65 EUR net assembly, then x 1.19; rateably reduced [super arms=['lu_i'] med=20.0 sig=0.27 p_cov=0.90] |
| 9 | 4.71 | 5.89 | 6.0 | 0.9 | Miscellaneous items | Small consumed fixings may support repair, but only reasonable repair-related sundries qualify. calc: 1 x 10 EUR net repair sundries, then x 1.19; rateably reduced [super arms=['lu_i'] med=6.0 sig=0.63 p_cov=0.90] |
| 10 | 18.65 | 23.31 | 22.0 | 0.9 | Apprentice hours | Labour supporting covered frame and brake repair is indemnifiable at customary trade rates. calc: 1 h x 35 EUR net apprentice labour, then x 1.19; rateably reduced [super arms=['lu_i'] med=22.0 sig=0.43 p_cov=0.90] |
| 11 | 36.75 | 45.94 | 41.0 | 0.9 | Skilled worker hours | Skilled repair labour is necessary for the reported bicycle damage. calc: 1 h x 65 EUR net skilled labour, then x 1.19; rateably reduced [super arms=['lu_i'] med=41.0 sig=0.28 p_cov=0.90] |
| 12 | 28.66 | 35.83 | 31.25 | 0.96 | Locksmith call-out to recovery site | Required attendance to recover the stolen bicycle is expressly covered under recovery costs. calc: 1 x 40 EUR net attendance, then x 1.19; recovery cost, rateably reduced [super arms=['lu_i'] med=31.3 sig=0.22 p_cov=0.96] |
| 13 | 33.34 | 41.67 | 37.0 | 0.94 | Cut and remove seized lock to release bicycle | Cutting the seized securing device was necessary to release the recovered bicycle. calc: 2 x 30 EUR net cutting/removal, then x 1.19; recovery cost, rateably reduced [super arms=['lu_i'] med=37.0 sig=0.27 p_cov=0.94] |
| 14 | 0.00 | 0.00 | 0 | 0.08 | Vehicle costs – return visit | Description identifies this as a second call-out; only required recovery attendances are covered. calc: No indemnifiable amount: second return visit is not shown necessary for recovery [super p_cov=0.08 -> 0] |
| 15 | 56.96 | 71.20 | 62.0 | 0.98 | Impound release / storage fee paid to recover bicycle | EUR 100 plus VAT was required by the yard to release the recovered bicycle. calc: 100 EUR net storage/release fee x 1.19 = 119 EUR gross; rateably reduced by mobility sub-limit [super arms=['lu_i'] med=62.0 sig=0.22 p_cov=0.98] |
| 16 | 0.00 | 0.00 | 0 | 0.0 | Administrative and claim-processing fee | Policy expressly excludes administrative, file-opening and claim-processing charges. calc: No indemnifiable amount: claim administration and processing are expressly excluded [super p_cov=0.00 -> 0] |
| 17 | 9.74 | 12.17 | 11.0 | 0.9 | Apprentice hours | Recovery labour for cutting and releasing the lock is covered under the recovery-cost provision. calc: 0.5 h x 35 EUR net recovery labour, then x 1.19; rateably reduced [super arms=['lu_i'] med=11.0 sig=0.32 p_cov=0.90] |
| 18 | 31.16 | 38.95 | 34.0 | 0.9 | Skilled worker hours | Skilled labour needed to release the recovered bicycle is covered, subject to the shared limit. calc: 1 h x 65 EUR net recovery labour, then x 1.19; rateably reduced [super arms=['lu_i'] med=34.0 sig=0.23 p_cov=0.90] |

## Game 41 - 2026-11-21 21:53:49 UTC
- status: **submitted 18 lines**, elapsed 28.7s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), SUPER_ENS 1 (gemini-4-carbon), calib k_a=1.000 k_b=1.000
- provider coverage: {"lines": 18, "gemini": 18, "primary": 18, "both": 18}
- hourly review: {"11": {"worker": "skilled worker hours", "billed_hours": 1.0, "repeated": false, "reason": "1 hr skilled mechanic labour for covered repair (7.1.7d), scaled rateably under EUR 500 sub-limit (4.2.2).", "reference": 37.71, "calculated": 37.71, "billed": 37.71, "status": "unverified calculation"}, "18": {"worker": "skilled worker hours", "billed_hours": 1.0, "repeated": false, "reason": "Skilled locksmith labour for lock removal covered under 5.2.2(b), scaled under EUR 500 sub-limit (4.2.2).", "reference": 35.02, "calculated": 35.02, "billed": 35.02, "status": "unverified calculation"}}
- shadow limits: hourly-calculated-v1 {}
- shadow limits: hourly-billed-v1 {}
- pricing draw: af3393e3a7f35ca77c0f09d913c35b5b5088120d48ec201f3d7307212cacec2d
- shadow limits: service-v1 {}
- shadow limits: service-base-v1 {}
- specialist shadow: specialist-median-v1 968fed73e805c0c9c34fcc075361fcba99c27d5b13ef73ac3faefc255f4e6dd8 {}
- role shadow: role-v1 c532ddaaa3e4b72bca1859c11101ffaa933b5b164c941526f2c609736b7eaa0e {"1": [143.61, 143.61], "2": [48.85, 54.4], "3": [0.0, 0.0], "4": [0.0, 0.0], "5": [0.0, 0.0], "6": [11.71, 12.45], "7": [19.76, 19.76], "8": [24.47, 24.47], "9": [8.68, 9.1], "10": [6.5, 6.5], "11": [16.6, 16.6], "12": [39.23, 39.23], "13": [29.58, 29.58], "14": [0.0, 0.0], "15": [62.19, 62.19], "16": [0.0, 0.0], "17": [15.04, 15.04], "18": [33.76, 33.76]}
- lines: 18, sum a = 445.41, sum b = 527.69

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 162.50 | 174.07 | 181.96 | 0.934 | Bicycle frame replacement | Covered theft damage to frame (2.3.1b, 7.1.7b), scaled rateably under EUR 500 mobility sub-limit (4.2.2). calc: 450 net x 1.19 = 535.50 gross, scaled x 0.402 for EUR 500 sub-limit [super arms=['g4_i', 'g4_b', 'lu_i', 'lu_b'] med=182.0 sig=0.29 p_cov=0.93] |
| 2 | 36.44 | 45.55 | 41.1 | 0.949 | Bicycle brake replacement | Covered theft damage to brakes (2.3.1b, 7.1.7b), scaled rateably under EUR 500 sub-limit (4.2.2). calc: 80 net x 1.19 = 95.20 gross, scaled x 0.402 for EUR 500 sub-limit [super arms=['g4_i', 'g4_b', 'lu_i', 'lu_b'] med=41.1 sig=0.31 p_cov=0.95] |
| 3 | 0.00 | 0.00 | 0 | 0.038 | Replacement AirTag tracker | AirTag worked to track bike and was recovered undamaged; elective renewal excluded (2.3.3d, 3.1.6, 4.2.3). calc: Excluded undamaged accessory renewal = 0 [super p_cov=0.04 -> 0] |
| 4 | 0.00 | 0.00 | 0 | 0.0 | Service second household bicycle (not stolen) | Unaffected household item and routine servicing are expressly excluded (1.3, 3.1.6, 7.1.5). calc: Excluded unaffected item and maintenance = 0 [super p_cov=0.00 -> 0] |
| 5 | 0.00 | 0.00 | 0 | 0.008 | New helmet and lights | Additional/supplementary accessories not stolen or damaged in the event are excluded (3.1.7, 4.2.3). calc: Excluded supplementary equipment = 0 [super p_cov=0.01 -> 0] |
| 6 | 8.81 | 11.01 | 10.52 | 0.9 | Shipping | Freight of replacement frame/parts covered under 7.1.7(f), scaled rateably under EUR 500 sub-limit (4.2.2). calc: 25 net x 1.19 = 29.75 gross, scaled x 0.402 for EUR 500 sub-limit [super arms=['g4_i', 'g4_b', 'lu_i', 'lu_b'] med=10.5 sig=0.46 p_cov=0.90] |
| 7 | 15.44 | 19.30 | 17.97 | 0.9 | Vehicle costs | Trade attendance/transport for bike repair covered (7.1.7f/g), scaled rateably under EUR 500 sub-limit. calc: 40 net x 1.19 = 47.60 gross, scaled x 0.402 for EUR 500 sub-limit [super arms=['g4_i', 'g4_b', 'lu_i', 'lu_b'] med=18.0 sig=0.39 p_cov=0.90] |
| 8 | 26.82 | 33.52 | 30.92 | 0.901 | Assembly costs | Frame swap and brake assembly covered under 7.1.7(c), scaled rateably under EUR 500 sub-limit (4.2.2). calc: 75 net x 1.19 = 89.25 gross, scaled x 0.402 for EUR 500 sub-limit [super arms=['g4_i', 'g4_b', 'lu_i', 'lu_b'] med=30.9 sig=0.37 p_cov=0.90] |
| 9 | 5.56 | 6.95 | 6.83 | 0.9 | Miscellaneous items | Small parts, cables and lubricants for frame/brake repair covered (7.1.7e), scaled under EUR 500 sub-limit. calc: 15 net x 1.19 = 17.85 gross, scaled x 0.402 for EUR 500 sub-limit [super arms=['g4_i', 'g4_b', 'lu_i', 'lu_b'] med=6.8 sig=0.53 p_cov=0.90] |
| 10 | 15.27 | 19.08 | 17.46 | 0.9 | Apprentice hours | 1 hr apprentice labour for covered repair (7.1.7d), scaled rateably under EUR 500 sub-limit (4.2.2). calc: 1 hr x 35 net x 1.19 = 41.65 gross, scaled x 0.402 for EUR 500 sub-limit [super arms=['g4_i', 'g4_b', 'lu_i', 'lu_b'] med=17.5 sig=0.35 p_cov=0.90] |
| 11 | 30.17 | 37.71 | 33.62 | 0.9 | Skilled worker hours | 1 hr skilled mechanic labour for covered repair (7.1.7d), scaled rateably under EUR 500 sub-limit (4.2.2). calc: 1 hr x 65 net x 1.19 = 77.35 gross, scaled x 0.402 for EUR 500 sub-limit [super arms=['g4_i', 'g4_b', 'lu_i', 'lu_b'] med=33.6 sig=0.28 p_cov=0.90] |
| 12 | 26.47 | 33.09 | 29.53 | 0.951 | Locksmith call-out to recovery site | Locksmith attendance at recovery site covered (5.2.2a), scaled rateably under EUR 500 sub-limit (4.2.2). calc: 42 net x 1.19 = 49.98 gross, scaled x 0.402 for EUR 500 sub-limit [super arms=['g4_i', 'g4_b', 'lu_i', 'lu_b'] med=29.5 sig=0.28 p_cov=0.95] |
| 13 | 26.73 | 33.42 | 30.32 | 0.952 | Cut and remove seized lock to release bicycle | Cutting seized lock to release bike covered (5.2.2b), scaled rateably under EUR 500 sub-limit (4.2.2). calc: 2 pcs x 27.50 net x 1.19 = 65.45 gross, scaled x 0.402 for EUR 500 sub-limit [super arms=['g4_i', 'g4_b', 'lu_i', 'lu_b'] med=30.3 sig=0.33 p_cov=0.95] |
| 14 | 0.00 | 0.00 | 0 | 0.08 | Vehicle costs – return visit | Unexplained second call-out flagged in report; extra attendances beyond required work excluded (7.1.8f). calc: Excluded unnecessary return visit = 0 [super p_cov=0.08 -> 0] |
| 15 | 49.66 | 62.07 | 54.05 | 0.97 | Impound release / storage fee paid to recover bicycle | EUR 100+VAT yard storage fee covered under 5.2.2(c), scaled rateably under EUR 500 sub-limit (4.2.2). calc: 100 net x 1.19 = 119.00 gross, scaled x 0.402 for EUR 500 sub-limit [super arms=['g4_i', 'g4_b', 'lu_i', 'lu_b'] med=54.1 sig=0.22 p_cov=0.97] |
| 16 | 0.00 | 0.00 | 0 | 0.0 | Administrative and claim-processing fee | Administrative and claim-processing fees are expressly excluded under 3.1.5 and 7.1.8(d)/(e). calc: Excluded administration/processing fee = 0 [super p_cov=0.00 -> 0] |
| 17 | 13.52 | 16.90 | 15.49 | 0.9 | Apprentice hours | Apprentice labour for lock removal covered under 5.2.2(b), scaled rateably under EUR 500 sub-limit (4.2.2). calc: 1 hr x 35 net x 1.19 = 41.65 gross, scaled x 0.402 for EUR 500 sub-limit [super arms=['g4_i', 'g4_b', 'lu_i', 'lu_b'] med=15.5 sig=0.35 p_cov=0.90] |
| 18 | 28.02 | 35.02 | 31.31 | 0.904 | Skilled worker hours | Skilled locksmith labour for lock removal covered under 5.2.2(b), scaled under EUR 500 sub-limit (4.2.2). calc: 1 hr x 65 net x 1.19 = 77.35 gross, scaled x 0.402 for EUR 500 sub-limit [super arms=['g4_i', 'g4_b', 'lu_i', 'lu_b'] med=31.3 sig=0.29 p_cov=0.90] |

- **Result (game 41, public leaderboard):** alpha net **+1,767.47 EUR**. Cumulative alpha net **5,444.09 EUR**, rank **8** after 41 completed games. PR 20 provider coverage was complete (Gemini and primary arms returned for all 18 lines). PR 21 hourly-labor review stayed shadow-only; both verified labor candidates made no limit changes.

## Game 42 - 2026-11-21 22:06:53 UTC
- status: **PHASE-1 fast submit 6 lines (1 sample; overwritten by final)**, elapsed 12.1s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), SUPER_ENS 1 (gemini-4-carbon), calib k_a=1.000 k_b=1.000
- lines: 6, sum a = 2919.65, sum b = 3094.64

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 1804.37 | 1899.84 | 1964.0 | 0.98 | Air conditioning unit - living room (higher-output replaceme | Lightning damaged the fixed unit; indemnity is limited to the pre-loss 3.5 kW standard, excluding the 7.1 kW upgrade. calc: Equivalent 3.5 kW standard split unit EUR 1,650 net x 1.19 = EUR 1,963.50 gross [super arms=['lu_i'] med=1964.0 sig=0.22 p_cov=0.98] |
| 2 | 1032.50 | 1091.33 | 1131.0 | 0.95 | Installation | Replacement installation is necessary for the covered equivalent unit; one ordinary attendance is included. calc: 10 labour hours x EUR 65 + EUR 300 materials, net EUR 950 x 1.19 = EUR 1,130.50 gross [super arms=['lu_i'] med=1131.0 sig=0.24 p_cov=0.95] |
| 3 | 0.00 | 0.00 | 0 | 0.0 | Decorative floor console (chosen for room appearance, not re | Policy excludes appearance improvements and supports not required to set the replacement in place. calc: No indemnifiable amount: decorative appearance upgrade, not required to install the replacement [super p_cov=0.00 -> 0] |
| 4 | 82.78 | 103.47 | 95.0 | 0.9 | Freight shipping | Ordinary freight for the covered equivalent unit is ancillary and follows the covered replacement. calc: Ordinary carriage allowance EUR 80 net x 1.19 = EUR 95.20 gross [super arms=['lu_i'] med=95.0 sig=0.36 p_cov=0.90] |
| 5 | 0.00 | 0.00 | 0 | 0.0 | Express delivery surcharge | Policy excludes expedited, timed and comparable delivery surcharges absent prior insurer agreement. calc: No indemnifiable amount: express/timed delivery surcharge EUR 0 gross [super p_cov=0.00 -> 0] |
| 6 | 0.00 | 0.00 | 0 | 0.0 | Contractor administration fee | General administrative and processing charges are expressly excluded, regardless of covered work. calc: No indemnifiable amount: administration and paperwork fee EUR 0 gross [super p_cov=0.00 -> 0] |

## Game 42 - 2026-11-21 22:06:57 UTC
- status: **submitted 6 lines**, elapsed 16.2s, model `gpt-5.6-luna`, A=q0.30, B_Q=0.40, RND ensemble (K_OTHER 1.00, base K 0.85, small-b x1.30), SUPER_ENS 1 (gemini-4-carbon), calib k_a=1.000 k_b=1.000
- provider coverage: {"lines": 6, "gemini": 6, "primary": 6, "both": 6}
- hourly review: {}
- shadow limits: hourly-calculated-v1 {}
- shadow limits: hourly-billed-v1 {}
- pricing draw: bc58f2aa8e21cfc3b325c131839068d3465f35ea74111340e7d3c3e7e8ffc85d
- shadow limits: service-v1 {}
- shadow limits: service-base-v1 {}
- specialist shadow: specialist-median-v1 968fed73e805c0c9c34fcc075361fcba99c27d5b13ef73ac3faefc255f4e6dd8 {}
- role shadow: role-v1 c532ddaaa3e4b72bca1859c11101ffaa933b5b164c941526f2c609736b7eaa0e {"1": [1875.92, 1875.92], "2": [810.35, 810.35], "3": [0.0, 0.0], "4": [83.38, 83.38], "5": [0.0, 0.0], "6": [0.0, 0.0]}
- lines: 6, sum a = 1965.35, sum b = 2134.05

| idx | a | b | median | p_ok | item | reason |
|---|---|---|---|---|---|---|
| 1 | 1209.40 | 1311.70 | 1382.14 | 0.96 | Air conditioning unit - living room (higher-output replaceme | Covered under 2.3.3 (>5m from hob). Per 7.1.9 & 7.1.10, capped at like-for-like 3.5 kW split unit replacement. calc: Standard 3.5 kW wall-mounted split AC set ~880 EUR net x 1.19 VAT [super arms=['g4_i', 'g4_b', 'lu_i', 'lu_b'] med=1382.1 sig=0.35 p_cov=0.96] |
| 2 | 674.73 | 720.83 | 752.18 | 0.951 | Installation 1 pcs | Covered under 7.1.9(c) & 7.1.10 for dismantling, installing, connecting, and commissioning a standard 3.5 kW replacement. calc: 6 h HVAC tech @ 70 EUR + 40 EUR call-out + 85 EUR consumables = 545 EUR net x 1.19 [super arms=['g4_i', 'g4_b', 'lu_i', 'lu_b'] med=752.2 sig=0.28 p_cov=0.95] |
| 3 | 0.00 | 0.00 | 0 | 0.0 | Decorative floor console (chosen for room appearance, not re | Excluded in entirety under 3.5(d), 7.1.8(a), and 7.1.10 as an element chosen for room appearance, not required. calc: Excluded under 7.1.10 / 3.5(d) = 0 EUR [super p_cov=0.00 -> 0] |
| 4 | 81.22 | 101.52 | 93.01 | 0.903 | Freight shipping 1 pcs | Covered under 7.1.9(e) and 7.1.12 at ordinary palletised freight rate for a standard 3.5 kW split AC unit. calc: 1 pallet ordinary Spedition delivery ~75 EUR net x 1.19 VAT [super arms=['g4_i', 'g4_b', 'lu_i', 'lu_b'] med=93.0 sig=0.35 p_cov=0.90] |
| 5 | 0.00 | 0.00 | 0 | 0.0 | Express delivery surcharge 1 flat rate | Excluded under 7.1.12: expedited/timed delivery surcharges beyond ordinary means are not indemnified. calc: Excluded under 7.1.12 = 0 EUR [super p_cov=0.00 -> 0] |
| 6 | 0.00 | 0.00 | 0 | 0.0 | Contractor administration fee 1 flat rate | Excluded under 7.1.8(b): administrative/processing fees levied in addition to itemised labour and materials are not covered. calc: Excluded under 7.1.8(b) = 0 EUR [super p_cov=0.00 -> 0] |

- **Result (game 42, public leaderboard):** alpha net **+3,056.09 EUR** (income **17,082.85 EUR**, costs **14,026.76 EUR**). Cumulative alpha net **8,500.18 EUR**, rank **7** after 42 completed games. The final 6-line submission received all Gemini and primary arms; it used the pre-V2.1 settings because the restart occurred after this game had submitted. [Alpha’s receipts](https://c2f.public.quantco.cloud/leaderboard/api/transactions?game_id=42&team=alpha)

## Game 43 repair shadow replay

The paired Sol replay on the released case moved technician charge/limit from €136.22/€166.37 to €415.03/€508.99 and helper from €0/€0 to €127.04/€253.23. The new sensor and valve stayed at zero. Against the actual game 43 quotes, the compatible net gain was €6,695–€10,216 across both roles. The actual net loss was about €16,167. This was an offline replay; no new game was submitted. The frozen comparison also covers games 21, 39 and 40. [Results and source data](research/standard-repair/README.md)

## Game 44 shadow review

Live net −€6,419.49 on 22 lines. The first technician's limit rejected seven fair bills. The second technician's identical €474.04 charge exceeded the fair threshold. The unchanged Sol repair shadow's insurer delta spanned −€1,314.52 to +€2,120.73. A retrospective GPT-5.6 Luna classifier retained the control limit on the repeated technician row, with a €1,880.58 insurer saving against its matched Luna control. Game 44 informed this rule. [Frozen replays and per-line evidence](research/standard-repair/README.md#game-44-and-structured-classification)

## Games 96–98 insurer audit replay

One GPT-6 Luna evidence-audit draw per case produced no limit changes on the first pass. Game 98 line 3 combined a scheduled watch and cash. The submitted limit was €5,891.64 and a rejected €18,350 bill was fair. No new game submissions were made.
