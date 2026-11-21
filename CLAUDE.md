# Project rules

## HARD RULE: log every game
Every game attempt (submitted, dry run, or failed) MUST be recorded in `GAME_LOG.md`.
- `c2f.py` appends an entry automatically (`append_game_log`). Never remove or bypass this; any new code path that plays or submits a game must call it.
- After every game, check `daemon.log` and `GAME_LOG.md`. If an entry is missing or a game failed, add/fix the entry by hand with: game id, time, status, errors, a/b per line, and what you learned.
- Add observations (leaderboard rank/payoff, tuning changes to A_Q/B_Q, bugs) under the relevant game entry as bullet notes. Never delete past entries.
- Commit `GAME_LOG.md` along with code changes.

## Secrets
API keys live only in the gitignored `.env`. Never commit or print them.
