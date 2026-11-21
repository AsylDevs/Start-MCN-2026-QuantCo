# Price anchors for line pricing (research + design, not deployed)

Status: research and design only, 2026-11-21. Nothing here is wired into the live bot.
Inputs: `GAME_LOG.md`, `CALIBRATION.md`, `c2f.py` PROMPT on `origin/navneet-pipeline`. All t bounds are from alpha's own transactions (team fair-play rule); figures first taken from `anchors.py` (all-team data) were replaced with own-data bounds.

## 0. What the misses say

| pattern | lines | direction |
|---|---|---|
| Handyman/trade work priced at a "full-service" level | shelf refinish t<188 (med 250), vehicle costs t<56 (71), bike recovery t<187 (220), frost fitting + thermography t<778 (950), game 8 x4 | model 1.3-2x too high |
| Sub-limited / halved payouts | surge electronics t<2,215 (med 2,500) | cap logic not price |
| Laptop repairs with a price story in the description | t>=808, >=342, >=1,166, >=744 (med 700, 320, 1,200, 700) | model 5-15% low |
| Flat "labour and sundries" | t>=129 (med 50) | model >2.5x low |

Two separate fixes follow. Small trade jobs need a lower price level, built from real hourly rates x plausible hours plus one travel flat. Ancillary flat lines need a floor tied to the main work. The prompt's current "15-40% of main work" rule fits labour/sundries (g4l3 was >= 35%). It over-prices pure travel lines: vehicle costs g3l6 was < 11% of the main work, and a single Anfahrt flat is EUR 30-60 gross.

**The game's t versus the market.** The trade lines with known t land at the low-to-typical end of the market ranges below. Shelf refinish t < 188 against a market range of 100-300. Vehicle costs t < 56 against an Anfahrt range of 24-48. Bike lock cut + recovery t < 187 against a locksmith bike-lock range of 50-100. Fitting + thermography t < 778 against roughly 200-800 plus 200-600. Branded-device lines land at or above the independent-shop high end: MacBook-class display t >= 808 against 420-750 independent and ~800 at Apple. Practical rule: price trade work at "typical market minus a claims-check haircut", price devices at OEM / authorised-repair level when the description signals a premium device or an expensive repair.

## 1. Reference prices, Germany 2025-2026 (gross EUR incl. 19% VAT)

Net source figures were converted with x1.19. "VAT n/s" means the source did not say whether its figures include VAT; consumer pages usually do, so those figures are shown as given. [U] = seen only in a search snippet or user report; [D] = derived from rates on pages we read. Source keys are listed in 1.3.

### 1.1 Table

