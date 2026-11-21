# Post game 5 optimisation (quick mode, internal data only, no web search)

Assumptions: type=technical; sources are our replay (`backtest.py`, 5 games, 11 priced lines), alpha's leaderboard performance summary and `CALIBRATION.md`. All proxy figures are lower-bound style and the sample is tiny.

Game 5 netted +5,937 on a single laptop line (total 21,540, 2nd, 600 behind 404). Our a=892 was about 76% of a t that is at least 1,166, and our b=1,025 wrongly rejected two fair rival bills (1,036 and 1,166) for about 1,100 in penalties. The pattern repeats from game 2: when the median is right, q0.20 for a and q0.33 for b leave money on the table, and when it is wrong the penalty is the same size.

The leaderboard summary shows 11 wrongful-rejection penalties against 9 fraudulent bills accepted over 176 reviews. Penalties cost 0.5a each and accepted fraud costs up to a each, so by count the current b is roughly balanced, which gives no clear case to move it. The amounts of the accepted fraud bills are not exposed, so the backtest cannot price that side (its fraud-accept term is 0), which biases every b-raising variant toward looking good.

Backtest variants against the deployed config (proxy mid, EUR): B_Q 0.40 +715 (fewer penalties, but unmeasured fraud risk); A_Q 0.30 +397 (but 2 of 11 overshoots instead of 0); A_Q 0.15 -2,914; B_Q 0.25 -1,189; B_Q 0.20 -1,759; sigma floor 0.4 -6,332. None clears the 5% switching bar, so the deployed config stays.

Gaps: no per-bill fraud amounts, only 11 informative lines, and the replay's 5 lines with unknown outcome are counted at 50%. Next: keep collecting bounds each game; revisit B_Q around 0.40 and A_Q once there are 20 or more priced lines and an estimate of accepted-fraud cost.
