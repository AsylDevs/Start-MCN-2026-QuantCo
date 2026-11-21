# Split models: luna classifies, Sonnet 5.5 prices? (quick mode, internal evidence, no web search)

Assumptions: type=technical; evidence is our own results (CALIBRATION.md, GAME_LOG.md, backtest.py on games 1-6, 12 priced lines). No external sources were consulted, so every claim here is Medium or Low confidence.

Our classification is not the problem. All six zero lines (G1 L2, G2 L3, G3 L1-3 and every covered line) were consistent with the platform's outcomes, so a stronger classifier would add little. The losses come from price level: per-line error of about 0.37-0.40 in log terms, with laptop lines (games 2, 5, 6) landing at or above our median. A better pricer is therefore the right place to spend a second model, so the idea makes sense in principle.

It does not make sense yet for three reasons. First, there is no Anthropic key in `.env` (it has only TEAM_API_KEY and OPENAI_KEY), so the pipeline cannot call Sonnet today. Second, classification and pricing are coupled in our prompt (sub-limits, halving, no-improvement, attendance rules): a split needs a structured handoff (covered, clause, cap, multiplier) and code to apply it, which is new untested logic. Third, there is no evidence yet that Sonnet 5.5 prices German repair work better; with 12 lines a backtest can only detect large differences.

Cheaper test first: add Sonnet as one of the three samples (cross-provider ensemble) and backtest it. Different model families should have less correlated errors than three samples of luna (G3 L4 medians 357/416/430), it hedges an API outage, and it reuses the existing aggregation. Latency should fit (luna 8-10 s, window 60 s), and 3 calls per case keeps the cost within the "no token maxing" criterion.

Next steps: add ANTHROPIC_API_KEY to the gitignored `.env`; add a provider option to `ask_llm_once`; backtest (a) luna x3 (baseline), (b) luna x2 + Sonnet x1, (c) Sonnet-only pricing; switch only if the lower-bound proxy improves by 5% or more with no extra zero-line false positives.
