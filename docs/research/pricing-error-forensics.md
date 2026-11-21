# Pricing error forensics: why alpha misprices covered lines (games 1-8)

Date: 2026-11-21, after game 8. Scope: price level on covered lines only (coverage calls were all right).
Code under test: `origin/navneet-pipeline` (`c2f.py`, gpt-5.6-luna, effort low, 3 samples, A_Q 0.30, B_Q 0.40).
Nothing was submitted and the live bot was not touched. About 95 LLM calls in total.

## Method

- Bounds on t come only from alpha's own transactions (`tx_1..8.json`). Our bill rejected and paid 1.5a means t >= a.
  Our bill rejected and paid 0 means t < a. A rival bill we rejected that paid 1.5x means t >= that bill.
- "Live" = what was actually submitted (GAME_LOG.md). Games 1 and 2 ran on older models (gpt-4o with a hand
  resubmit, then gpt-5.5), and the prompt changed after games 1 and 4, so live errors mix several pipelines.
- "Replay" = today's `c2f.py` pipeline re-run offline on the decrypted cases. It uses a small harness that calls
  `c2f.ask_llm` / `c2f.price_items` / `backtest.score` with prompt variants swapped in. It is cache-compatible
  with `backtest.py` (same signature).
- Overshoot = our a >= proven upper bound (the line pays 0 from every insurer that rejects). The task's
  median-based check (0.8 x median > hi) is also reported. Undershoot = median below the proven lower bound.

## Per-line table (17 priced lines)

Type: M = main repair, L = labour/sundries, T = travel/vehicle, D = diagnostics, R = recovery, X = disposal.
Ratio: `med/t >` for overshoots (how far above the upper bound at least), `t/med >=` for undershoots.

| Line | Invoice text (short) | Type | Live med / a | t bounds | Live error | Replay med (base / itemise r1, r2) |
|---|---|---|---|---|---|---|
| G1L1 | Surge-damaged electronics (speakers + TV), 2 pcs | M | 2500 / 2215 | < 2215 | over, med/t > 1.13 | 800 / 649, 1190 |
| G2L1 | Laptop screen crack repair | M | 700 / 622 | >= 808 | under, t/med >= 1.15 | 900 / 988, 898 |
| G2L2 | Lower-right corner and housing repair | M | 320 / 259 | >= 342 | under, t/med >= 1.07 | 370 / 375, 393 |
| G2L4 | Diagnostic inspection | D | 75 / 60 | >= 60 | ok | 125 / 116, 101 |
| G3L4 | Repair of dented solid-wood door frame | M | 416.5 / 329 | >= 329 | ok | 450 / 274, 280 |
| G3L5 | Repair + refinish of scratched shelf | M | 250 / 188 | < 188 | over, med/t > 1.33 | 240 / 184, 184 |
| G3L6 | Vehicle costs | T | 71.4 / 56 | < 56 | over, med/t > 1.27 | 75 / 48, 48 |
| G4L1 | Recover stolen bike incl. locksmith, 3 pcs | R | 220 / 187 | < 187 | over, med/t > 1.18 | 155 / 177, 168 |
| G4L2 | Repair theft damage (frame, brakes), 2 pcs | M | 270 / 228 | >= 228 | ok | 255 / 242, 263 |
| G4L3 | Labour and sundries, flat rate | L | 50 / 41 | >= 129 | under, t/med >= 2.59 | 70 / 87, 86 |
| G5L1 | Laptop damage payment (EUR 1,400 Mac) | M | 1200 / 892 | >= 1166 | ok (a only 0.76 t) | 1280 / 1250, 1318 |
| G6L1 | Laptop repair, one combined line | M | 700 / 457 | >= 744 | under, t/med >= 1.06 | 750 / 1050, 1122 |
| G7L1 | Frost-burst fitting repair incl. thermal imaging | M+D | 950 / 778 | < 778 | over, med/t > 1.22 | 850 / 452, 417 |
| G8L1 | Disposal of shed roof timber | X | n/l / 162 | < 162 | over | 180 / 77, 77 |
| G8L2 | Disposal of one broken glass pane | X | n/l / 53 | < 53 | over | 83 / 18, 18 |
| G8L3 | Disposal of green waste (branches, foliage) | X | n/l / 217 | < 217 | over | 240 / 95, 101 |
| G8L4 | Disposal of root ball (< 1 m3) | X | n/l / 175 | < 175 | over | 220 / 89, 77 |

