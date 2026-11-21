# QuantCo intro presentation, 21.11.26 (parsed)

Source: `Hackathon presentation 21.11.26.pdf` from the Drive pack (original in `docs/source/`). Marked "Strictly Confidential" on the slides.

## Who is here from QuantCo
Marvin Lob, Carolin Thomas, Simon Langer, Moritz Feik.

## About QuantCo
Expert player in AI, serving large enterprise clients and offering products across industries.
- **Basic facts:** founded 2016 by four Harvard and Stanford PhDs in Cambridge, MA; 260+ experts (AI/ML, software engineering, econometrics, product, business strategy and organisational transformation); offices in London, Zurich, Munich, Berlin, San Francisco, Boston and more.
- **Enterprise AI:**
  - Claims optimisation: claims optimisation and fraud detection suite; econometric optimisation and AI co-pilots to improve claims handler efficiency in health and P&C claims.
  - Pricing: AI pricing suite deployed with leading firms in insurance, online retail, tech and automotive.
- **Generative AI innovation:**
  - Predictive Health: based on unique data access, forecasts costly preventable health events.
  - Virdx: developing a physics-AI-based platform for virtual microscopy and cancer diagnostics from MRI scans.

## Claim to Fame (challenge slides)
"Price sharp. Detect fraud. Sixty seconds per case."

**One case, sixty seconds, every team at once**
1. A case drops: damage report, policy, an invoice without prices, and photos.
2. You price it: read, and send charge price and acceptance limit for every item to the API.
3. Everyone plays everyone: your prices meet every other team's.

Build it your way: document parsing, LLMs, price models, game theory. To win: most money plus the best approach. Prize: AirPods and merch.

**You play both sides of every insurance claim**
- The handyman sets charge price a: bill each invoice line as high as you dare, but stay at or below its fair value, or the insurer rejects you and you earn nothing.
- The insurer sets acceptance limit b: pay the fair invoices, reject the inflated ones. Wrongly rejecting a fair price costs 1.5× that price, paid to the other team.
- Hidden fair value t: nobody knows it, everybody bets on it. Fair zone a ≤ t (insurer should pay), fraud zone a > t (insurer should reject).
- "Find t and you win on both sides. Miss it and you pay twice."
- Deep dive session: 11 am – 12 pm, room 1200.
