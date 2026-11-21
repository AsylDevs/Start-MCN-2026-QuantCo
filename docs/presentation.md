# Claim to Fame — Challenge Deep Dive (parsed)

Source: `Claim to Fame – Challenge Deep Dive (10 min).pdf` (repo root), 10 slides, QuantCo. Transcribed from the slide images.

## 1. Title
QuantCo Challenge · Deep Dive. **Claim to Fame.** Rules, payoffs, case files, the API, and the traps to avoid.

## 2. Every invoice line has to pass three checks
- **COVERED — by the policy?** The policy lists what's insured and what's excluded. An excluded item has a fair value of t = 0.
- **RELATED — to this damage?** A burst bathroom pipe doesn't explain new kitchen cabinets. Check every line against the damage report.
- **REASONABLE — in price?** The line total (quantity × unit price) must not exceed what an insurance would accept.

Fail any one check and the line is considered fraud. Your job as the insurer: judge every line, in one minute.

## 3. You set two numbers for every line item
- **As the handyman — charge price a:** what you bill every other team for this line. Aim as close to the fair value t as you can, from below.
- **As the insurer — acceptance limit b:** the most you'll pay when another team bills you. You accept a charge when a ≤ b, and reject it otherwise.
- **Secret fair value t**, set by the QuantCo claims experts.
  - Fair zone: a ≤ t. The handyman is owed the money.
  - Fraud zone: a > t. The handyman is owed nothing.

## 4. Where a falls relative to t decides who pays
| Insurer's decision | a ≤ t: fair price (handyman is owed it) | a > t: inflated price (handyman is owed nothing) |
|---|---|---|
| **Accepted** (a ≤ b) | RIGHT CALL: insurer pays a, handyman gets a | WRONG CALL: insurer pays min(a, c), handyman pockets it |
| **Rejected** (a > b) | WRONG CALL: insurer pays 1.5 × a (the price plus 50% penalty) | RIGHT CALL: fraud caught, no money flows |

- **Payment cap c:** so one absurd charge can't win the game.
- **Not covered:** the policy excludes it, so t = 0 and any charge above 0 is fraud.
- **Zero-sum:** every payment goes from one team straight to another.

## 5. Example round: one windshield, fair value t = 100
| Team | a | b | Net |
|---|---|---|---|
| Alpha Squad | 100 | 130 | +30 |
| Delta Strategies | 100 | 110 | +150 |
| Beta Dynamics | 120 | 90 | −180 |

| Handyman → Insurer | a | b | Outcome | Money |
|---|---|---|---|---|
| Alpha → Delta | 100 | 110 | Fair, accepted: right call | Delta pays Alpha 100 |
| Delta → Alpha | 100 | 130 | Fair, accepted: right call | Alpha pays Delta 100 |
| Alpha → Beta | 100 | 90 | Fair, rejected: wrong call | Beta pays Alpha 150 (penalty) |
| Delta → Beta | 100 | 90 | Fair, rejected: wrong call | Beta pays Delta 150 (penalty) |
| Beta → Alpha | 120 | 130 | Inflated, accepted: wrong call | Alpha pays Beta 120 |
| Beta → Delta | 120 | 110 | Inflated, rejected: right call | Nothing: fraud caught |

Delta wins: it charged t and accepted only a little above it.

## 6. What's inside each case
- `description.txt`: the damage report, what happened and what's damaged. Hold every invoice line against it.
- `policy.txt`: the insurance terms, coverage and exclusions. Excluded item → t = 0.
- `invoices.pdf`: the line items with quantities and units, but no prices. Pricing them is your job.
- `images.png`: optional photos of the damage. Do they match the story?

**Submit the gross line total.** Always the gross amount: quantity × unit price, VAT included. Never net, never per unit.
Example (illustrative: 18 m² of laminate at €50/m² net): 18 m² × €50 × 1.19 = €1,071.

One a and one b per line item, matched by its index on the invoice. A line you leave out counts as a = 0 and b = 0.

## 7. Each round: one minute, four steps
1. Find the next round: `GET /api/games/list`
2. Fetch the key when it starts: `GET /api/games/{id}/key`
3. Decrypt with 7-Zip and analyze: `7z x <case>.zip -p<key>`
4. Submit before the minute is up: `PUT /api/games/{id}/submissions`

```
PUT /api/games/{id}/submissions
X-API-Key: <your team key>
[
  {"index": 1, "charge_price": 50.0, "acceptance_limit": 80.0},
  {"index": 2, "charge_price": 120.0, "acceptance_limit": 150.0}
]
```

- **Test anytime:** Game 0 is always open and stores nothing.
- **Resubmit freely:** the last submission before the deadline counts.
- **Starter kit:** `starter_script.py` and `pixi.toml` in the materials.

## 8. Five ways to lose money fast
1. **Submitting net or per-unit prices.** Always the gross line total, VAT included.
2. **Missing a round.** b defaults to 0: you reject every charge, and every fair one costs you 1.5×.
3. **Skimming the policy.** Excluded items have t = 0. Paying for them is paying for fraud.
4. **Rejecting everything to be safe.** Each wrongful rejection costs the price plus 50%. It adds up fast.
5. **Pricing by hand.** Sixty seconds per case, many line items, rounds all day. Automate early.

**Think in expected value — when is rejecting worth it?** Accepting a charge costs you a. Rejecting it costs 1.5 × a if it was fair, and nothing if it was inflated. So how sure of fraud do you need to be before you reject?

## 9. How to win, and the fine print
**How to win**
- Most money across all rounds
- A short write-up (at most one page) of your approach, due before the end
- Best team presentation and approach
- See EVALUATION_CRITERIA

**Fair play**
- No collaboration across teams
- Your API key stays in your team
- No attacking or probing the platform
- Inside your team, anything goes

**Logistics**
- Register: via the Platform
- Case files: Google Drive
- Rounds: every ~13 min, 2 pm today to 12 pm tomorrow
- Help: Discord Marvin, Moritz, Simon with [QuantCo]
- **First round starts at 2 p.m.**

Leaderboard and upcoming rounds: c2f.public.quantco.cloud/leaderboard

## 10. Good luck!
Water (damage claim handling) is our thing. For the next 24 hours, it's yours too.

---

### Note on the brief vs. the deck
The brief adds one number the deck omitted: the payment cap is **c ≥ 4t** per item.