| item | low | typical | high | src | claims-check note |
|---|---|---|---|---|---|
| SHK (Sanitär) hourly, Geselle/Meister | 72 | 83-100 | 119 | PA, CI, SF | rates above regional average get cut |
| Elektro hourly | 69 | 82-95 | 113 | PA, CI | |
| Maler hourly | 65 | 77 | 89 | PA, CI | |
| Fliesenleger hourly (tiling usually per m2, 50-80 laying) | 71 | 86 | 101 | CI, CB | |
| Glaser hourly | 54 | 71 | 89 | TL, PA | emergency glazing ~2x rate + travel |
| Schreiner/Tischler hourly | 72 | 78-92 | 107 | PA, CI | |
| Bike workshop hourly; AW = 6 min at 7.90-8.90 | 60 | 85 | 120 | BM, KR | checked against AW lists |
| Anfahrt flat, in town | 24 | 36 | 48 | CI, SF | one per visit; flat OR km+time, never both |
| Anfahrt flat, 10-25 km / out of town | 36 | 60-77 | 95 | SF, CI | ADAC: >=150 for travel alone is a red flag |
| Per-km travel | 0.36/km + 24 base | 0.50-0.80/km | 1.50/km | TL, SN, ADAC | only km actually driven |
| Night / Sat / Sun-holiday surcharge (on labour only) | +25% | +50% | +100-150% | CI, SF | not on travel or material |
| Emergency flat (SHK) | | 106 | | SF | |
| Kleinmaterial flat per job | 10 | 12 | ~5-10% of labour [U] | SF, AAM | often cut or struck as unproven |
| Material markup on purchase price | 10% | 15-25% | 30% | CI | flagged by checkers |
| Leckortung standard indoor (2-4 h, acoustic/thermal/pressure) | 200 | 400 | 600 (hard: 2,000) | GX, CI, SA | paid only if the cause is insured |
| Leckortung with tracer gas | 350 | 550 | 800 | GX | |
| Leckortung flat incl. travel, up to 3 h | 464 | 464 | 470 | MJ [U] | 390 net |
| Burst fitting / pipe section, accessible | 200 | 450 | 800 | CI, ADAC | |
| Pipe repair in wall incl. open + close | 500 | 1,200 | 2,000 | CI | spot repair only, no upgrade |
| Open + close wall, plaster, retile ~1 m2 | 300 | 500 | 800 | [D] | two visits, minimum hours dominate |
| Drying, per device-day all-in | 30 | 45 | 60 | GX | duration and power are the top disputes |
| Drying total, one room/bathroom | 400 | 900 | 1,700 | GX, HJ | 14-30 days normal; needs logs |
| Disposal, small flat on trade invoice | 20 | 40 | 60 | [D] | Big Bag 1 m3 60-200 (SA) |
| Window pane replacement ~1 m2 double glazed | 175 | 300 | 600 | TL | small single pane 65-130 |
| Cabinet/furniture glass pane | 60 | 120 | 250 | [D] | |
| Furniture/shelf scratch repair or refinish | 100 | 200 | 300 | bau.de [U] | |
| Dented door frame (Türzarge) repair, 1.5-3 h | 120 | 200 | 350 | [D] | |
| Fault finding visit (1-2 h + travel) | 120 | 200 | 300 | [D] | often excluded when no insured damage found |
| Expert (Gutachter) hourly; JVEG court rate 114-136 | 70 | 120-136 | 200 | JV, CB | own expert fees usually not reimbursed |
| Laptop display labour (independent) | 79 | 79-109 | 109 + part | IPC | |
| Generic 15.6" laptop display all-in | 130 | 180 | 250 | IPC, LF | |
| MacBook Air display, independent | 379 | 420-470 | 749 | LF, SD, KP | |
| MacBook Pro 14/16 display, independent | 619 | 740 | 1,150 | LF, SD, KP | Apple OOW ~600->1,100 [U] |
| Laptop bottom case / housing swap | 59 + part | 129-149 | 189 | IPC, LF | |
| Laptop diagnosis / quote fee | 0 | 49 | 49 | IPC, LF | credited if repaired; quote free by default |
| iPhone 15-17 display at Apple | 339 | 405 | 489 | IT | indep. 159-349 [U] |
| TV power supply / mainboard repair | 125 | 150 | 600+ | HJ [2022] | panel damage ~ new TV |
| 55" TV new (replacement value) | 369 | 450-470 | ~1,000 OLED | NW | new value cap; repair if cheaper |
| TV technician call-out / quote | 40-45 | 45-100/h | 100 | HJ | |
| Bike brake adjust / pads / bleed (labour, per brake) | 8 | 15-33 | 50 | KR, NI, BP | parts: pads 15-30, disc 20-50 |
| Bike frame swap labour (3-5 h) | 240 | 300 | 425 + frame | [D] | replace at current value if repair > value |
| Bike lock cut at workshop / mobile | 19 | 30 | 54 | BP, NI | |
| Locksmith bike-lock opening incl. travel | 50 | 60-80 | 100 | FS | |
| Locksmith door opening day / night | 80 / 150 | 100 / 180 | 150 / 250 | VZHH, ADAC | VZ figures used to trim bills |

### 1.2 How claim checkers cut (relevance to t)

- **Travel**: one Anfahrt per visit; flat fee or km+time, never both; travel time not also in labour hours; multi-customer tours split (SN, ERGO [U]). Matches g3l6 (vehicle costs t < 56).
- **Hours and rates**: rates "substantially above the usual comparable rate" are cut to the regional average; unproven items struck (LG München I 23 O 18729/19, 2026, cut a protection invoice 900 -> 238; RB). Spot repair only, no "Sowieso-Kosten" (work needed anyway).
- **Small materials**: Kleinmaterial flats are "regularly reduced or struck as unproven" (AAM); motor benchmark 2% of parts (IWW).
- **Leak detection / drying**: paid only when the cause is insured and the measure was necessary; drying needs moisture logs and a meter; duration is the main dispute (GX, ADAC; VdS 3150 [U]).
- **Devices (Hausrat VHB 2022, GDV)**: repair cost capped at new value (A 17.1.2); VAT only if actually paid (A 17.2). Surge from lightning is a standard peril with no model sub-limit; tariff caps vary. In this game the case's own policy text decides.
- **Prüfdienstleister**: ControlExpert's published products are motor/glass/mobile, not property; Verisk Property handles building/contents claims but publishes no cutting rules. No public "Kleinmaterial max x%" or "one Anfahrt" rule from them was found.

### 1.3 Sources

