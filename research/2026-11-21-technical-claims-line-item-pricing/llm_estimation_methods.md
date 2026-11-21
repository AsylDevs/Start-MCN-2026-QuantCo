# LLM methods for numeric price estimation under uncertainty (aggregating noisy LLM estimates)

Bot context: 3 low-effort LLM samples of a "fair gross price" per invoice line, plus 1 conservative prompt. The bot then takes a quantile of a roughly log-normal fit. Failure case: samples [549, 850, 960], conservative 550, true fair threshold below about 590. Overestimation on large lines is the main loss.

## Q1. Accuracy and bias of LLM numeric and price estimates; calibration of verbalized uncertainty

### Takeaway
Direct evidence says few-shot frontier LLMs overestimate product prices. Claude-3.5-Sonnet's mean percentage error was +14% on Amazon, +17% on boats and +189% on used cars. Separately, LLM-stated intervals are much too narrow: 90-99% nominal intervals cover the true value only about 60-80% of the time, and coverage gets worse as magnitude grows. Low reasoning effort makes coverage worse.

### Cited Findings
- **Few-shot LLM price regression is biased upward.** On Amazon Products, few-shot Claude-3.5-Sonnet scored MAPE 38.5%, MPE +14.32%, WAPE 41.4%. Nova-Pro had MPE +19.12% on Amazon. On Craigslist used cars, Claude few-shot scored MAPE 275% with MPE +189%. On boats it scored MAPE 30% with MPE +17.3%. A fine-tuned Mistral-7B with a quantile head had near-zero bias: MPE -0.88% on Amazon, +0.19% on cars, +2.19% on boats, with MAPE 16.9%, 6.3% and 21.2%. Traditional embedding and regression baselines were biased the other way, with MPE between about -24% and -135%. — [Quantile Regression with LLMs for Price Prediction, arXiv 2506.06657](https://arxiv.org/html/2506.06657v1)
- In the same paper, few-shot performance got worse past a certain number of in-context examples. The authors conclude that "fine-tuning yields considerably better results than carefully crafted few-shot approaches." — [arXiv 2506.06657](https://arxiv.org/html/2506.06657v1)
- **Verbalized intervals are overconfident (FermiEval).** Nominal 99% intervals cover the truth only about 65% of the time on average. GPT-4o-mini covered 0.63, 0.59 and 0.64 at nominal 90%, 95% and 99%, so coverage stays flat as the nominal level rises. The authors' "perception-tunnel" theory is that each query sees only a slice of mass β of the model's own distribution and treats it as the whole. Empirical quantiles taken across many samples still converge to the true quantiles, but more slowly, with variance scaled by (1-β). — [FermiEval, arXiv 2510.26995](https://arxiv.org/html/2510.26995)
- **Frontier models in 2025-26 still under-cover.** QuantSightBench asked 11 models for a 90% interval plus a median on 1,000 quantitative questions. In the agentic setting none reached 90% coverage: Gemini 3.1 Pro 79.1%, Grok 4 76.4%, GPT-5.4 75.3%, GPT-5.1 74.6%, Sonnet 4.5 68.0%, DeepSeek v3.2 61.5%. — [QuantSightBench, arXiv 2604.15859](https://arxiv.org/html/2604.15859)
- **Coverage falls with magnitude.** Most models exceed 80% coverage for true values in 1-10, but fall below 65% at 100K+, and several fall below 50%. The log interval score (MLIS) rises at the extremes. — [QuantSightBench](https://arxiv.org/html/2604.15859)
- **Reasoning effort helps somewhat.** Coverage and MLIS moved from low to high effort as follows. Opus 4.5 went from 65.4% / 7.45 to 72.6% / 6.74. Sonnet 4.5 went from 69.9% / 8.35 to 72.7% / 7.80. Gemini 3 Pro went from 63.1% to 65.0%. GPT-5.1 peaked at medium effort (78.4%) and dropped at high effort (76.0%). — [QuantSightBench](https://arxiv.org/html/2604.15859)
- **Stating the confidence level matters.** When the prompt gave no confidence level, GPT-5.4's coverage fell from 75.3% to 68.2% and Opus 4.6's from 73.6% to 67.0%. Background context and retrieval improved coverage over zero-shot. Models do widen their intervals when they are less accurate (relative error correlates positively with interval width), but the strength of that relationship varies a lot by model. — [QuantSightBench](https://arxiv.org/html/2604.15859)
- **Estimates are compressed toward a middle value.** Across 15 open models on Fermi questions, estimates were compressed toward about 10^6, which explains a median 17% of the item-level error. A cross-validated linear recalibration removed the overall bias but not the per-item component. — [Fortuna & Bertalanic, arXiv 2611.16315](https://arxiv.org/abs/2611.16315)
- **LLMs can do numeric regression from examples.** Given only in-context (x, y) examples, GPT-4 and Claude 3 compete with Random Forest and Gradient Boosting on synthetic regression, with sub-linear regret as examples are added. — [Vacareanu et al., COLM 2024, arXiv 2404.07544](https://arxiv.org/abs/2404.07544). A follow-up argues that LLMs also draw on memorized knowledge, not only the examples. — [Learning vs Retrieval, arXiv 2409.04318](https://arxiv.org/html/2409.04318v2)
- **Willingness-to-pay simulations are mixed.** LLM-generated WTP was higher than human WTP for hedonic products and mixed for utilitarian products (from close agreement to substantial underestimation). — [How price sensitive is AI? (ResearchGate)](https://www.researchgate.net/publication/414905330_How_price_sensitive_is_AI_Benchmarking_LLM-generated_willingness_to_pay_in_pricing_analytics). I saw only the snippet; I did not read the full paper.

### Inferences
- The bot's failure (median 850 against a true fair threshold below 590) matches the documented upward bias of few-shot price estimates. Expect a positive multiplicative bias, on the order of +15% or more, that is item-dependent and sometimes much larger.
- Sample dispersion understates true uncertainty (perception tunnel; FermiEval coverage stuck around 60-65%). A log-normal quantile computed from the sample standard deviation of 3 draws will be too tight. It needs a learned widening or shift (see Q3).
- Low reasoning effort is the setting with the worst coverage in QuantSightBench. Higher effort gives modest gains of about 2-7 coverage points. It does not fix bias.
- Magnitude effects point both ways. QuantSightBench and FermiEval show worse calibration at large magnitudes, and the Fermi compression result suggests large values get pulled down. For invoice lines the direct price evidence (positive MPE) matters more. The bot should learn the direction from its own outcomes, ideally binned by line size.

### Gaps
- I found no published benchmark of LLM estimates against real repair, service or medical invoice line items, such as auto repair or contractor work. Bias on service and labour lines is therefore inferred from product-price and Fermi studies.
- I found no study measuring how low and high reasoning effort affect point-estimate bias specifically. The QuantSightBench numbers are about interval coverage.

## Q2. Aggregating multiple samples or prompts: median, trimmed mean, geometric mean, crowds, high disagreement, extremizing

### Takeaway
Samples from the same model share most of their error. In one study, teams of 30 reduced error by only 1.7% because about 91% of error variance sits at the item level. Three low-effort samples are therefore close to one estimate plus noise. For log-normal estimates, use log-space aggregation (geometric mean or median). When samples disagree strongly, shrink toward the conservative or anchor estimate rather than trusting the spread. Extremizing is a tool for probability forecasts and does not transfer to price thresholds.

### Cited Findings
- **Shared item-level error caps what aggregation can do.** Across 15 open models (3B-72B) and 2.51M answers, teams of 30 cut single-agent error by a median of 1.7% (maximum 5.4%). Errors that were also unbiased per item would have cut it by 74-79%. The item-level component explains a median 0.906 of error variance. Mixing 5 similar models cut error by 6.6% relative to homogeneous teams, but no mixture beat the best single model. Three debate rounds cut dispersion by 93% without changing the item-level error. Temperature changed error by about 1% at most. — [Fortuna & Bertalanic, arXiv 2611.16315](https://arxiv.org/abs/2611.16315)
- **Silicon crowd.** An ensemble of 12 LLMs on 31 binary questions was statistically indistinguishable from 925 human forecasters. The LLMs showed acquiescence bias: mean forecasts above 50% while outcomes were about evenly split. GPT-4 and Claude 2 improved by roughly 17-28% after seeing the human median, and averaging human and machine forecasts did better still. — [Schoenegger et al., Science Advances 2024, arXiv 2402.19379](https://arxiv.org/abs/2402.19379)
- **Self-consistency was designed for discrete answers.** It takes a majority vote over final answers sampled from diverse reasoning paths. — [Wang et al. 2022, arXiv 2203.11171](https://arxiv.org/pdf/2203.11171). For numeric answers, practitioner guides recommend the median or mode for robustness to outliers. — [Analytics Vidhya](https://www.analyticsvidhya.com/blog/2024/07/self-consistency-in-prompt-engineering/). I found no peer-reviewed head-to-head comparison of mean and median for numeric LLM self-consistency.
- **Human crowds give log-normal estimates.** Under Weber-Fechner scaling, crowd estimates are log-normal. People underestimate large quantities and spread their guesses more widely as the true value grows. Bias-corrected aggregators beat the plain mean and median. — [Kao et al., J. R. Soc. Interface 2018](https://blogs.umb.edu/collectivelab/files/2023/03/Kao_Interface_2018.pdf). With log-normal estimates the geometric mean "performs much better than the arithmetic mean." — [Van Dolder & Van den Assem 2018](https://research.vu.nl/ws/files/78090094/Van_Dolder_and_Van_Den_Assem_2018_.pdf)
- **Extremizing applies to probabilities.** Satopää et al. extremize the average log-odds, logit(p̂) = a·mean(logit p_i) + b with a > 1, because a simple average stays inside the convex hull of the individual forecasts and is under-confident when forecasters hold diverse information. — [Satopää et al., arXiv 1406.2148](https://arxiv.org/pdf/1406.2148). An optimal extremizing factor fitted in hindsight risks overfitting. — [EA Forum](https://forum.effectivealtruism.org/posts/biL94PKfeHmgHY6qe)
- **Anchors move LLM numbers, including price recommendations.** About 350k pricing recommendations from Claude Haiku 4.5 and GPT-5.4 Mini shifted with suggested prices, source credibility and follow-ups such as "Are you sure?". — [CRA, Confirmation bias in LLM pricing](https://www.crai.com/insights-events/publications/confirmation-bias-in-llm-pricing-recommendations/). 22-61% of questions show anchoring across models, reasoning models are the least anchored, and no mitigation removes it fully. — [Understanding the Anchoring Effect of LLMs, arXiv 2505.15392](https://arxiv.org/abs/2505.15392). CoT, reflection and "ignore the anchor" prompts are insufficient. — [Springer, J. Comput. Soc. Sci. 2025](https://link.springer.com/article/10.1007/s42001-025-00435-2)

### Inferences (concrete formulas for the bot)
Work in log space: x_i = ln(sample_i), and c = ln(conservative).

1. **Point aggregate.** Use the geometric mean m = mean(x_i), or the median of x_i. Do not use the arithmetic mean of the prices. For the failure case [549, 850, 960]:
   - Geometric mean: about 765.
   - Median: 850.
   - Sample standard deviation of logs: s ≈ 0.294, a ratio of about 1.75 between max and min.
2. **Dispersion means bias risk, not just noise.** Given the shared-error finding, a large spread among 3 samples of one model usually means the model is unsure what the item is (scope, quantity, spec). Use precision-style shrinkage toward the conservative anchor:
   - w = s² / (s² + τ²), with τ the typical log-spread on items where the model was right.
   - estimate = exp((1−w)·m + w·c)
   - Illustration: with τ = 0.15, w ≈ 0.79, the estimate is about 589, just under the true threshold of 590. With τ = 0.25, w ≈ 0.58 and the estimate is about 652. Fit τ on past items; do not hand-tune it to this one case.
3. **Cheaper robust rules.**
   - Low median of samples plus conservative (550 here).
   - Min of all estimates when s > s_max (549 here).
   - Geometric mean including the conservative estimate (about 705 here).
   - A log-normal 25% quantile of the 3 samples is about 628, and the 10% quantile is about 525. Taken alone, a lower quantile of the samples is a weak fix because s is under-dispersed.
4. **Why the anchor needs a learned weight.** Because of anchoring, the conservative prompt's number partly reflects its framing rather than information. Its weight w should be learned from outcomes, not fixed at 1.
5. **Diversity beats more samples.** Real error reduction needs different information or a different decomposition (Q4), or a different model family, not more temperature draws. Since mixing models in the Fermi study never beat the best single model, pick the best model and spend calls on retrieval or decomposition.
6. **No extremizing.** Extremizing does not map to a one-sided price threshold. The analogous step, pushing the aggregate past the hull of the samples, is a learned bias shift in log space (Q5).

### Gaps
- I found no study of shrinkage toward a "conservative prompt" anchor specifically. Formula 2 is a standard precision-weighting construction proposed here, not taken from a paper.
- The Fermi shared-error study covers open models of 72B parameters or less on Fermi questions. I did not verify it for frontier models or price items.

## Q3. Quantile calibration and conformal prediction with small calibration sets; asymmetric loss and choosing the quantile

### Takeaway
Split conformal on log residuals gives a distribution-free threshold from only about 20-100 past items. Its marginal miss-rate guarantee holds for any n, but the realized coverage varies a lot at small n. One-sided CQR-style adjustment of LLM quantiles reduced FermiEval interval scores by 25-59%. The target quantile should come from the asymmetric loss (pinball or newsvendor), τ* = c_under / (c_under + c_over).

### Cited Findings
- **Split conformal.** q̂ is the ⌈(n+1)(1−α)⌉/n empirical quantile of the calibration scores. Coverage satisfies 1−α ≤ P(Y ∈ C(X)) ≤ 1−α + 1/(n+1), and the guarantee "holds for any n." — [Angelopoulos & Bates, A Gentle Introduction to Conformal Prediction, arXiv 2107.07511](https://arxiv.org/html/2107.07511v6)
- **CQR.** The score is s(x,y) = max{t̂_lo(x) − y, y − t̂_hi(x)}, and the interval is [t̂_lo(x) − q̂, t̂_hi(x) + q̂]. — [Angelopoulos & Bates](https://arxiv.org/html/2107.07511v6)
- **Small-n variability.** Conditional on the calibration set, coverage is Beta(n+1−l, l) with l = ⌊(n+1)α⌋. For α = 0.1 and δ = 0.1, the n needed to keep coverage within ε of target is 22 for ε = 0.10, 102 for ε = 0.05 and 2,491 for ε = 0.01. The authors' rough guideline is n ≈ 1000, which gives 0.88-0.92 coverage at α = 0.1. — [Angelopoulos & Bates](https://arxiv.org/html/2107.07511v6)
- **Conformal on LLM intervals.** FermiEval used the score s_i = max{L_i − y_i, y_i − U_i} and k = ⌈(1−α)(n+1)⌉. Winkler score fell by about 25% at 90%, 28% at 95% and 59% at 99%; for example, GPT-4o-mini at 99% went from 237.6 to 109.0. Temperature-scaled logprob elicitation, p_T ∝ p^(1/T) with T fit on the training split, raised GPT-4o-mini coverage from 0.63 / 0.59 / 0.64 to 0.85 / 0.89 / 0.90. — [FermiEval, arXiv 2510.26995](https://arxiv.org/html/2510.26995)
- **Multi-sample quantiles (proposed, not run).** FermiEval also proposes L = Q(α/2) and U = Q(1−α/2) of M samples, with temperature chosen to minimize interval score plus λ·max(0, (1−α) − coverage)². — [FermiEval, App. F](https://arxiv.org/html/2510.26995)
- **Log-scale interval score.** l = [ln U − ln L] + (2/α)·|ln y − proj_[ln L, ln U](ln y)|. This is proper: it is minimized by the α/2 and 1−α/2 quantiles. — [FermiEval, App. B](https://arxiv.org/html/2510.26995). QuantSightBench uses a similar log interval score (MLIS). — [arXiv 2604.15859](https://arxiv.org/html/2604.15859)
- **Pinball-loss training.** Training an LLM quantile head with a smoothed pinball loss over 200 quantiles gave sharp, calibrated price distributions: CRPSS 0.75 on Amazon and 0.92 on used cars. — [arXiv 2506.06657](https://arxiv.org/html/2506.06657v1)

### Inferences (recipe for about 20-100 past lines)
- **One-sided log-residual conformal.** This fits "overestimation is the loss".
  - For each past line, r_i = ln(y_true_i) − ln(ŷ_i), where ŷ is the bot's aggregate from Q2.
  - Sort the residuals. For a miss-rate target α (the share of lines where the bid exceeds fair), take k = ⌊(n+1)α⌋ and bid = ŷ·exp(r_(k)).
  - This needs k ≥ 1, so α ≥ 1/(n+1). With n = 20, the smallest feasible α is about 0.048. With α = 0.1, k = 2 (the second-smallest residual).
  - The guarantee is marginal: P(bid > fair) ≤ α on average over lines.
- **Small n is volatile.** At n = 20-30, realized coverage can be off by about ±10 points (Beta table). Pool residuals across item types, or pair the conformal step with a smooth parametric fit: Gaussian on the r_i, bid = ŷ·exp(mean(r) + z_α·sd(r)).
- **Make it dispersion-aware (normalized conformal).** Use the score r_i / max(s_i, s_floor), where s_i is the log-spread of the samples, and bid = ŷ·exp(s·r̃_(k)). Lines where the samples disagree then get a proportionally larger cut. This is standard normalized or locally weighted conformal. It is an inference here; I did not separately source it.
- **Choosing the quantile.** If overbidding by $1 costs c_o and underbidding by $1 costs c_u, the pinball-optimal bid is the τ* = c_u/(c_u + c_o) quantile of the fair-price distribution. For example, if an overbid forfeits the whole line and an underbid loses only margin, τ* is small (0.1-0.3). This is the textbook newsvendor and pinball result; I did not fetch a source for it in this research.
- **Win-or-lose payoff.** If the game pays only when bid ≤ fair (a step loss), maximize bid × P(fair ≥ bid) = bid × (1 − F(bid)) directly using the calibrated log-normal. That makes this a pricing problem rather than a quantile problem.

### Gaps
- I did not find a conformal paper that addresses n of about 20 specifically beyond the Beta coverage analysis. Mondrian or conditional coverage by line-size bin needs more data per bin than is likely available.

## Q4. Decomposition prompting, retrieval and anchoring to reference prices, and reasoning effort

### Takeaway
Evidence on decomposition for price estimation is thin and mostly from construction. Structured decomposition improves expert-rated quality, and unit-cost decomposition is the most accurate classic estimating method. Zero-shot Fermi decomposition by LLMs is still weak (FP-score below 0.5). Retrieval and context reliably improve calibration. Reasoning effort helps modestly and reduces anchoring.

### Cited Findings
- **Construction estimating.** Modular chain-of-thought prompting, with the LLM drawing on BIM quantity takeoffs, cost databases and templates, raised expert-rated confidence from 64% to 84% over zero-shot. — [MDPI Buildings 16(2):396](https://www.mdpi.com/2075-5309/16/2/396). The search summary described this as a construction-estimating study; I did not read the full paper.
- **Classic estimating accuracy.** Unit-cost decomposition (material, labour, equipment) is typically accurate to -5%/+10%. Square-footage or holistic estimating is about ±20%. — [ResearchGate version of the modular CoT paper](https://www.researchgate.net/publication/396595773_State-of-the-Art_Pre-Trained_LLMs_for_Construction_Cost_Estimation_Tasks_A_Conceptual_Estimation_Scenario_Using_a_Modular_Chain_of_Thought_CoT_Approach). These figures come from the search snippet; the primary source for them is not identified.
- **Repair estimating practice.** Each damage, part and action maps to standard labour hours, multiplied by a client-specific hourly rate (for example, 2.25 h × $38 = $85.50), and total = Σ labour + Σ parts. — [US Patent 9,189,960](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9189960)
- **Fermi decomposition by LLMs is still weak.** GPT-4, Claude and Llama prompted zero-shot with task decomposition averaged FP-scores below 0.5. — [arXiv 2504.02671](https://export.arxiv.org/pdf/2504.02671). Even fine-tuned T5 produced meaningless decompositions on the original Fermi Problems dataset. — [Kalyan et al., arXiv 2110.14207](https://arxiv.org/pdf/2110.14207)
- **Context and retrieval.** Both improved coverage and MLIS over zero-shot, with the largest gains for weaker models. The authors recommend "structured reasoning over historical baselines or domain priors" (suggested, not tested). — [QuantSightBench](https://arxiv.org/html/2604.15859)
- **Reasoning effort.** Effects on coverage: Opus 4.5 gained +7.2 points from low to high effort, Sonnet 4.5 +2.7, and GPT-5.1 was non-monotonic. — [QuantSightBench](https://arxiv.org/html/2604.15859). Reasoning models are the least anchored. — [arXiv 2505.15392](https://arxiv.org/abs/2505.15392)

### Inferences
- **Decompose because it diversifies.** Q2 showed that more samples of the same holistic prompt add little. A decomposed prompt gives a partly independent second estimator:
  - Prompt: "list labour hours × local hourly rate + parts at list price + markup; output each component as JSON."
  - Combine it with the holistic estimate in log space, weighting each by its inverse historical log-error variance.
  - Components also let the bot cap known-inflated parts, such as rates or markup, with deterministic rules.
- **Treat references as features, not prompt anchors.** If any reference prices exist (past accepted lines, catalogs), use them as features in the log-space recalibration (Q5) rather than only pasting them into the prompt. In-prompt anchors move the output by uncontrolled amounts (CRA, anchoring papers).
- **Raise reasoning effort selectively.** Use higher effort on lines where s is high or the predicted price is large. That targets compute where overestimation costs most, rather than raising effort everywhere.

### Gaps
- I found no controlled study comparing decomposed and holistic LLM price prompts against actual invoice prices.

## Q5. Post-hoc bias correction from past outcomes (log-linear, multiplicative, isotonic)

### Takeaway
A one- or two-parameter recalibration in log space, ln y = a + b·ln ŷ, removes systematic bias (for example, the roughly +15% few-shot inflation) and is safe with about 20 or more points. Per-item shared error remains, so pair it with the conformal residual quantile from Q3 rather than expecting it to fix individual lines.

### Cited Findings
- **Linear recalibration fixes overall bias but not per-item error.** In the Fermi aggregation study, a cross-validated linear recalibration removed overall bias but not the item-level component, which is 0.906 of error variance. — [arXiv 2611.16315](https://arxiv.org/abs/2611.16315)
- **The bias is systematic and therefore learnable.** Few-shot LLM price bias is consistently positive across datasets (MPE +14% to +189%), while fine-tuned or recalibrated models reach about 0% MPE. — [arXiv 2506.06657](https://arxiv.org/html/2506.06657v1)
- **Correcting known biases beats plain aggregation.** In human crowds, correcting known individual estimation biases outperforms the plain mean and median. — [Kao et al. 2018](https://blogs.umb.edu/collectivelab/files/2023/03/Kao_Interface_2018.pdf)
- **Temperature scaling.** Scaling the logprob distribution with T fit on a training split is an effective post-hoc calibration for LLM numeric distributions (GPT-4o-mini 90% coverage from 0.63 to 0.85). — [FermiEval](https://arxiv.org/html/2510.26995)

### Inferences (formulas)
- **Multiplicative correction (n ≥ about 10).** k = median_i(y_i / ŷ_i), and corrected = k·ŷ. It is robust and has a single parameter.
- **Log-linear correction (n ≥ about 20-30).** Fit ln y = a + b·ln ŷ by least squares, or by quantile regression at τ* to get the bid directly.
  - b < 1 means the bot over-predicts more on large lines, which matches the main loss.
  - Shrink b toward 1 with a ridge penalty when n is small.
- **Isotonic regression of y on ŷ.** It is monotone and nonparametric, but it needs about 100 or more points to avoid step artifacts. At n ≈ 20-100, prefer the log-linear fit.
- **Pipeline.**
  1. Aggregate in log space (Q2).
  2. Apply the log-linear correction.
  3. Take the one-sided conformal residual quantile at α (Q3), optionally normalized by sample spread.
  4. Refit the correction and the conformal quantile after every game. Use a rolling window if the price environment drifts, since exchangeability matters for the guarantee.

### Gaps
- I found no published study applying isotonic or log-linear recalibration to LLM price estimates specifically. These are standard statistical tools, so this recommendation is an inference rather than a sourced result.
