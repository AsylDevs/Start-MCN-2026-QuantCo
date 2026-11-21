#!/usr/bin/env bash
# Run as root by c2f-update.timer (every minute). Keeps /opt/c2f on origin/main:
# fetch main; if it moved, merge it (game logs written on the VM are kept via union merge,
# code always comes from main) and restart the c2f service, but never inside a game window.
set -euo pipefail
REPO=/opt/c2f; BRANCH=main
g() { sudo -u c2f git -C "$REPO" -c user.name=c2f-vm -c user.email=c2f-vm@localhost "$@"; }
log() { echo "[c2f-update $(date -u +%FT%TZ)] $*" >> /var/log/c2f/update.log; }

g fetch -q origin "$BRANCH"
if g merge-base --is-ancestor "origin/$BRANCH" HEAD; then exit 0; fi   # already has main

# never restart from 3 s before to 70 s after a game start (same rule as switch.py)
if [ "$(systemctl is-active c2f || true)" = active ]; then
  busy=$(cd "$REPO" && .venv/bin/python - <<'PY'
import datetime as dt, sys
sys.path.insert(0, "."); import c2f
now = dt.datetime.now(dt.timezone.utc)
print(int(any(-3 <= (now - dt.datetime.fromisoformat(g["start_time"].replace("Z", "+00:00"))).total_seconds() < 70
              for g in c2f.list_games() if g["id"] != 0)))
PY
) || busy=1
  if [ "$busy" != 0 ]; then log "main moved but a game window is open; retry next minute"; exit 0; fi
fi

# keep a copy of the VM-written logs, commit them locally, then merge main (union merge for logs)
mkdir -p /var/lib/c2f/log-backups
tar czf "/var/lib/c2f/log-backups/$(date -u +%Y%m%dT%H%M%SZ).tgz" -C "$REPO" GAME_LOG.md DECISIONS.md KEYS.md 2>/dev/null || true
g add GAME_LOG.md DECISIONS.md KEYS.md 2>/dev/null || true
g diff --cached --quiet || g commit -qm "VM game logs"
old=$(g rev-parse --short HEAD)
if ! g merge -q --no-edit "origin/$BRANCH"; then
  g merge --abort || true
  log "merge failed; resetting to origin/$BRANCH (logs backed up in /var/lib/c2f/log-backups)"
  g reset -q --hard "origin/$BRANCH"
fi
[ -f "$REPO/requirements.txt" ] && sudo -u c2f "$REPO/.venv/bin/pip" install -q -r "$REPO/requirements.txt"
log "updated $old -> $(g rev-parse --short origin/$BRANCH); restarting c2f if it is enabled"
if systemctl is-enabled -q c2f; then systemctl restart c2f; fi
