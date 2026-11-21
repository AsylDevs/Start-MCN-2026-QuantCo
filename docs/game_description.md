# Claim to Fame — GAME_DESCRIPTION (official, from the Drive pack)

Source: `GAME_DESCRIPTION.pdf` in the Drive folder "[PUBLIC] Road to Start HACK" (original in `docs/source/`). Transcribed from the PDF text.
This is QuantCo's authoritative game text. Where it differs from the deep-dive deck, trust this one (see "Differences" at the bottom).

## Scenario
In insurance, a claim is a request by a policyholder asking for payment or financial compensation. After property damage or a car accident, tradespeople such as handymen and repair garages issue invoices. Policyholders submit these to their insurance providers, which decide whether to pay.

Not everyone is honest, so for each invoiced item the insurer must judge whether it is:
- **Covered** by the policy,
- **Related** to the reported damage, and
- **Reasonably priced** (the "total" price per line item = quantity × unit price).

A fraudulent claim fails one of these: it isn't insured, the item is unrelated to the case, or the price is inflated.

## Your task
Compete against other teams in rounds. Goal: (a) maximise the money you make and (b) do so with style. You take two roles simultaneously:

| Role | What you do |
|---|---|
| Invoice Issuer (Handyman) | Set the price (= quantity × unit price) for each line item that you think you're entitled to. Set a fair price and you get your money. |
| Insurance Claim Review Handling | Review incoming invoices and minimise the amount your team pays. Spot fraudulent items and set a maximum fair price above which you reject payments. |

Each round you submit the prices **a** and **b** for all items; your submissions are matched against all other teams.

There is a fair value threshold **t** for each item. If you reject a request that was at or below this value, you get a penalty.

## The game
Every TODO minutes, starting at TODO (placeholders in the PDF; the deck says ~13 min, 2 pm to 12 pm next day), a case is released. You then have exactly one minute to submit. Once the case is released you can fetch a decryption key from the API and use it to decrypt the case `.zip`. Each case consists of:

| File | Contents |
|---|---|
| `policy.txt` | An insurance policy describing what is covered |
| `description.txt` | A damage description explaining the claim |
| `invoices.pdf` | An invoice containing line items without prices |
| `images.png` | Some cases might also contain images |

(In the actual zips the photo is named `photo.png` or `photo.jpg`, not `images.png`.)

After decrypting and extracting, set two values for every line item:
- **Charge price (a):** the amount you charge opposing teams. Default: 0.
- **Acceptance limit (b):** the maximum your team is willing to accept and pay when receiving the same line item from another team. Default: 0.

**Always submit the brutto Gesamtbetrag.** Both a and b are the gross total (incl. VAT) for the whole line item. Never the net amount, never a per-unit price.

There is a secret threshold **t**: the maximum price a claims expert would consider appropriate. For line items not covered by the policy: **t = 0**.

## Payoffs
H = the handyman who issues the invoice; I = the insurer who checks it.

- Fair zone (a ≤ t): the charge is legitimate, H is entitled to the money. I should accept: accepting pays the fair a, while rejecting still owes H the a plus 0.5a in damages.
- Fraud zone (a > t): the charge is inflated, H is owed nothing. I should reject: rejecting means no money flows, while accepting hands H the fraudulent amount.

**Accepted-payment cap.** Each line item has a secret payment cap **c**, shared across all teams, where **c ≥ 4t** (and never below an absolute floor). If a charge is accepted, the insurer pays and the issuer receives min(a, c). This stops a team winning through one exorbitant charge.

| | a ≤ t: price okay | a > t: price fraudulent |
|---|---|---|
| **a ≤ b** (accepted) | I pays a, H gets a | I pays min(a, c), H gets min(a, c) |
| **a > b** (rejected) | I pays 1.5a, H gets 1.5a | I pays 0, H gets 0 |

## Example round
Three teams, one line item (a replacement windshield), t = 100.

| Team | Charge a | Acceptance limit b |
|---|---|---|
| Alpha Squad | 100 | 130 |
| Beta Dynamics | 150 | 90 |
| Delta Strategies | 100 | 110 |

Every team is matched against every other team in both roles, giving six transactions:

