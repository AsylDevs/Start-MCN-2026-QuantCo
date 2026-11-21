#!/usr/bin/env bash
# Run as root by c2f-publish-logs.timer. Publishes the VM runner's game logs (GAME_LOG.md, DECISIONS.md, KEYS.md:
# case keys only, never API keys) to the separate private logs repo, so backtest.py / backtest_ev.py on any machine
# include the games the VM played. The VM's write key works ONLY for that repo (Host alias github-logs in
# ~c2f/.ssh/config); the code repo stays read-only for the VM.
set -euo pipefail
SRC=/opt/c2f
DST=/var/lib/c2f/vm-logs
URL=${C2F_LOGS_URL:-git@github-logs:Larsters/Start-MCN-2026-QuantCo-vm-logs.git}
g() { sudo -u c2f git -C "$DST" -c user.name=c2f-vm -c user.email=c2f-vm@localhost "$@"; }
log() { echo "[c2f-publish-logs $(date -u +%FT%TZ)] $*" >> /var/log/c2f/publish-logs.log; }

if [ ! -d "$DST/.git" ]; then
  install -d -o c2f -g c2f "$DST"
  sudo -u c2f git -C "$DST" init -q -b main
  g remote add origin "$URL"
  g fetch -q origin main 2>/dev/null && g reset -q --hard origin/main || true
fi
for f in GAME_LOG.md DECISIONS.md KEYS.md; do
  [ -f "$SRC/$f" ] && install -m 644 -o c2f -g c2f "$SRC/$f" "$DST/$f"
done
g add GAME_LOG.md DECISIONS.md KEYS.md 2>/dev/null || true
if g diff --cached --quiet; then exit 0; fi
last=$(grep -oE '^## Game [0-9]+' "$DST/GAME_LOG.md" | tail -1 | grep -oE '[0-9]+' || echo '?')
g commit -qm "VM logs through game $last"
if g push -q origin HEAD:main; then log "pushed (through game $last)"; else log "push failed (will retry)"; exit 1; fi
