# Handoff: START Hack Munich 2026, QuantCo "Claim to Fame"

Written 2026-11-21 ~15:20 for the next agent. Read README.md for run steps.

## The event
- START Hack League Munich 2026. Team's allocated case: **QuantCo: Claim to Fame**
  (https://app.hackleague.org/events/start/cases).
- Materials: Drive folder https://drive.google.com/drive/folders/12jKbZr6TAxk0pXZUO9q8u0_LP-VvpZ6O
  (GAME_DESCRIPTION.pdf, deep-dive deck, starter_script.py, Cases/ with case_000..case_100.zip).
- **Leaderboard (public):** https://c2f.public.quantco.cloud/leaderboard/
  tabs: Standings (income/costs/net), Performance, Games (net per game), Matchup,
  Transactions (per game+team: item, issuer, reviewer, accepted, amount).
- Rounds: every 13 min, 2 pm 21 Nov to 12 pm 22 Nov. 60 s per round to submit.
- Scoring: 70 % cumulative net on leaderboard, 30 % one-page write-up + pitch (method quality).
- Fair play: no cross-team collusion, no sharing keys, no probing/attacking the API.
- Help: QuantCo on Discord (Marvin, Moritz, Simon).

## Game rules (short)
Per invoice line, submit charge price `a` (as handyman) and acceptance limit `b` (as insurer),
both as **gross line total incl. VAT**. Secret fair value t (t = 0 if not covered / unrelated).
- a <= t, accepted: I pays a. a <= t, rejected: I pays 1.5a. a > t, accepted: I pays min(a, c), c >= 4t.
  a > t, rejected: nothing. Missing a round = b = 0 = pay 1.5a on every fair charge.
API: GET /api/games/list, GET /api/games/{id}/key, PUT /api/games/{id}/submissions
with header X-API-Key and body [{"index":1,"charge_price":..,"acceptance_limit":..}]. Game 0 = permanent test.

## State of this repo (C:\Users\asylb\Downloads\claim_to_fame, branch claim-to-fame-bot)
- `bot.py`: run / test / offline modes. Polls games, fetches key, decrypts (7-Zip if present,
  else pyzipper; 7-Zip is NOT installed on this PC), loads policy/description/invoice PDF/images,
  calls OpenAI (gpt-4.1 main + gpt-4.1-mini fast, in parallel, fast submitted first, main overwrites),
  converts to prices via `pricing.py`, submits, logs everything to `runs/`.
- `pricing.py`: b = quantile q=(p_valid-2/3)/p_valid of LogNormal(t); b=0 if p_valid<=2/3.
  a = argmax a*P(t>=a) (~0.75x mid at sigma 0.3); a=0 when p_valid<0.5 if HONEST=1.
- `test_pricing.py`: 6 tests, pass. Mocked full round passed (decrypt -> LLM stub -> submit stub).
- `cases/`: all 101 zips (gitignored, 388 MB).
- NOT yet verified: real OpenAI call (the OPENAI_API_KEY on this PC returned 401 invalid),
  real API calls (no TEAM_API_KEY yet), game-id -> case_XXX.zip mapping (assumed case_{id:03d}).

## Open TODOs (priority order)
1. Get TEAM_API_KEY (register team on platform) and the hackathon-provided GPT key
   (organisers gave GPT credits). Set env vars, run `python bot.py test`, check the printed
   game JSON for how games map to case files; fix `find_case_zip` if needed.
2. Start `python bot.py run` on one always-on machine (only one submitter per team). Keep the PC awake.
3. Calibrate: after rounds, compare our a/b to the Transactions tab; tune sigma / HONEST / prompt.
4. **Dashboard of our metrics, hosted on Vercel** (user request). Inputs:
   - "Larster's GitHub" (teammate repo, URL not yet provided: ask user) to be used as the base.
   - "Navneet's pipeline" (teammate, URL not yet provided: ask user) to be checked/integrated.
   - Data sources: leaderboard site (public), our `runs/` folder (per round: game.json,
     assessment_*.json with line-level reasoning, submitted_*.json).
   - Quick path: static Next.js/HTML page + JSON exported from runs/, deploy with Vercel
     (Vercel MCP connector is available in this Claude setup).
5. One-page write-up: method section already in README.md.

## User preferences for this work
- User is low on Claude usage credits: keep agent turns lean, delegate bulk/LLM-heavy work
  (case analysis, write-up drafts, data crunching) to the OpenAI API using the hackathon GPT credits.
- Commit work to a separate git branch (this repo: `claim-to-fame-bot`). No remote configured
  yet; push once the user gives the team GitHub repo.
- Never commit keys, `runs/` (contains decryption keys), or `cases/`.

## UPDATE 21 Nov ~15:45 (supersedes the TODO list above)
- The team already has a live bot: **`c2f.py` on branch `navneet-pipeline`** of
  https://github.com/Larsters/Start-MCN-2026-QuantCo (same EV strategy, 3 LLM samples, backtest.py,
  calibrate.py, GAME_LOG.md / DECISIONS.md / KEYS.md hard rules in CLAUDE.md). Our team name is **alpha**
  (#2 after 7 games). `asyl-bot/` is a standalone alternative; do not run two submitters at once.
- Branch **`claim-to-fame-dashboard`** adds `web/`: static `index.html` (Chart.js) + Vercel function
  `api/lb.js` that proxies the public leaderboard API (`/leaderboard/api/{standings,matrix,performance,
  matchup,games,transactions}`; upstream has no CORS). Shows rank, net, income/costs, accept rates,
  fraud paid, penalties, net per game, cumulative vs top 5, standings, net per opponent. No keys used.
- Vercel deploy: project name `c2f-alpha-dashboard`, team `team_dOHHgdmBoakazZVw5tJvgUx9`
  (asylbekbug-gmailcoms-projects). First attempt failed 403 until the user approves team access via
  the Vercel MCP `authorize_team_access` link; then retry `create_deployment` with files from `web/`,
  `package.json` = {"type":"module"}, framework null, target production.
- Next ideas: add our own per-line view (join `runs/`/GAME_LOG.md data with /transactions), feed
  CALIBRATION.md bias into pricing, draft the one-page write-up with GPT (hackathon credits).

## Dashboard is LIVE
- https://c2f-alpha-dashboard.vercel.app (Vercel project asylbekbug-gmailcoms-projects/c2f-alpha-dashboard,
  deployed by the user from a clone of `web/` into GitHub AsylDevs/c2f-alpha-dashboard; push there to redeploy).
- Verified: page 200, /api/lb standings + performance return live data.
