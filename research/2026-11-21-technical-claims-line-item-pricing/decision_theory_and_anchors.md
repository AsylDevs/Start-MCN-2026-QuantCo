# Decision theory and reference-price anchors for charge a and acceptance limit b

Scope: choosing per-line charge `a` (issuer) and acceptance limit `b` (reviewer) when the fair gross price `t` is secret. Payoff table as given in the brief: issuer gets `a` if `a<=t` and accepted, `1.5a` if `a<=t` and rejected, `min(a,c)` (c >= 4t) if `a>t` and accepted, `0` if `a>t` and rejected. Reviewer pays the mirror image. The derivations and simulation numbers below come from my own calculations, which I ran in a scratch script (Python, 200k Monte Carlo draws, log-normal errors). They are marked as such and are not cited to outside sources.

## Q1. Optimal charge a given belief F over t and opponents' b

### Takeaway
Against reviewers who mostly catch overcharges, the issuer problem reduces to posted-price revenue maximisation, `max_a a*S(a)` with `S(a)=P(t>=a)`. Under a log-normal belief that is calibrated with width sigma between 0.15 and 0.5, the optimum is very stable in euros: about **0.75 to 0.80 times the unbiased median estimate**. In quantile terms it moves (q* = 0.07 to 0.30). When the belief is too wide or biased upward, a fixed quantile rule overshoots. "Fixed fraction of a debiased median" is the more robust rule, and the 0.30 quantile that produced the 594 EUR overcharge is too high unless sigma is about 0.5 or more and actually calibrated.

