#!/usr/bin/env python3
"""Deploy the working tree: record it as the backtest baseline, commit, and restart the daemon
(watchdog.sh respawns it within 2s) at a moment that cannot clash with a game window.
Usage: .venv/bin/python switch.py [model]"""
import datetime as dt, json, subprocess, sys, time, urllib.request, os
from pathlib import Path
os.chdir(Path(__file__).parent)
import c2f
# usage: switch.py [model]  - the model the RUNNER uses (the VM's OPENAI_MODEL), so backtest/deployed-<model>.json is the
# reference calib.py will look for; defaults to this machine's OPENAI_MODEL / c2f default. The runner's other env knobs
# (C2F_K_OTHER_BASE, C2F_K_INSPECT, ...) must be the same here too, or the replay's cfg will not equal run_cfg() there.
if len(sys.argv) > 1:
    os.environ["OPENAI_MODEL"] = sys.argv[1]
subprocess.run([".venv/bin/python", "backtest.py", "--save-deployed"], check=True)
while True:  # never restart within 3s before / 70s after a game start
    now = dt.datetime.now(dt.timezone.utc)
    busy = any(-3 <= (now - dt.datetime.fromisoformat(g["start_time"].replace("Z", "+00:00"))).total_seconds() < 70
               for g in c2f.list_games() if g["id"] != 0)
    if not busy: break
    time.sleep(1)
subprocess.run("git add -A . ':!cases' && git commit -qm 'Deploy: switch daemon to tested config' || true", shell=True)
subprocess.run(["pkill", "-f", "c2f.py run"])
pid = []
for _ in range(20):  # watchdog respawns within ~2s
    time.sleep(1)
    pid = subprocess.run(["pgrep", "-f", "c2f.py run"], capture_output=True, text=True).stdout.split()[:1]
    if pid: break
print("daemon running, pid", pid or "NOT RUNNING!")
