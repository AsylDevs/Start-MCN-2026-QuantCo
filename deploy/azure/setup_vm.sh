#!/usr/bin/env bash
# Run ON the Azure VM (Ubuntu 22.04/24.04) as a sudo-capable user. Idempotent.
# Usage: bash setup_vm.sh https://github.com/Larsters/Start-MCN-2026-QuantCo.git [branch]
set -euo pipefail
REPO="${1:?repo url}"; BRANCH="${2:-main}"
HERE="$(cd "$(dirname "$0")" && pwd)"  # the service file is taken from next to this script (works even if the branch lacks it)

sudo apt-get update -y
sudo apt-get install -y git python3-venv p7zip-full
id c2f >/dev/null 2>&1 || sudo useradd --system --create-home --shell /usr/sbin/nologin c2f

if [ ! -d /opt/c2f/.git ]; then sudo git clone "$REPO" /opt/c2f; fi
sudo git -C /opt/c2f fetch origin
sudo git -C /opt/c2f checkout "$BRANCH"
sudo git -C /opt/c2f pull --ff-only origin "$BRANCH"
sudo mkdir -p /opt/c2f/cases /var/log/c2f /etc/c2f
sudo chown -R c2f:c2f /opt/c2f /var/log/c2f

sudo -u c2f python3 -m venv /opt/c2f/.venv
if [ -f /opt/c2f/requirements.txt ]; then
  sudo -u c2f /opt/c2f/.venv/bin/pip install -q -r /opt/c2f/requirements.txt
else
  sudo -u c2f /opt/c2f/.venv/bin/pip install -q requests openai pypdf
fi

if [ ! -f /etc/c2f/c2f.env ]; then
  sudo install -m 600 -o root -g root /dev/null /etc/c2f/c2f.env
  echo "Created EMPTY /etc/c2f/c2f.env. Edit it now: sudo nano /etc/c2f/c2f.env"
  echo "  TEAM_API_KEY=...   OPENAI_KEY=..."
fi
sudo cp "$HERE/c2f.service" /etc/systemd/system/c2f.service
for u in c2f-update c2f-publish-logs; do  # auto-pull main between games; publish game logs to the logs repo
  sudo install -m 755 "$HERE/$u.sh" /usr/local/sbin/$u
  sudo cp "$HERE/$u.service" "$HERE/$u.timer" /etc/systemd/system/
done
printf "GAME_LOG.md merge=union\nDECISIONS.md merge=union\nKEYS.md merge=union\n" | sudo -u c2f tee /opt/c2f/.git/info/attributes >/dev/null
sudo systemctl daemon-reload
sudo systemctl enable --now c2f-update.timer
echo "Log publishing needs a WRITE deploy key for the logs repo only: ssh-keygen -f ~c2f/.ssh/id_logs, Host alias"
echo "github-logs in ~c2f/.ssh/config, key added to Start-MCN-2026-QuantCo-vm-logs; then: sudo systemctl enable --now c2f-publish-logs.timer"
echo "Next: copy case zips to /opt/c2f/cases, fill /etc/c2f/c2f.env, then: sudo systemctl enable --now c2f"