### Cited Findings
- Newsvendor: the optimal order is the critical-fractile quantile `q = c_u/(c_u+c_o)` of the demand distribution. For normal demand, `Q* = mu + sigma*Phi^-1(q)` (Arrow-Harris-Marschak 1951). — [Wikipedia: Newsvendor model](https://en.wikipedia.org/wiki/Newsvendor_model); [newsvendor solver page](https://mghnasiri.github.io/MathematicalModeling/applications/newsvendor-problem.html)
- Pinball (check/quantile) loss at tau equal to the critical ratio is proportional to expected newsvendor cost. In the worked example (C_u=40, C_o=10, tau=0.8), pinball × (C_u+C_o) = cost in dollars, and MAE is the tau=0.5 special case. — [Nixtla, "Stop forecasting the mean"](https://www.nixtla.io/blog/stop-forecasting-the-mean); [arXiv 1511.00028 (check loss)](https://arxiv.org/pdf/1511.00028)
- Scarf (1958) distribution-free newsvendor: when only the mean and variance are known, the worst case is a two-point distribution and the min-max order is `q = mu + (sigma/2)*(sqrt(r) - 1/sqrt(r))`, with r = the underage/overage cost ratio. For critical ratios in [0.05, 0.95], Scarf's quantity is very close to the normal-demand optimum. Later work shows bigger gaps under exponential (heavy-tailed) demand. — [arXiv 1806.05379](https://arxiv.org/pdf/1806.05379); [arXiv 2507.10735](https://arxiv.org/html/2507.10735v1)
- Under mean-variance ambiguity plus misspecification aversion, the optimal order quantity can *decrease* as variance increases, which reverses the result under ambiguity aversion alone. — [arXiv 2405.07008](https://www.arxiv.org/abs/2405.07008)
- Winner's curse: in common-value settings, "winning" is bad news and rational bidders shade. Signal structure affects outcomes through the dispersion of posterior valuations (Ganuza and Penalva 2010). Field data (eBay) show prices fall as information dispersion rises. — [Wikipedia: Winner's curse](https://en.wikipedia.org/wiki/Winner%27s_curse); [Wikipedia: Bid shading](https://en.wikipedia.org/wiki/Bid_shading); [SIEPR: Information dispersion and auction prices](https://siepr.stanford.edu/publications/working-paper/information-dispersion-and-auction-prices)

### Inferences
**Payoff function (own derivation).** With `S(a)=P(t>=a)` from our belief and `R_h(a)`, `R_o(a)` = the share of opponents who reject an honest or an over charge:

`pi(a) = a * [ S(a)*(1 + 0.5*R_h(a)) + (1 - S(a))*(1 - R_o(a)) ]` (cap `c>=4t` ignored, since it only matters for absurd charges)

- This is **not** a pure newsvendor or pinball problem. Undercharging loses linearly (t-a), but overcharging loses the whole line (a "cliff"), so the issuer faces a posted-price / monopoly-pricing problem, not a quantile-loss problem.
- **Oracle reviewers** (R_o=1, R_h=0): `pi = a*S(a)`. The FOC is `S(a) = a*f(a)`. For a log-normal belief (`log t ~ N(mu, s^2)`, a = e^(mu+s*z)) this becomes **inverse Mills ratio `phi(z)/(1-Phi(z)) = s`**. Solved numerically:

| belief width s (log-sd) | optimal quantile q* | a*/median | P(honest) |
|---|---|---|---|
| 0.15 | 0.07 | 0.80 | 0.93 |
| 0.25 | 0.13 | 0.76 | 0.87 |
| 0.35 | 0.20 | 0.75 | 0.80 |
| 0.50 | 0.30 | 0.77 | 0.70 |
| 0.75 | 0.47 | 0.94 | 0.53 |
| 1.00 | 0.62 | 1.35 | 0.38 |

  For a calibrated sigma up to 0.5, the euro target is about 0.75 to 0.80 × median whatever the width. The theory says to charge *more* in quantile terms when dispersion is very high (s >= 0.75). That holds only when the width is real. If wide beliefs come from LLM vagueness (miscalibration), following that rule produces exactly the large-line overcharge seen last game.
- **Simulation with realistic opponents (own).** Truth t=1. Opponents' belief has log-noise 0.3 and they set b at their 1/3 quantile; 11 opponents. Expected issuer payoff per opponent, in units of t, at quantile q of our belief:
  - Calibrated s=0.3: q=0.10: 0.695, **q=0.15: 0.708 (best)**, 0.20: 0.706, 0.30: 0.678, 0.40: 0.629, 0.50: 0.565
  - Calibrated s=0.5: best q=0.20 (0.557); q=0.30 gives 0.547
  - Belief too wide (stated 0.6, true error 0.3): best q=0.30 (0.708), which corresponds to a/median = e^(0.6*-0.52) ≈ 0.73, the same euro level as the calibrated optimum
  - Median biased +20%, s=0.3: **best q=0.05** (0.709); q=0.30 drops to 0.542 (-23%)
  - Sloppier opponents (noise 0.5, b at their median): optimum moves up only slightly (calibrated q=0.20, 0.743)
- **Robust rule (inference):** in every scenario the payoff-maximising charge sits at about **a ≈ 0.72 to 0.80 × true t** (equivalently ≈ 0.75 × a debiased median). Choosing a = k × debiased median with k ≈ 0.75 is less sensitive to width miscalibration than a fixed quantile. The payoff curve is flat on the low side (q 0.10 to 0.25 lose under 2%) and steep on the high side, so when unsure, err low.
- **When dispersion is high (inference):** do not push the quantile up. Either (a) shrink the belief toward an external anchor (Section 4) before taking k × median, or (b) cap a at the low end of the reference range for that item type. The Scarf / misspecification-aversion results support lowering the order (charge) when variance is ambiguous rather than trusting the tails.
- **Winner's-curse analogy:** an overcharge only pays when the opponent's b is also too high, which happens when the opponent shares our upward error. Errors are positively correlated across LLM-based teams, so this gives some protection. Last game shows the protection is weak: 8 of 11 rejected the 594 charge, and 3 × 594 = 1,782, against at least 11 × t for an honest charge at t.

### Gaps
- No empirical estimate of opponents' b distribution or of how correlated their errors are with ours. The simulation assumes independent log-normal noise of 0.3 to 0.5.
- The payoff for `a>t`, accepted, with `a>c` is not modelled (the cap rarely binds).

## Q2. Optimal acceptance limit b

### Takeaway
The reviewer accepts a charge `a` iff its expected cost of accepting (`a`) is no more than the expected cost of rejecting (`1.5a * P(t>=a)`), which gives **b* = F^-1(1/3)**: the 1/3 quantile of the belief, the same for all line sizes. The current 0.40 and 0.50 (for lines of 150 EUR or more) are too lenient, especially 0.50 on large lines. The cost curve is fairly flat between q 0.2 and 0.4, but it penalises upward-biased beliefs.

### Cited Findings
- The critical-fractile logic is the same one as in newsvendor: the threshold is a quantile set by the cost ratio. — [Wikipedia: Newsvendor model](https://en.wikipedia.org/wiki/Newsvendor_model)

### Inferences
- **Derivation (own):** accept means pay `a`. Reject means pay `1.5a` if `a<=t` and 0 otherwise, so the expected cost of rejecting is `1.5a*S(a)`. Accept iff `1 <= 1.5*S(a)`, which means `F(a) <= 1/3`. Because S is decreasing, this is a threshold rule with **b = F^-1(1/3) ≈ 0.333 quantile**. The size of the line does not enter, so a separate rule for lines of 150 EUR or more has no basis in the payoff table. General form: with penalty multiplier m, `b = F^-1(1 - 1/m)`.
- **Simulation (own),** expected reviewer cost / t:
  - Calibrated belief, issuers at their 0.30 quantile: flat. qb 0.30 to 0.333: 0.678; 0.40: 0.679; 0.50: 0.687
  - Calibrated belief, aggressive issuers (their q 0.5 to 0.7): best qb = 0.20; 0.50 costs 6 to 19% more than 0.20
  - Our median biased +20%: best qb = 0.20 in all issuer scenarios; qb 0.50 costs 6 to 37% more
  - Our belief too wide (0.6 vs 0.3): best qb = 0.25 to 0.40
- **Practical rule (inference):** apply b = 1/3 quantile to the *bias-corrected* belief (Section 3). If no correction is available, use 0.25 to 0.33. Use the issuer's charge as evidence too: when many teams' charges for the same line cluster well below our b, our belief is probably high.

### Gaps
- If the league ranks on relative rather than absolute score, the risk-neutral derivation may need adjustment. This was not researched.

## Q3. Bayesian updating of a global bias factor from revealed outcomes

### Takeaway
Every **rejection** reveals a binary bound on t at a known price. As issuer, a payout of `1.5a` means `a<=t` and a payout of 0 means `a>t`. As reviewer, a payment of `1.5a` after rejecting means `a<=t`, and 0 means `a>t`. Acceptances reveal almost nothing. These censored indicators feed a probit-likelihood update of a multiplicative bias `beta` on our medians.

### Cited Findings
- Quantile and check-loss estimation and empirical-Bayes shrinkage for quantile targets are standard tools. — [arXiv 1511.00028](https://arxiv.org/pdf/1511.00028); [arXiv 2302.08424 (data-driven newsvendor)](https://arxiv.org/pdf/2302.08424)

### Inferences
- **Model (own):** `log t_i = log m_i + beta + s_i*eps`, eps ~ N(0,1), where m_i is our belief median and s_i its log-width. For an observed price a_i with `r_i = log(a_i/m_i)`, the observation is `y_i = 1{a_i <= t_i}`:
  `P(y_i=1 | beta) = Phi((beta - r_i)/s_i)`.
  Prior `beta ~ N(0, 0.25^2)`. Evaluate the posterior on a grid from -1.5 to 1.5. Multiply every median by `e^E[beta]` and recompute a and b.
- **Worked numbers (own,** s=0.4, charges at our 0.30 quantile so r = -0.21):
  - One observed overcharge: E[beta] = -0.146, so medians × 0.86
  - Three overcharges on different lines: medians × 0.73
  - Three overcharges and three honest outcomes: medians × 0.88
- **Important:** the 8 rejections of the same 594 charge are **one** observation (a single fact, t < 594), not 8. Count each line once, not each opponent.
- Use one beta per category (craft labour vs. devices vs. equipment rental) if data allow, because error direction likely differs by category. Shrink the per-category betas toward the global one.
- An additional signal (inference): as reviewer we see all opponents' charges for the same line. If others use low quantiles, the cross-team median charge is a crowd lower-bound estimate of t, and it can be added as a Gaussian pseudo-observation on log t.

### Gaps
- How many rejection observations accumulate per game. This depends on the game logs (`GAME_LOG.md`), which this research did not analyse.

## Q4. German reference prices (2024 to 2026), for anchoring beliefs

### Takeaway
Craft labour costs about **56 to 65 EUR net per hour on average (≈ 67 to 78 EUR gross)** according to a 534-firm survey (Taifun/OneQrew Preisatlas 2024). Commercial guides give 50 to 100 EUR net by trade. Call-outs run 15 to 50 EUR locally, emergency surcharges 50 to 100% on labour, leak detection 200 to 600 EUR, dryer rental 6 to 40 EUR per day per device, and an iPhone display at Apple 255 to 489 EUR. Sources are mostly commercial guides; the Preisatlas is the only survey-based figure found.

### Cited Findings
**VAT**
- Standard rate 19% (§12 Abs. 1 UStG). Gross = net × 1.19. — [UStG §12](https://www.gesetze-im-internet.de/ustg_1980/__12.html)

**Hourly rates (Stundenverrechnungssatz, net)**
- Taifun/OneQrew Preisatlas Handwerk 2024: survey of 534 firms, run 27 Nov to 13 Dec 2023, net of VAT. National average **journeyman (Geselle) 56.03 EUR, master/technician 65.14 EUR**. Bundesland averages for masters range from about 52.70 (Mecklenburg-Vorpommern) to 74.95 (Bremen, taken from the previous survey). Hamburg is 73.13, Bayern 68.00, NRW 69.50, BW 70.69. — [Preisatlas Handwerk 2024 (PDF)](https://taifun-software.de/app/uploads/2025/10/Preisatlas_2024_TAIFUN-komprimiert.pdf)
- Same source, by trade (journeyman / master, net → gross ×1.19). Mapping is from PDF text extraction, so the label-to-row alignment is likely but not visually verified:
  - Dachdecker & Zimmerer: 63.85 / 72.23 net (76 / 86 gross)
  - SHK (Sanitär-Heizung-Klima): 60.80 / 70.04 net (72 / 83 gross)
  - Fensterbau: 61.69 / 71.83
  - Metallbau: 59.96 / 69.64
  - Elektrotechnik: 58.31 / 68.78 net (69 / 82 gross)
  - Tischler: 60.63 / 65.68
  - Hoch- & Tiefbau: 59.60 / 64.60
  - Maler, Gipser & Stuckateur: 58.07 / 65.03 net (69 / 77 gross)
- Deutsche Handwerks Zeitung: a craft hour costs 50 to 80 EUR excluding VAT (no source given). Example calculations: metalwork price floor 64.35 EUR net / 76.58 EUR gross (HWK Mannheim, 2023) and a stucco firm at 66.00 EUR full-cost rate (2023). — [DHZ](https://www.deutsche-handwerks-zeitung.de/?p=146071)
- Commercial guides (2025 to 2026, net). Maler 40 to 60 / 55 to 75, Elektro 50 to 75 / 65 to 95, SHK 55 to 80 / 70 to 100, Fliesenleger 45 to 70 / 60 to 85, with big-city vs. rural spreads of 70 to 90 vs. 50 to 65. — [iBau](https://www.ibau.de/akademie/wissenswertes/handwerker-muessen-hoehere-preise-verlangen/); [clean-invoice 2026 table](https://www.clean-invoice.com/wissen/allgemein/handwerker-stundenlohn-kosten-2026); [clean-invoice Kostenindex](https://www.clean-invoice.com/kostenindex). The ranges conflict across these sources, and the clean-invoice figures run about 15 to 25% above the survey.

**Call-out / travel (Anfahrtspauschale)**
- Local (up to 10 km) 25 to 50 EUR, up to 25 km 45 to 100 EUR. By trade: electrician 25 to 45, installer 30 to 50, roofer 40 to 60. — [clean-invoice Anfahrtspauschale](https://www.clean-invoice.com/wissen/allgemein/anfahrtspauschale-vs-kilometerabrechnung-2026)
- Another index gives 15 to 50 EUR flat, or travel time billed as labour. Charging both a flat fee and travel time is described as illegitimate. — [clean-invoice Kostenindex](https://www.clean-invoice.com/kostenindex); [sanier.de](https://www.sanier.de/handwerker/handwerker-und-fahrtkosten)

**Emergency surcharges (Notdienst)**
- ADAC: night and holiday surcharges of 50 to 100% on the regular hourly rate are customary for electrician emergency calls. — [ADAC](https://www.adac.de/der-adac/ueber-uns-se/zuhause/elektriker-notdienst-kosten/)
- Surcharges apply to labour only, not to materials or travel flat fees. A commercial guide gives plumbing emergency rates of 100 to 150 EUR/h plus 50 to 100 EUR travel, Sunday and holiday +100 to 150%. — [clean-invoice Notdienst](https://www.clean-invoice.com/wissen/allgemein/handwerker-notdienst-kosten); [Verbraucherzentrale](https://www.verbraucherzentrale.de/node/32566)

**Water damage: leak detection and drying**
- Leak detection (Leckortung) typically costs 200 to 600 EUR, up to 2,000 EUR in severe cases. Other ranges given: 100 to 500 and 200 to 500 EUR. It is usually covered by building insurance. — [greenox](https://www.greenox-group.de/leckortung-wasserschaden/); [verivox](https://www.verivox.de/wohngebaeudeversicherung/ratgeber/zahlt-die-gebaeudeversicherung-eine-leckortung-1118785/)
- Drying equipment rental: 5 to 20 EUR per device per day (hausjournal). Service providers quote 50 to 100 or 50 to 200 EUR per day per device, and 50 to 150 EUR per device per week. Electricity adds 3 to 8 EUR per device per day (about 5.76 EUR/day for 600 W at 0.40 EUR/kWh). — [hausjournal](https://hausjournal.net/wasserschaden-trocknung-kosten); [clean-invoice Wasserschaden](https://www.clean-invoice.com/wissen/allgemein/wasserschaden-kosten); [giga.de](https://www.giga.de/tech/feuchter-keller-hohe-rechnung-was-der-einsatz-eines-bautrockners-wirklich-kostet--01KEVQDN87WM7DGMG65YFF0X6C)
- Rental shops: 6 to 20 EUR/day with 12 EUR as the standard assumption (rechner-portal), 6 to 9 EUR net/day (hausjournal), 50 L condenser 17 EUR/day net or 36 EUR/day, OBI Austria 75 L 42 EUR/24 h and 147 EUR/week. — [rechner-portal](https://rechner-portal.de/bau-handwerk/beton-mauerwerk/bautrockner-rechner); [expertentesten](https://www.expertentesten.de/luftentfeuchter-mieten/); [OBI.at](https://www.obi.at/markt/mietgeraete/malerarbeiten-und-tapezieren/bautrockner-75l-230v-18306)
- Technical drying lasts 10 to 14 days on average (screed 3 to 6 weeks). Total drying costs 500 to 2,000 EUR (up to 3,000). — [clean-invoice Wasserschaden](https://www.clean-invoice.com/wissen/allgemein/wasserschaden-kosten); [EnBW](https://www.enbw.com/blog/wohnen/modernisieren-und-bauen/wasserschaden-so-gelingt-die-trocknung/)
- Market context: German insurers paid 4.91 bn EUR for Leitungswasser claims in 2024, a record, and these are more than half of all reported building claims. — [Finanztip](https://www.finanztip.de/presse/leitungswasserschaeden-steigen-stark-und-verteuern-die-wohngebaeudeversicherung-massiv/); [versicherungsbote](https://www.versicherungsbote.de/id/4856185/Leitungswasser-Schaeden-Versicherung-Rohrbruch/)

**Phone and laptop screen repair**
- Apple DE: iPhone 17 standard front display 405 EUR, iPhone Air 489 EUR, battery 135 EUR (prices unchanged from the previous year). iPhone 16 display 339 EUR, 16 Pro 405 EUR, 17e 255 EUR. Pro-model repairs for larger damage run up to 899 to 959 EUR. — [iphone-ticker](https://www.iphone-ticker.de/iphone-2025-apples-reparaturpreise-bleiben-weitgehend-stabil-264112/); [Notebookcheck](https://www.notebookcheck.com/Apple-iPhone-17-iPhone-Air-und-iPhone-17-Pro-Max-So-teuer-sind-Reparaturen-und-Akku-Tausch.1115205.0.html)
- Third-party example (Munich, older): iPhone 15 display 159 EUR (soft-OLED) vs. 349 EUR (original). AppleCare+ reduces the cost to a 29 EUR deductible. — [Macwelt](https://www.macwelt.de/article/3140552/iphone-display-kaputt-reparatur.html); [Computerwoche](https://www.computerwoche.de/article/2766485/mehr-als-600-euro-fuer-die-reparatur-des-iphone-x.html)
- MacBook display: user reports of 600 to 800 EUR (MBP 14 M1 Pro, 2024) and about 1,100 EUR (Apple quote, 2025). These are forum anecdotes. Apple's display parts cost 395 USD (Air) to 760 USD (MBP 16). — [Apple Community](https://communities.apple.com/de/thread/256090930); [Notebookcheck](https://www.notebookcheck.com/Apples-MacBook-Ersatzteile-reichen-von-ueberraschend-guenstig-bis-viel-zu-teuer-Upgrades-werden-unterbunden.642570.0.html)

### Inferences
- **Suggested anchor priors (gross, for log-normal belief centres; own synthesis):** craft hour about 75 EUR (SHK/Elektro 72 to 85, Maler 69 to 77; s ≈ 0.2). Call-out about 40 EUR (s ≈ 0.4). Leak detection about 400 EUR (s ≈ 0.45). Dryer about 15 EUR/device/day for rental only, or about 50 EUR/day billed by a restoration firm (s ≈ 0.6, since it is bimodal by provider type). iPhone display 250 to 490 EUR by model, from the Apple list. Emergency labour 1.5 to 2× the base rate.
- **Anchor-consistency check:** a single labour line implies hours × rate. If a claimed line implies more than about 90 EUR/h gross for standard trades (more than about 150 EUR/h for emergency calls), or many more hours than the task plausibly takes, the belief median for t should be pulled down.
- Survey averages (Preisatlas) are about 15 to 25% below the commercial-guide ranges. If the hidden t was set by someone using typical online guides, those higher ranges may be closer to it. This is unknown, so use beta (Q3) to learn which anchor fits.

### Gaps
- No ZDH / Handwerkskammer official price statistic per trade was found. ZDH publishes turnover and employment, not consumer prices.
- No GDV per-claim average for Leitungswasser in 2024. The 1.1 million claims per year figure is undated, so no reliable average was derived.
- No reliable 2025 German price for independent-shop laptop (non-Apple) display repair, and no MyHammer/Check24 primary price tables were retrieved.
- Tiler-specific survey rates (Fliesenleger) are not in the Preisatlas; only commercial ranges are available.