PA Preisatlas Handwerk 2024 (Taifun/OneQrew): https://taifun-software.de/app/uploads/2025/10/Preisatlas_2024_TAIFUN-komprimiert.pdf ; 2026: https://oneqrew.com/en/news/preisatlas-handwerk-2026/
CI clean-invoice: https://www.clean-invoice.com/wissen/allgemein/handwerker-kosten-tabelle , .../handwerker-notdienst-kosten , .../rohrbruch-kosten , .../wasserschaden-kosten
SF SHK firm price sheet 02/2024: https://www.sanitaerfuchs.de/media/files/IhreHandwerksrechnungKurzErklaert_Stand_02_2024.pdf
TL trustlocal Glaser: https://trustlocal.de/kosten/glaser-kosten/ | CB commerzbank.de Fliesenleger / Baugutachter guides | AH https://www.aroundhome.de/fliesenlegen/preise-kosten
SN sanier.de: https://www.sanier.de/handwerker/handwerker-und-fahrtkosten , https://www.sanier.de/feuchtigkeitsschaeden/leckortung-undichte-wasserleitung-finden , https://www.sanier.de/entsorgung/bauschutt-entsorgen-kosten-container-und-deponie (SA)
ADAC: https://www.adac.de/der-adac/ueber-uns-se/zuhause/elektriker-notdienst-kosten/ , https://www.adac.de/rund-ums-haus/wohnen/haushalt/wasserrohrbruch , https://www.adac.de/der-adac/ueber-uns-se/zuhause/schluesseldienst-kosten/
GX greenox: https://greenox-group.de/leckortung-wasserschaden , https://greenox-group.de/bautrockner-bautrocknung | MJ meister-job.de/was-kosten-leckortung-rohrbruch [U] | HJ hausjournal.net (wasserschaden-trocknung-kosten, fernseher-reparieren-kosten)
JV JVEG Anlage 1: https://www.gesetze-im-internet.de/jveg/anlage_1.html | RB https://risk-bot.de/leitungswasserschaden-versicherung-kuerzt-rechnung/ (commercial, unsourced)
AAM https://qualitaet-ist-mehrwert.de/werkstatt-unterstuetzung/wissenswertes/stundenverrechnungssatz/kleinmaterialpauschale/ | IWW https://www.iww.de/ue/schadenregulierung/reparaturkosten-ag-muenchen-erklaert-die-bestandteile-der-kleinteilepauschale-f123160
ERGO https://www.ergo.de/de/rechtsportal/wohneigentum/handwerkerrechnung-pruefen [U] | ControlExpert https://controlexpert.com/de-en/products | Verisk https://www.verisk.com/de-de/produkte/belegpruefung/
IPC https://www.ipc-computer.de/content/notebook-reparatur-kosten | LF https://letsfixit.de/laptop-reparatur/ | SD https://sadaghian.com/blog/macbook-reparatur-kosten/ | KP https://www.kaputt.de/notebook/reparatur/apple-bildschirm
IT https://www.iphone-ticker.de/iphone-2025-apples-reparaturpreise-bleiben-weitgehend-stabil-264112/ | NW https://www.netzwelt.de/vergleich/55-zoll-fernseher-500-euro-test.html | GDV https://www.dieversicherer.de/versicherer/haus-garten/news/blitzeinschlag-so-sind-sie-richtig-versichert-750
BM https://www.bike-magazin.de/werkstatt/werkzeug/leitfaden-zur-fahrrad-reparatur-was-darf-ein-service-kosten/ | KR https://fahrrad-kraus.de/pages/werkstatt-preisliste | NI https://nico-fahrradwerkstatt.de/preise/ | BP https://bikepick.de/preise/ | FS https://fahrradstation.de/fahrradschloss-notoeffnung/
VZHH https://www.vzhh.de/themen/einkauf-reise-freizeit/schluesseldienst/ausgesperrt-abgezockt-vom-schluesseldienst

Gaps: no Handwerkskammer/ZVSHK/Destatis rate table, no Apple MacBook price list (Apple shows prices only in an interactive tool), no published Türzarge, 1 m2 wall, or disposal-flat price ([D] rows).

## 2. Past-lines memory

### 2.1 Data

`docs/research/past_lines.json` holds one record per past invoice line with `text`, `type`, `role` (main / ancillary / zero), bounds `t_lo <= t < t_hi`, the `policy` mechanics that shaped t, description anchors in `case`, and `our_median`. Seed: games 1-7 (19 lines) plus 4 game-8 placeholders (`todo: true`, item text missing from every branch; fill from the leaderboard).

