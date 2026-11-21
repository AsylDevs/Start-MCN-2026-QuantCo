# Project rules

## HARD RULE: log every game
Every game attempt (submitted, dry run, or failed) MUST be recorded in `GAME_LOG.md`.
- `c2f.py` appends an entry automatically (`append_game_log`). Never remove or bypass this; any new code path that plays or submits a game must call it.
- After every game, check `daemon.log` and `GAME_LOG.md`. If an entry is missing or a game failed, add/fix the entry by hand with: game id, time, status, errors, a/b per line, and what you learned.
- Add observations (leaderboard rank/payoff, tuning changes to A_Q/B_Q, bugs) under the relevant game entry as bullet notes. Never delete past entries.
- Commit `GAME_LOG.md` along with code changes.

## Secrets
API keys live only in the gitignored `.env`. Never commit or print them.

## HARD RULE: record every case key
Every case decryption key we obtain (any game, including 0) MUST be stored in `KEYS.md` (one row per game). `c2f.py` does this inside `get_key` via `record_key`; if a key is ever fetched another way, add its row by hand. Commit `KEYS.md` so teammates can run `./extract_latest.py` (newest game) or `./extract_latest.py N` without an API key. KEYS.md holds case keys only, never the team API key or OpenAI key.

## HARD RULE: log every decision
Every decision taken for a game (settings, pricing choices per line, manual overrides, resubmits, model/parameter/code changes and why) MUST be recorded in `DECISIONS.md` under that game. `c2f.py` writes the automatic part (`append_decisions`); add manual decisions by hand right when you take them. Commit it with the code. Never delete entries.