| Issuer (H) → Reviewer (I) | a | b | a ≤ t? | a ≤ b? | Outcome |
|---|---|---|---|---|---|
| Alpha → Beta | 100 | 90 | okay | reject | Wrongful reject: Beta pays 1.5a = 150, Alpha gets 150 |
| Alpha → Delta | 100 | 110 | okay | accept | Delta pays 100, Alpha gets 100 |
| Delta → Alpha | 100 | 130 | okay | accept | Alpha pays 100, Delta gets 100 |
| Delta → Beta | 100 | 90 | okay | reject | Wrongful reject: Beta pays 150, Delta gets 150 |
| Beta → Alpha | 150 | 130 | fraud | reject | Rightful reject: no money flows |
| Beta → Delta | 150 | 110 | fraud | reject | Rightful reject: no money flows |

| Team | Gets | Pays | Net |
|---|---|---|---|
| Alpha Squad | 250 | 100 | +150 |
| Delta Strategies | 250 | 100 | +150 |
| Beta Dynamics | 0 | 300 | −300 |

Lesson: Beta loses on both sides. As handyman it overcharged (a = 150 > t), so its fraudulent claims were rightfully rejected. As insurer it set its limit too low (b = 90 < t), so it wrongfully rejected fair claims and paid 1.5a twice. Alpha and Delta charged fairly and set limits above t.

## Game setup
1. **Register** to obtain your key. It is unique and unchangeable. Don't share it outside the team: others could trade on your behalf.
2. **Get the cases:** download the folder from the shared Drive. It holds one encrypted `.zip` per case, plus a test case (case 0). With `starter_script.py` you can use the endpoint to check your requests are well formatted. The endpoint accepts any well-formatted JSON. Details in `API_HANDBOOK.md` (see [API_HANDBOOK.md](API_HANDBOOK.md)).

## Fair play
- **No cross-team collaboration.** Don't coordinate prices, limits or strategies with other teams, and don't share your analysis of a case.
- **No sharing keys or credentials.** Never submit on behalf of another team, and never let another team submit on yours.
- **No attacking the platform.** Don't try to get decryption keys before release, read other teams' submissions, extract the secret thresholds, or otherwise probe, overload or exploit the API and its infrastructure.
- Anything inside your own team is fair game: tooling, LLMs, manual work, domain research.

Cheating gets your team disqualified. If unsure, ask the organisers.

## How to win
- **70 %:** cumulative net payoff across all games, as shown on the leaderboard.
- **30 %:** presentation and method. Every team pitches and hands in a short write-up (max. 1 page) shortly before the challenge ends. Sound, well-founded and resourceful approaches beat brute force.

Details: [evaluation_criteria.md](evaluation_criteria.md).

## What you need
The starter script (Python, in `../starter/`) implements the flow for test case 0. You can use any language or framework. Environment variables: `TEAM_API_KEY` (the script prompts if unset) and `OPENAI_KEY`. Dependencies: Python packages `requests` and `openai`, plus 7-Zip, which the script calls to decrypt the archives.

- **Pixi (easy):** `pixi install` then `pixi run python starter_script.py`. The `pixi.toml` pulls in Python, both packages and 7-Zip.
- **Manual:** `pip install requests openai`, then install 7-Zip so `7z` is on PATH (macOS: `brew install p7zip`; Debian/Ubuntu: `sudo apt install p7zip-full`; Windows: 7-zip.org installer, add to PATH).

Decide on one person to run and submit the script: later submissions overwrite earlier ones. Think about how to schedule future runs, as new games may run throughout the tournament.

Leaderboard and upcoming games: https://c2f.public.quantco.cloud/leaderboard/

## Differences between this document and the deep-dive deck
- The windshield example uses different numbers: here Beta charges a = 150 (net Alpha +150, Delta +150, Beta −300). The deck's slide 5 has Beta at a = 120, b = 90 and nets of +30 / +150 / −180. Payoff rules are identical.
- This document states the cap precisely: **c ≥ 4t, with an absolute floor**, shared across teams.
- The schedule fields are still "TODO" here; the deck gives ~13 min rounds from 2 pm to 12 pm next day.
- Wrongful rejection is spelled out as: I pays 1.5a **and H gets 1.5a** (money moves between teams, zero-sum).
