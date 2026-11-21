# Policy engine rules for Claim to Fame (team alpha)

Research only. No API, leaderboard or secret access. Legend: **[V]** verified in a fetched source, **[S]** stated by a (weak, commercial) web source, **[I]** our inference. Case policies are synthetic (game 1 cited "2.3.3", "7.1.8(d)", not GDV numbering), so GDV norms are priors, not substitutes for parsing the policy text in front of us.

## 1. Policy parsing rules

### 1.1 What German model terms say
Sources: GDV VGB 2022 Wohnflaechenmodell ([PDF](https://www.gdv.de/resource/blob/37090/78ea743a90b81b8a6339ca209229b16e/allgemeine-wohngebaeude-versicherungsbedingungen-vgb-2022-wohnflaechenmodell--data.pdf), text extracted locally), GDV VHB 2022 ([PDF](https://www.gdv.de/resource/blob/5922/ef7e81ad5123c48308285d4c51d4a13c/allgemeine-hausrat-versicherungsbedingungen-vhb-2022-versicherungssummenmodell--data.pdf), only search snippets read), [Verbraucherzentrale on Hausrat](https://www.verbraucherzentrale.de/wissen/geld-versicherungen/weitere-versicherungen/hausratversicherung-auf-den-wert-der-einrichtung-kommts-an-13889).

- **[V] Leitungswasser (VGB A 4.2):** water that escaped unintentionally from supply/drain pipes or hoses, connected fixtures' water-bearing parts, heating/AC systems, sprinkler systems, waterbeds/aquariums; also steam, heating fluids.
- **[V] Bruchschaeden (A 4.3):** pipe breaks (frost or other) on supply/heating/rain pipes inside the building are covered. **Fittings and sanitary items (basin, WC, taps, valves, hoses, radiators, boilers) are covered for frost breakage only (A 4.3.2).** So a line replacing a leaking tap/valve/boiler part is often t=0 unless the policy extends it, while the pipe section and the resulting wet damage are covered. Pipes below the slab are excluded unless agreed.
- **[V] Exclusions (A 4.5):** Plansch-/Reinigungswasser, Schwamm/Hausfaeulepilze, Grundwasser/Hochwasser/Rueckstau/Witterungsniederschlaege, Erdbeben, Erdsenkung, fire/lightning, sprinkler opening during construction or pressure tests, storm/hail.
- **[V] Kosten (A 11):** clean-up/demolition, Bewegungs- und Schutzkosten (moving/protecting other items), water/gas/oil loss, hotel costs, return-travel. Each is **limited to an agreed amount** (blank in the model text, so the case's policy value decides).
- **[V] Neuwertanteil (A 17.6):** only the Zeitwert is paid until restoration is secured within 3 years. **[V] VAT (A 17.7):** reimbursed only if actually incurred, not for input-tax-deductible policyholders. **[V] Selbstbeteiligung (A 17.8):** deducted from the compensation.
- **[V, search snippet] Hausrat:** normally Neuwert with an index-adjusted sum insured; Unterversicherung reduces the payout proportionally unless waived; valuables, cash and single items have Entschaedigungsgrenzen.
- **[S/I] Maintenance/wear/descaling:** standard wording excludes wear and tear, lack of maintenance, Kalk. I did not find the clause text; game 0 already shows a boiler descaling line judged excluded. Treat as t=0.

### 1.2 Per-line decision table
Evaluate rules top to bottom; the first hit sets the state, and every LLM "covered" claim must cite a clause or rule.

| # | Check | Typical text triggers | Effect on t |
|---|---|---|---|
| 1 | Peril covered? | burst pipe, Leitungswasser, Rohrbruch, Nässeschaden vs flood, Grundwasser, Rückstau, Pilz, Plansch | wrong peril: t=0 for all lines |
| 2 | Related to *this* damage? | location/room/appliance not in description; "annual", "service", "inspection", "upgrade", "new", "luxury" | unrelated: t=0 |
| 3 | Maintenance/wear/Kalk/cosmetic/upgrade | Wartung, Entkalkung, Verschleiss, Modernisierung, Schoenheitsreparatur | t=0 (or only the damage-caused share) |
| 4 | Defective item itself vs consequence | tap, valve, boiler part, appliance repair | t=0 unless policy extends or frost; consequences covered |
| 5 | Cost category | Leckortung, Oeffnen/Schliessen, Trocknung, Aufraeumen, Schutzkosten, Hotel | covered only if the policy lists the category; cap = category limit |
| 6 | Sub-limit (Entschaedigungsgrenze) | "up to EUR x", "je Versicherungsfall", valuables, electronics, glass | t = min(market price, limit); a sublimit is a **ceiling, not a price** |
| 7 | Valuation | Neuwert / Zeitwert / "Alter" / depreciation table | Zeitwert: t = Neuwert x (1 - age factor); Neuwert: full replacement |
| 8 | Unterversicherung | sum insured vs value | t x (sum insured / value) if no waiver; **ignore unless the case gives both numbers** |
| 9 | Deductible | Selbstbeteiligung EUR x | Per-case, not per-line; unknown whether the game nets it from t. Do **not** subtract (ask QuantCo). |
| 10 | VAT | "netto", "inkl. MwSt", VAT only if incurred | t is gross by game rules; do not add or strip VAT on unclear lines |

### 1.3 Representing P(t=0)
Keep three flags per line: covered, related, plausible-quantity, each with a probability and a clause citation. `P(t=0) = 1 - p_cov * p_rel`. Use **rules-derived priors** so the LLM cannot collapse everything: clear exclusion keyword hit gives p_ok <= 0.05; explicit clause plus matching peril/room gives p_ok >= 0.9 (game 1 floor logic already does this); the rest 0.3 to 0.7. Cap p_ok at 0.97 (even good lines have grader noise). Price conditional on t>0 separately (section 2), then mix.

## 2. Price benchmarks

All figures below are commercial guides: wide, regional, not statistics. Cache the table in the repo and use it as a **prior and sanity bound**, not truth.

Sources seen: [clean-invoice hourly rates 2026](https://www.clean-invoice.com/wissen/allgemein/handwerker-stundenlohn-kosten-2026), [hausjournal Handwerker-Stundensatz](https://hausjournal.net/handwerker-stundensatz), [DHZ Handwerkerstunde](https://www.deutsche-handwerks-zeitung.de/handwerkerstunde-was-kostet-ein-handwerker-146071/), [meister-job Leckortung](https://meister-job.de/was-kosten-leckortung-rohrbruch/), [hausjournal Wasserschaden-Trocknung](https://hausjournal.net/wasserschaden-trocknung-kosten), [hausjournal Bautrocknung](https://hausjournal.net/bautrocknung-kosten), [clean-invoice Wasserschaden](https://www.clean-invoice.com/wissen/allgemein/wasserschaden-kosten).

| Item (gross EUR, incl. 19% VAT) | Low | Typical | High | Evidence |
|---|---|---|---|---|
| Sanitaer/SHK hour | 60 | 85 | 100 | [S] 55-95, one source 71-101 |
| Elektriker hour | 60 | 75 | 95 | [S] 55-95 |
| Maler hour | 45 | 55 | 65 | [S] |
| Fliesenleger hour | 50 | 65 | 77 | [S]; often priced per m2 |
| Trockenbau hour | 50 | 65 | 80 | [I] interpolated, no source |
| Anfahrt flat | 15 | 35 | 50 | [S] 15-50, or 0.5-1 EUR/km |
| Min. call-out (first hour) | 80 | 100 | 120 | [S] electrician |
| Leckortung (call-out) | 250 | 460 | 1000 | [S] 200-600 typical, 300-1000, up to 2000 hard cases; 460-470 incl. 3 h |
| Bautrockner rental / day / unit | 6 | 15 | 20 | [S] 5-20 (private-grade) |
| Industrial drying / day / unit | 50 | 100 | 200 | [S] |
| Strom for drying / unit / day | 3 | 5 | 7 | [S] (600 W x 24 h x 0.40 = 5.76) |
| Estrich drying | 20 | 30 | 40 EUR/m2 | [S] |
| Estrich erneuern | 30 | 60 | 100 EUR/m2 | [S] sources disagree 30-60 vs 50-100 |
| Fliesen neu incl. Abdichtung | 60 | 90 | 120 EUR/m2 | [S] |
| Putz entfernen / neu | 10 / 25 | 15 / 32 | 20 / 40 EUR/m2 | [S] |
| Pipe repair (short section, copper, with fittings) | 120 | 250 | 500 | [I] ~1-3 h + material |
| Malerarbeiten Wand/Decke | 8 | 14 | 22 EUR/m2 | [I] |
| TV 55" / soundbar / laptop (replacement) | 400/150/600 | 700/300/1000 | 1500/600/2000 | [I] retail 2025-26 |
| Whole drying job (mid-size) | 500 | 1500 | 3000 | [S] 500-3000 |

**Cheap data sources (offline-cacheable):** Destatis construction price indices (free, for trend scaling), regional Handwerkskammer Stundenverrechnungssaetze, BKI Baukosten and Sirados (paid, not usable offline in a hackathon), Verbraucherzentrale advice pages, GDV Hausrat/Gebaeude price indices. None of these were fetched [I]. For the hackathon the pragmatic cache is the table above plus a per-category lognormal sigma (about 0.3 for hourly work, 0.4 for materials, 0.5 for electronics and drying, 0.6 for Leckortung).

**Unit-cost sanity rule:** The invoice has quantities but no prices, so the engine computes t = qty x unit_price_prior x gross-factor, with unit_price_prior from this table, then asks the LLM only for line-specific adjustments. Handwerker hours usually include small materials; separate "Material" lines are typically 15-40% of labour on a repair.

## 3. Fraud and inflation patterns

Because invoices carry no prices, **price inflation is invisible** to us; the game sets the price via a. What shows up in the text:

| Pattern | Text heuristic | Action |
|---|---|---|
| Quantity inflation | m2/hours/units vs damage description (e.g. 40 m2 tiling for a 1 m2 wall opening; 30 h for a 2 h pipe fix) | cap qty at a description-implied maximum; lower the quantile (or p_ok) |
| Unit confusion | m vs m2 vs m3, "pauschal" with qty 1 | price by stated unit; flag if qty implausible for unit |
| Duplicates | same description twice, "Anfahrt" per day, double drying | keep the first, t=0 for repeats unless the days differ |
| Unrelated work | room/appliance not in description, "upgrade", "Modernisierung" | t=0 |
| Bundling | "pauschal" lines mixing covered and uncovered (e.g. repair + descaling) | price the covered share, flag with high sigma |
| Per-day equipment | days x units beyond plausible drying duration (3-14 days) | cap days at 14 |
| VAT mistakes | net vs gross, 7% vs 19% | we always submit gross; apply x1.19 to net priors once |
| Sub-limit abuse | amount equals or exceeds limit | t = min(price prior, limit) with the limit as ceiling |

The main text-only check is **qty vs description consistency**. Photos matter for quantity (area, number of items); do not spend a vision call unless a photo exists.

## 4. Decision math

Notation: our charge a, limit b, secret t, cap c >= 4t (floor unknown), opponent limit b_o, q(a) = P(b_o >= a).

**Handyman side (our a).** Payoff is never negative:
- a <= t: a if accepted, 1.5a if rejected, so a(1.5 - 0.5q(a)).
- a > t: min(a,c) if accepted, 0 if rejected, so q(a) min(a,c).

E(a) = P(t>=a) a (1.5 - 0.5 q) + P(t<a) q min(a,c).

(a) **Opponents mostly default (b_o=0, q=0).** E = 1.5 a P(t>=a). Maximise a P(t>=a). For lognormal sigma, the argmax has z = ln(a/m)/sigma solving 1-Phi(z) = phi(z)/sigma. I computed: sigma 0.2 gives a*/m = 0.78 (quantile 0.10), sigma 0.3 gives 0.75 (quantile 0.17), sigma 0.5 gives 0.775 (quantile 0.30). This matches your 0.75-0.8 finding. **A fixed quantile is not scale-free**: the current A_Q=0.30 is right only at sigma 0.5; at sigma 0.2 it gives a = 0.90 m, above the optimum, so use argmax numerically (a grid over 200 points costs microseconds).

(b) **Opponents honest at t (b_o about t).** q(a) is close to 1 for a <= t and near 0.5 at a = t. Same argmax, slightly lower because the rejected branch pays 1.5. Nothing to exploit.

(c) **Some opponents accept overcharges (b_o > t).** Then q(a) > 0 for a > t and the fraud term q min(a,c) P(t<a) can dominate. In the limit q=1 everywhere, E increases up to a = c. Overcharging pays only to the extent the other teams' b exceeds t, and **we cannot observe q**. It is exploitative, not robust; one overcharge that gets rejected costs the whole fair payoff you gave up (compare a P(t>=a)).

**Free option on uncertain or uncovered lines [I, important].** Because the handyman payoff is >= 0, a = 0 is dominated for any line with p_ok > 0. Maximising a p_ok (1-F(a)) gives the same argmax a* regardless of p_ok. The current code sets a = 0 when the quantile of the mixture collapses (game 1 first run). Recommendation: for the **a** side, always price conditional on t>0 and submit a*, **unless** the line is a clear exclusion where charging would be an attempt to bill for unrelated work (see fair-play below). Even then the payoff of a on t=0 is min(a,c) with c at its absolute floor, so it is small. Compare with b, where the insurer side rightly collapses to 0 when P(fraud)>1/3.

**Insurer side (our b).** Accept costs P(fair) a + P(fraud) min(a,c); reject costs 1.5 P(fair) a. Reject iff P(fraud) min(a,c) > 0.5 P(fair) a, which for a <= c is P(fraud) > 1/3, i.e. **b = 1/3-quantile of t** (the code already does this). The cap changes only a >> t: accepting costs min(a,c) <= c but b is a threshold so anything above b is rejected anyway; no change. With a mixture including a point mass at 0 above 2/3 the rule gives b=0.

**Conditioning on opponents.** The marginal condition for b is independent of opponent density when density is positive; it depends on opponent a_o only through whether a_o correlates with t. If opponents are LLM-driven and their a_o cluster at 0.75-0.8 of their own median, you can raise b to just above that cluster at nearly no cost *if you believe t is above it*. If a_o are inflated, b stays at q33.

**Correlated errors.** All teams use similar LLMs, so a_o and our t_hat are correlated, and errors are shared across lines and rounds (sub-limit anchoring: one line at 1000/3000/5000). If everyone overestimates, everybody overcharges and nobody pays; if everybody underestimates, everybody wrongly rejects (1.5x). Both directions cost; shading a down by one sigma is cheap for a, while b is the riskier side. **Does anything beat simple quantile rules?** A numeric argmax beats a fixed quantile (above); a per-category bias factor (section 5) beats both once data exist. Opponent modelling is too weakly identified to try before ~5 rounds.

**Robust vs exploitative**

| Rule | Class |
|---|---|
| b = 1/3-quantile; a = argmax a P(t>=a); cap by sub-limit; never skip a round | robust |
| a > 0 for uncertain (p_ok 0.2-0.9) lines | robust (payoff >= 0) |
| a above t where we believe opponents' b are generous | exploitative, unobservable, avoid |
| a > 0 on clear exclusions (hoping others accept) | exploitative; **fair-play/honesty risk**. The rules do not forbid it, but it is "billing unrelated work" and the jury scores honesty. We recommend against it. |

## 5. Calibration without ground truth

Feedback available: our own per-round net payoff (leaderboard delta), others' totals (public, read-only; the brief says it is shown to participants), and the zero-sum identity (all nets sum to 0).

1. **Defaulter identity.** A team with a = b = 0 loses exactly 1.5 x sum over other teams j and lines of a_j (where a_j <= t), and pays nothing on fraud. Its round delta D therefore equals -1.5 S, with S = sum of fair charges across all other active teams. S / n_active estimates the **mean opponent fair charge**. For a single-line case, S/n_active is directly comparable to our own estimate of t: if S/n_active (mean over opponents who were at or below t) is far below our t_hat, we are overpricing, because overpricers drop out of S. Selection bias: only a <= t charges count, so S/n is a *lower* bound on the typical a, i.e. consistent with t >= it.
2. **Our own payoff** vs a counterfactual: with k defaulters out of N-1 opponents we receive at least 1.5 a k when a<=t. If net/(1.5 k a) is below 1 on single-line rounds, we are above t.
3. **Update rule:** per category c keep log-bias theta_c (init 0, prior sd 0.3). After a single-line (or dominated) round: observe r = S/(n_active * a_ours). Update theta_c <- theta_c + eta (ln r_clipped - theta_c), eta = 0.3, clip r to [0.5, 2]. Apply t_hat <- t_hat exp(theta_c); shrink sigma by 10% per consistent round, widen by 25% on a sign flip. Do not update on multi-line rounds (not identifiable) except for the dominant line.
4. **Out-of-sample check:** keep a one-line dry-run log of (a, b, t_hat) per round; the final writeup can cite those as evidence.

## 6. Cheap and stable LLM usage

- **Price then cap:** ask the LLM for the market price *ignoring* the sub-limit, then apply t = min(price, sub-limit) in code. This removes the anchoring that gave 1000/3000/5000. Tell the model explicitly to output the sub-limit only as `sublimit_eur`.
- **Rules first.** Keyword table (maintenance, descaling, upgrade, inspection, unrelated rooms) sets p_ok priors; the LLM only breaks ties on ambiguous lines. A deterministic fallback of the section 2 table applies when the API fails or time runs short.
- **Structured extraction call:** one call returns per line {category, qty, unit, covered_clause, related_reason, sublimit, unit_price_low/typ/high}. Code computes t = qty x unit price; the LLM never multiplies.
- **Samples:** 3 samples are fine; use *spread as sigma* (ln(p90/p10)/2.56) with a floor from the category sigma, and the **median** across samples, not the mean (game 1 samples 1000/3000/3000 should give 3000 with a wide sigma, not 2333).
- **Cache** by hash of (policy, line text, qty): reruns in the same minute return identical results. Run a cheap pre-parse of policy.txt the moment the zip decrypts.
- **Latency:** the current run takes 3-4 s, far inside 60 s. Set a 25 s hard timeout on every call and submit the fallback once, since later submissions overwrite earlier ones.
- **No token maxing:** one gpt-4o-sized call per case x3 parallel is defensible; do not add agent loops.

## 7. Ranked recommendations

| Rank | Change | Rationale / parameter |
|---|---|---|
| 1 | Price-then-cap-by-sub-limit in code | Removes the largest observed error source (game 1 line 1). `t = min(price, limit)`. |
| 2 | Replace fixed A_Q with numeric argmax of a P(t>=a) | At low sigma, A_Q=0.30 overshoots to 0.9 m. Grid search; expect a/m about 0.75-0.8. |
| 3 | Never set a = 0 for p_ok > 0.2; keep b = 0 only when P(fraud)>1/3 | Handyman payoff is non-negative, so a=0 forgoes 1.5a from defaulters. |
| 4 | Submit every round, fallback on timeout | Missing a round costs 1.5x on every fair charge. Hard 25 s timeout. |
| 5 | Median-of-samples with sigma from spread, floor sigma 0.3 | Robust to one bad sample. |
| 6 | Keyword/rules prior for exclusions (maintenance, descaling, fixtures not frost-damaged) | Cheap, stable P(t=0). |
| 7 | Quantity cap vs description (area, hours, days) | Main fraud check available without prices. |
| 8 | Cached price table (section 2) as prior/bounds; clamp LLM unit prices to [low/2, high x 1.5] | Kills outliers like 5000 for a TV. |
| 9 | Defaulter-based bias estimate (section 5) after 3+ single-line rounds | Only ground-truth-like signal; eta 0.3. |
| 10 | Shade a down by ~0.5 sigma if our category bias is unknown; keep b at q33 | Asymmetry: an overshoot on a loses the whole line, an undershoot loses only 5-20%. |

## Open questions for QuantCo staff
1. Is the deductible (Selbstbeteiligung) netted from t, per line or per case?
2. Is t gross including VAT even for policyholders entitled to input-tax deduction?
3. How large is the "absolute floor" of the cap c, and does it apply to t=0 lines?
4. Is t computed at Neuwert or Zeitwert when the policy says Zeitwert for electronics?
5. Are sub-limits per item, per category or per case, and do they cap t per line?
6. Are the case policies derived from GDV models (VGB/VHB) so that clause priors transfer?
7. Is a per-round payoff breakdown (not just total) visible to teams? Ties: is a = b accepted (as stated, a <= b)?
8. Will defaulting teams remain on the leaderboard, so their deltas stay visible?

## Fair-play notes
All research here uses public pages. Section 5 uses only leaderboard figures shown to participants; do not query the API beyond the normal submit flow, do not try to infer other teams' individual submissions, and do not coordinate with other teams. The "billing exclusions" option (section 4) is permitted by the rules but conflicts with the honesty criterion, so we recommend against it.
