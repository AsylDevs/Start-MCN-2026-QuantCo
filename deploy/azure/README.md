# Run the runner on Azure (instead of a laptop)

> We did **not** end up using Azure (subscription was read-only). The runner is hosted on Google Cloud: see [../README.md](../README.md) for the real setup and runbook. This file and its scripts are provider-neutral apart from the `az` commands.

One small Ubuntu VM runs `c2f.py run` as a systemd service: it survives reboots, restarts on crash, and doesn't sleep.
**Only one machine may run the daemon at a time** (later submissions overwrite earlier ones). Stop the local daemon before enabling this one.

## Where the keys go
| Where | File | Contents |
|---|---|---|
| On the Azure VM | `/etc/c2f/c2f.env` (root-owned, mode 600) | `TEAM_API_KEY=...` and `OPENAI_KEY=...` (one `KEY=value` per line, no quotes) |
| On your laptop (local runs only) | `.env` in the repo root (gitignored) | same two lines |

Never commit keys, paste them in chat, or put them in the VM's custom data or command history. Optional upgrade: Azure Key Vault + managed identity.
`c2f.py` currently uses one OpenAI key (`OPENAI_KEY`). A second key is not used yet; it would be useful as a fallback on rate limits (code change).

## Steps
1. Create the VM (costs money; a B2s is about a few dollars per day):
   ```bash
   az group create -n c2f-rg -l germanywestcentral
   az vm create -g c2f-rg -n c2f-vm --image Ubuntu2204 --size Standard_B2s \
     --admin-username azureuser --generate-ssh-keys --public-ip-sku Standard
   ```
   Close inbound ports except SSH (22), ideally restricted to your IP. The runner only makes outbound calls.
2. SSH in, run the setup script (use the branch that has the code you want):
   ```bash
   ssh azureuser@<vm-ip>
   curl -fsSL https://raw.githubusercontent.com/Larsters/Start-MCN-2026-QuantCo/<branch>/deploy/azure/setup_vm.sh -o setup_vm.sh
   bash setup_vm.sh https://github.com/Larsters/Start-MCN-2026-QuantCo.git <branch>
   ```
   (If the repo is private, clone with a deploy token or `gh auth login` on the VM.)
3. Put the keys in `/etc/c2f/c2f.env` (`sudo nano /etc/c2f/c2f.env`).
4. Copy the case zips (not in git, ~371 MB) from your laptop:
   ```bash
   scp cases/case_*.zip azureuser@<vm-ip>:/tmp/ && ssh azureuser@<vm-ip> 'sudo mv /tmp/case_*.zip /opt/c2f/cases/ && sudo chown c2f:c2f /opt/c2f/cases/*'
   ```
5. Smoke test, then start:
   ```bash
   sudo -u c2f bash -c 'set -a; . /etc/c2f/c2f.env; set +a; cd /opt/c2f && .venv/bin/python c2f.py game 0 --dry'
   sudo systemctl enable --now c2f
   journalctl -u c2f -f        # or: tail -f /var/log/c2f/daemon.log
   ```
6. Deploy a new version: `ssh` in, `sudo git -C /opt/c2f pull --ff-only && sudo systemctl restart c2f`. The daemon skips games already in `GAME_LOG.md`, so a restart mid-tournament won't replay them.

## Notes
- `GAME_LOG.md` is written on the VM. Pull it back (`scp`) or commit it from the VM when you want the team to see it.
- Clock: Ubuntu syncs time by default; the scheduler relies on it.
- Costs: the VM plus LLM calls. Delete the resource group when the hackathon ends: `az group delete -n c2f-rg`.