Upkeep: after each game, take the bounds from `calibrate.py` (alpha's own transactions only; team rule: no cross-team data in the repo) together with the item text from `GAME_LOG.md`. Write `type` with the same keyword classifier used at retrieval time. Keep the file under ~200 lines; beyond that, keep the 5 newest per type.

### 2.2 Retrieval (keyword, no network)

At ~25-200 records an embedding model adds a network call and a failure mode for no gain. Use a typed keyword match.

1. **Type classifier** (regex on lowercased text, first hit wins, both German and English):
   `travel_callout`: vehicle cost, travel, call-out, callout, anfahrt, fahrtkosten, fahrzeug | `labour_sundries`: labour and sundries, sundries, kleinmaterial, consumables, flat rate | `diagnostics`: diagnos, inspection, fault finding, fehlersuche, report, gutachten | `plumbing_leak`: leak, burst, fitting, pipe, frost, thermal, tracer, leckort, rohr | `drying`: dry, trocknung, dehumid | `laptop_display`: laptop + (screen|display) | `laptop_housing`: laptop/notebook + (housing|shell|corner) | `phone_screen` | `electronics_surge`: surge, overvoltage, tv, speaker | `bike_repair`: bicycle/bike + (frame|brake|wheel) | `locksmith_recovery`: locksmith, lock, recover | `glazing`: glass, pane, glazing | `carpentry_repair`: wood, shelf, door frame, refinish, cabinet | `painting_plaster`: plaster, paint, facade, tiling | `disposal`: dispos, entsorg, skip | `other`.
2. **Score** for a new line L against record R (R.role != zero, R has text and at least one bound):
   `score = 0.6 * [type(L) == type(R)] + 0.4 * jaccard(tokens(L), tokens(R))`, where tokens are lowercased words of length >= 3 minus stop words, with a synonym map folding German/English pairs (anfahrt->travel, leckortung->leak, scheibe->pane, rahmen->frame).
3. **Select** the top 2 records with `score >= 0.45` (a type match plus some word overlap). At most 3 anchors per invoice in total, at most 1 per record. Exclude records from the same game id (needed for backtests, harmless live).
4. If no record clears the threshold, inject nothing for that line. A wrong anchor costs more than no anchor.

Ancillary lines (`travel_callout`, `labour_sundries`, `diagnostics`) also get a ratio note computed from the record's main lines: "in g4 the labour line was >= 35% of the main work; in g3 the travel line was < 11%".

Upgrade path: if the file grows past ~300 lines or types collide, embed `text` once with `text-embedding-3-small` at refresh time (stored in the JSON) and swap the Jaccard term for cosine similarity. Retrieval stays local at play time.

### 2.3 Prompt block (appended to the user message after the invoice)

Format, at most ~12 lines and ~900 characters. Each anchor names the invoice line it belongs to:

```
## SIMILAR PAST LINES (true fair value bounds from earlier games; gross, whole line)
Line 2 "Repair theft damage to bicycle (frame and brakes)":
  - past "Repair theft damage to bicycle (frame and brakes), 2 pcs": t was 228-253 (we said 270). That case: shared EUR 500 mobility sub-limit.
Line 3 "Labour and sundries":
  - past "Labour and sundries, flat rate": t >= 129 (we said 50); about >= 35% of that invoice's main work.
How to use: these show the price LEVEL this game's experts accept for comparable work. Transfer it only after
adjusting for differences in quantity, scope, device or policy (sub-limits, halving, caps apply per case).
"t < X" means the true value was below X; "t >= X" means at least X. If the past item differs in scope, ignore it.
```

### 2.4 Keeping it from over-anchoring

- **Bounds, not point values.** Most records have one bound; showing "t < 188" invites a price under 188 for that work, not a copy of 188.
- **Similarity gate** (score >= 0.45) and per-line labelling, so a laptop anchor cannot leak onto a travel line.
- **Policy context shown with every anchor** (sub-limit, halving), so the model can see when a low t came from a cap and not from the price level. Zero-coverage lines are never price anchors.
- **Scope cues**: print quantities ("2 pcs", "3 pcs") and the case's description anchors; the model is told to scale by quantity.
- **Measure before trusting**: A/B in `backtest.py` on games 1-8 with the anchor block built only from other games (leave-one-game-out). Ship only if overshoots fall without the laptop lines dropping below their lower bounds. Track the anchored-line log-error separately in `calibrate.py`.
- **Optional code-side guard** (stronger than prompt text): when an anchor with the same type, score >= 0.7 and similar quantity has `t_hi`, treat `t_hi` as a soft cap: `median = min(median, 1.1 * t_hi)`, and widen p10/p90 by one sigma-floor step. Use `t_lo` the same way as a floor for `b` only. This touches pricing math, so it needs a backtest first.

Relation to `origin/price-anchors`: that branch appends all past lines (up to 40) unfiltered. The design here keeps its leaderboard bound extraction and replaces `prompt_block()` with per-line top-2 retrieval plus the usage instructions above. Dumping 40 unrelated anchors dilutes attention and lets laptop levels bleed into trade lines.

## 3. Draft reference-price block for PROMPT (35 lines)

Proposed to replace the current one-line "Use German market prices" sentence and the 15-40% ancillary rule. Not deployed; A/B in `backtest.py` first.

```
REFERENCE PRICE LEVELS (Germany 2025-26, gross incl. VAT; guidance, not a price list).
The expert's fair value is what a claims checker would let through: typical market level, not
the high end. Build each trade line as hours x rate + materials + at most one travel flat; then
sanity-check against the ranges below. Scale by quantity and scope stated on the invoice.
Policy mechanics (sub-limits, halving, caps, exclusions) are applied after this, per the case.
Hourly rates (Geselle-Meister): plumber 72-100, electrician 70-95, painter 65-80, tiler 70-90,
  glazier 55-75, joiner 72-92, bike workshop 70-85. Checkers cut rates above ~90 and padded hours.
Travel / vehicle costs: one flat per visit, 25-45 in town, 60-80 out of town. A line named only
  "vehicle costs", "travel" or "call-out" is a single flat, usually 30-50, not a % of the job.
Surcharges: night/weekend +25-100% on labour only, never on travel or material.
Small materials / sundries flat: 10-30 alone. A combined "labour and sundries" flat line is real
  labour: price it as the extra hours it plausibly covers (often 1-2 h, 100-200), roughly
  25-40% of the covered main work.
Diagnostics / fault finding: 50-120 for a device check, 120-250 for an on-site trade visit;
  zero if the policy excludes diagnostics or no insured damage is found.
Leak detection: 200-450 standard indoor, up to ~600 with tracer gas or thermography.
Burst fitting / short pipe section, accessible: 200-450. In a wall incl. open/close: 500-1,200.
  A combined "repair incl. leak location" line is usually 400-700 in total, not the sum of highs.
Drying: 30-45 per device-day; one room 400-900 total.
Small wall restoration (~1 m2 plaster + tiles): 300-500. Disposal flat: 20-40.
Glass: cabinet pane 60-150; window pane ~1 m2 double glazed 175-350; emergency glazing 150-250.
Carpentry: scratch/chip repair or refinish of one shelf/panel 100-200; dented door frame 150-300.
Bike: brake adjust/pads/bleed 15-50 each plus parts; frame swap 250-400 labour plus frame;
  cutting a seized lock 20-80; locksmith call-out to open a lock 60-100 incl. travel.
Locksmith door opening: ~100 day, ~180 night/weekend.
Laptops: generic display 130-250; MacBook display 400-750 independent, 600-1,100 at Apple;
  housing/bottom shell 130-350; diagnosis 0-50. If the description gives a purchase price or says
  repairs came to nearly the price paid, follow that anchor over these ranges (premium device).
Phones: display 160-350 independent, 340-490 at the manufacturer.
TV: power-supply/mainboard repair 125-300; a 55" mid-range TV new 400-700. Never above the
  equivalent new item.
When your estimate for small trade work exceeds the typical end above, check whether you priced
  the premium end or double-counted travel/time; the expert usually would not allow that.
```

Design notes on the block:
- Ranges, not points, and a "build from hours x rate" instruction, so the model reasons from components and treats the ranges as a sanity check.
- It targets the observed misses directly: travel flats (g3l6), labour-and-sundries (g4l3), combined leak lines (g7l1), small carpentry (g3l5), and lock cutting (g4l1). The laptop rule keeps the description-anchor override that already worked in games 5-6.
- About 2,000 characters (~500 tokens). With 3 samples per case it adds ~1.5k input tokens per game, which is negligible for latency.
- Risk: it may pull laptop/device lines down when the case implies an OEM repair. The explicit "follow the description anchor" sentence is the guard; check g2l1/g5l1/g6l1 stay above their lower bounds in the backtest.

## 4. Next steps (proposed, none done)

1. Fill the four game-8 records in `past_lines.json` (text, line index, t_lo) from alpha's own transactions via `calibrate.py` (no cross-team data).
2. Implement retrieval as `anchors.prompt_block(case)` on the `origin/price-anchors` branch: classifier + Jaccard + threshold.
3. Backtest three arms on games 1-8, leave-one-game-out: (a) current, (b) + section 3 block, (c) + block + retrieved anchors. Compare overshoot count, penalties, and log-error rms against the 0.37 baseline.
