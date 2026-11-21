#!/bin/bash
# Keeps the c2f daemon alive: if no `c2f.py run` process exists, start one (checked every 2s).
cd "$(dirname "$0")"
while true; do
  if ! pgrep -f "c2f.py run" >/dev/null; then
    echo "[watchdog $(date -u +%H:%M:%S)] daemon missing, restarting" >> daemon.log
    nohup caffeinate -i .venv/bin/python -u c2f.py run >> daemon.log 2>&1 &
  fi
  sleep 2
done