n/l = game 8 medians are not in GAME_LOG on origin. In every game a was about 0.8 x median.
Live: 9 of 17 lines overshot t and 4 undershot. Lines with no upper bound (G2L4, G3L4, G4L2, G5L1) were at least fair.

Live money on the overshot lines (alpha issuer income minus reviewer cost, from tx files): G7L1 -2,838,
G8L1-4 -2,921, G3L5+L6 -957. Each of these lines earned income from only 1-3 accepting teams.

## Root causes

1. **No quantity or scope build-up, so small lines get a "typical invoice line" price.** The model gives every
   line a lump of about EUR 150-250 whatever its physical scope. Examples: disposal of one glass pane 83 (t < 53),
   a scratched-shelf refinish 240-250 (t < 188, rivals 104-157), disposal lines at 180/240/220 for one shared
   haul. The description of G8 says "hauled everything off in one run", yet the model priced each category as if
   it carried its own trip and handling. This is the largest pattern: 6 of the 9 live overshoots are small
   service, disposal or recovery lines.
2. **Combined lines priced as the sum of standalone jobs.** G7L1 ("fitting repair including thermal-imaging
   leak detection", one flat rate) was priced like a full leak-detection call-out plus a separate repair visit
   (live 950, replay 850). t < 778 and rival bills were 449-732. The itemised prompt prices it as one visit
   at 417-452.
3. **The padding rule in the prompt pushes ancillary lines up.** The rule reads "Ancillary lines ... typically
   15-40% of the covered main-work total, never a token amount". It was added after G4L3, but it inflates travel
   and disposal lines (G3L6 replay 75 vs t < 56, G8L2 83 vs t < 53). Removing it alone is worse, though: G4L3
   falls back to 35 (t >= 129) and the rms error rises to 0.49. The fix is to replace it with an hours x rate rule,
   not just to delete it.
4. **Shared sub-limits are split wrongly.** G4 has a EUR 500 cap shared rateably by recovery, repair and labour.
   The bounds (L1 < 187, L2 >= 228, L3 >= 129) sum to about 500, so the model had the right total but gave
   recovery too much (220, a "3 pcs" line priced as three recoveries) and labour too little (50).
5. **Device repairs are priced at independent-shop rates and description anchors are ignored.** Before the
   anchor rule (G2, gpt-5.5) the model missed "nearly what he paid" (about EUR 1,400), and G2L1+L2 came out
   at 1,020 vs t >= 1,150. The anchor rule fixes G2 and G5 in replay. G6 has no anchor and stays at 700-750
   (t >= 744) until the prompt asks for OEM/authorised-service part prices (then 1,050-1,120).
6. **Process and noise, not model logic.** The G1L1 overshoot came from a hand resubmit of gpt-4o's
   unhalved 2,500. Today's pipeline applies the 50% no-surge-protector rule, but its median swings from 649 to 1,190
   between runs. G7 was 950 live and 850 in replay. Run-to-run noise of 10-40% per line is as large as most of the
   prompt effects below.
7. Not found: VAT applied twice (for example G3L6 71.4 = 60 x 1.19 once), or misread quantities other than
   G4L1's "3 pcs".

By line type (live): main repairs split both ways (laptops under, joinery shelf and plumbing over). Every
ancillary type except labour overshot (travel, recovery, all 4 disposal lines). Labour/sundries undershot.
The rough rule: the model compresses toward a few hundred euros. Lines worth tens of euros get inflated,
and lines worth over EUR 700 come out low.

## Variants tested (replay of games 1-8, 17 priced lines, 3 samples each)

1. **baseline**: current origin prompt (games 1-6 from the existing backtest cache, 7-8 fresh).
2. **expand1.15** (free, post-processing): stretch each belief in log space around EUR 400,
   med' = 400 x (med/400)^1.15. This targets the compression pattern.
3. **nopad**: baseline prompt with the "15-40%, never a token" sentence deleted.
4. **itemise**: nopad plus a PRICING METHOD block (text below) and a `"calc"` field placed before the numbers.
   The block covers scope only for the named operation and quantity, a combined line as one visit, an explicit
   hours x rate + materials build-up, one call-out or haul per invoice, OEM prices for branded devices, labour
   lines as hours x rate, and rateable sub-limit scaling. Run twice (r1, r2) with the same prompt to measure noise.
5. Two small follow-ups: **itemise2** (no "1-3 h" hint, games 3/4/7/8) and **itemise3** (softer disposal wording,
   game 8 only).

| Variant | a >= hi (lines paid 0) | 0.8 med > hi | med < lo | rms log-err (bound-crossing) | proxy low / mid EUR | known-fair rejections pen |
|---|---|---|---|---|---|---|
| live (as submitted) | 9 | 9 | 4 | 0.37 (games 1-6) | n/a | n/a |
| baseline replay | 3 (G3L5, G3L6, G8L2) | 4 | 1 (G4L3) | 0.32 (n=8) | 38,048 / 54,255 | 1,149 |
| expand1.15 | 1 (G7L1) | 1 | 1 | 0.36 | 14,978 / 42,085 | 877 |
| nopad | 1 (G3L5) | 1 | 3 (G4L3, G5, G6 zeroed) | 0.49 | 19,799 / 39,617 | 3,728 |
| **itemise r1** | **0** | **0** | 2 (G3L4, G4L3) | 0.31 (n=2) | 23,657 / 45,301 | 1,015 |
| **itemise r2** | **0** | **0** | 2 (G3L4, G4L3) | 0.31 (n=2) | 35,395 / 54,501 | 156 |
| itemise2 (4 games) | 1 (G3L5) | 1 | 2 | 0.25 | n/a (subset) | - |
| itemise3 (G8 only) | 0, but a 0.84-0.94 x hi | 0 | 0 | 0.12 | n/a (subset) | - |

How to read the proxy (`backtest.score`): it credits a only when a <= a proven lower bound and counts the
rest as 50% "unknown". The bounds come from the prices we charged live, so any change in price level loses
proxy value. Raising a laptop price above the live a (G2L1, G6L1) turns "safe" into "unknown". Lowering an
overshot price below hi stays "unknown". The proxy therefore favours repeating the live prices and cannot
credit itemise's main gain. The overshoot and undershoot counts are the better signal here. The r1/r2 gap
(23.7k vs 35.4k low) is pure sampling noise on an unchanged prompt.

What itemise changes, line by line (stable across r1 and r2):
- It puts a below the proven bound on all 9 live-overshoot lines and fixes the 3 replay overshoots: G7L1
  850 -> 417-452, G8L1-4 roughly halved, G3L5 240 -> 184, G3L6 75 -> 48. G4L1 (168-177) is only just under 187,
  and if the team note "t < 120" is right, it still overshoots.
- G6 laptop 750 -> 1,050-1,120 (t >= 744), G2 and G5 about the same as baseline (anchors already worked).
- It costs on G3L4 (door frame 450 -> 274-280, t >= 329). This undershoot is safe, but a drops from 366 to
  about 236, which costs roughly 13 x 130 = 1,700 EUR of income on a line like this. G4L3 labour improves slightly (70 -> 86-87) but stays far below
  t >= 129.
- Risk: G8 disposal may now be too low (glass pane 18, while rivals billed 19-68 and t is only known to be < 53).
  Lower medians also lower b, so we would reject rival bills on such lines. For tiny lines that penalty is small
  in EUR, and the backtest cannot see it because no lower bound exists there. Softening the disposal wording
  (itemise3) brought the G8 prices back to 0.84-0.94 x the proven bound, which is almost certainly still above t,
  so the concrete gate-fee anchor is what does the work.
- Latency: one call took 14.7 s with itemise vs 13.6 s with the baseline (game 8), well inside the 60 s window.

Sample size: 17 lines, one or two replays per variant, and per-line noise of 10-40%. Only large effects are
visible. "0 vs 3 overshoots in two independent replays" is the only result I would call solid. The EUR proxy
differences are within noise.

## Recommendation (ranked)

1. **Deploy the itemise prompt** (no env-var change, keep A_Q 0.30, B_Q 0.40, luna low, 3 samples). It removes
   the overshoot failure mode, which is the expensive one: a line paid 0 by 8-10 insurers, plus b set too high
   on the same line. It also fixes the no-anchor laptop case. Before switching, run `backtest.py --save-deployed`
   on the current code, then `backtest.py` on the edited code. Expect "NOT worth switching" from its EUR proxy
   because of the bias above, and judge on the `overshoots` count instead.
2. **Then fix labour/sundries and mid-size joinery separately** (untested). Add one sentence: "labour and
   sundries supporting a multi-line repair is typically 1.5-3 h of a skilled trade". Watch G3L4-type lines
   (multi-step timber repair). This is lower priority because both misses are undershoots, which are safe.
3. **Optional b guard for small lines** (untested): for lines with median < EUR 100, set b to at least 1.3 x a
   so that a too-low itemised median does not trigger wrongful-rejection penalties against rivals who price
   near t.
4. Do not deploy: expand1.15 (moves G7L1 into overshoot; a global stretch cannot tell which lines are
   compressed), nopad alone (labour collapses, one laptop line zeroed, rms 0.49). A stronger model or effort
   medium was not tested here (budget). Earlier, Sonnet 5.5 was worse (DECISIONS.md).

### Code diff for `c2f.py` (origin/navneet-pipeline)

Delete this sentence from `PROMPT`:

```
Ancillary lines (labour, sundries, consumables, call-out, vehicle/travel, diagnostics) must be priced relative to the covered repair lines on the same invoice: typically 15-40% of the covered main-work total, never a token amount; only the policy rules (e.g. one attendance when covered work was done) can zero or cap them.
```

Insert this block directly before `Respond with JSON only:`:

```
PRICING METHOD (apply to every covered line before you give numbers):
1. Scope: price only the operation and material the line names, for the quantity on the invoice ('pcs' = units of that line, 'flat rate' = one job). Do not add work the line does not name. A line naming two operations (e.g. a repair including leak detection) is one visit by one tradesperson: price the combined job, not two standalone jobs each with its own call-out.
2. Build-up: write it in "calc" BEFORE the numbers: quantity x unit rate, or labour hours x hourly rate + materials, net, then x 1.19. German reference (net): skilled trade labour 55-75 EUR/h; small domestic repairs take 1-3 h; one attendance/vehicle/call-out charge is a flat 30-50 EUR. Disposal is charged by volume or weight at recycling-yard gate fees (tens of EUR per m3 of timber or green waste; a single glass pane costs a few euros to deposit).
3. Shared costs (travel, haulage, call-out, set-up) are charged once per invoice; when several lines come from one visit or one haul, do not load each line with them.
4. Branded devices (laptops, phones, TVs): price manufacturer or authorised-service parts and labour (genuine display assemblies and housings for premium laptops cost several hundred EUR each); a repair can approach, but not exceed, the replacement value of an equivalent device.
5. Labour/sundries lines that support covered work on the same invoice are real work: price them as hours x rate, not as a token.
6. A sub-limit shared by several lines: if their fair totals together exceed it, scale all of them down by the same factor (rateably); do not cut one line and keep the others whole.
```

And in the JSON schema line change `"p_ok":0.0,"p10":0.0,` to `"p_ok":0.0,"calc":"<build-up, <=25 words>","p10":0.0,`.
`aggregate()` ignores the extra field. The `calc` text is useful in GAME_LOG reasons, so consider appending it
to `reason` in `aggregate`.

## Caveats

- Bounds use alpha's own transactions only. Notes in GAME_LOG suggest tighter bounds for some lines (e.g. G4L1
  < 120), which I did not use.
- The overshoot lines have only an upper bound, so a lower price there cannot be proven fair from our data.
  Rival bills on those lines (G7L1 449-732, G8L1 68-181) suggest that itemise's G7 and G8 prices are at or below
  the field. On every line where it can be checked, the field priced below t.
- The point-4 laptop wording and the disposal rates are tuned with knowledge of games 2/5/6/8. They are generic
  market facts, but they were written after seeing the errors, so treat the G6 and G8 gains as in-sample.
- Game 8's key is not in KEYS.md on origin, and game 8 has no auto-entry in origin's GAME_LOG, so `backtest.py`
  on origin currently covers games 1-7 at most.
- Reproduction (temporary scratch): harness `tools/bt.py`, variants `tools/variants.py`, and the LLM cache
  `llm_cache_research.json` (same key format as `backtest/llm_cache.json`, so it can be merged to make the
  backtest free) under
  `/private/tmp/claude-501/-Users-vasiliyklyosov--superset-worktrees-start-league-mcn-11-26-take-repo-task-previous-982240b2/145a432f-50b5-4998-9443-dfd4db7beae4/scratchpad/`.
