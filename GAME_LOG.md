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
