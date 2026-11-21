# Closing the gap to 404 (after game 6)

Sources: the public leaderboard API (`/standings`, `/transactions` for all 12 teams, games 1-6, 2,244 transactions); a Monte Carlo of the charge rule; light web search. Scripts are in the session scratchpad and are easy to rebuild.

## Where the gap is
- 404 leads us by 7.6k (30.3k vs 22.7k). Income is 55.6k vs 46.4k and costs are 25.3k vs 23.7k, so the gap is all on the **issuer side**.
- Most of it comes from two lines. In G1 L1 (gpt-4o era) we billed 2,215, above t, while 404 billed 781, got paid fairly, and made +6.9k more. In G6 we billed 457 against t >= 744, and 404 billed exactly 744 with every insurer rejecting, for 12.3k against our 5.9k.

## t bounds from all teams (much tighter than alpha-only)
G1L1 [781, 900), G1L2 < 6, G2L4 [60, 84), G3L6 < 28, G4L1 < 120, G4L2 [228, 253), G2L1 >= 808, G3L4 >= 329, G3L5 >= 157, G4L3 >= 129, G5 >= 1166, G6 >= 744.
- How we priced against them: small travel/recovery lines were too high (G3L6 vehicle 71 vs t < 28; G4L1 220 vs t < 120). Device lines were too low (G2, G6). Labour/sundries lines were too low (G4L3).
- Web price anchors (marketing sources, low confidence): Handwerker 55-100 EUR/h, Anfahrt 20-50 EUR flat. G3L6 fits the flat-travel range. The "ancillary = 15-40% of main work" prompt rule should not apply to travel/vehicle lines.

## Opponent behaviour
- Acceptance of a bill, by a / t_lo: about 50% at 0.3-0.6x, 35-40% at 0.7-0.9x, 16-23% at 1.0-1.5x, about 10% at 2x. So overshooting t is not a total loss.
- With that curve, the best charge is about **0.80x median for every sigma from 0.2 to 0.45**. Our q0.30 rule is within 1% of that at sigma 0.3-0.45, but it falls to 0.65x when the LLM samples spread wide (G6).
- Expected income per EUR of t: 0.94 at sigma 0.2 vs 0.81 at sigma 0.37. **Better estimates (lower error) are worth about 16% of issuer income.** The charge rule is not the bottleneck.

## Insurer side (fine)
alpha costs: fair accepted 13.9k, wrongful-reject payouts 8.3k (of which about 2.8k is the excess over accepting), fraud accepted 1.4k. That is balanced; no B_Q change is indicated.

## Uncovered lines
On truly uncovered lines (G2L3, G3L1-3) no positive bill was ever paid, because everyone's b = 0. Charging there has expected value near 0 and looks bad in the pitch. Skip it.
