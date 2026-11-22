# Where and how the runner is hosted

The runner (`c2f.py run`) is a long-running daemon: it polls the game list, and for every game fetches the key, decrypts the case, calls the LLM, prices each line and submits a and b within the one-minute window. It makes outbound calls only, so any small always-on Linux VM works.

**What we actually use: Google Cloud (Compute Engine).** The files in `azure/` are the same setup, written first for Azure; our Azure subscription was in a "Warned" (read-only) state, so Azure was never used. `azure/c2f.service` and `azure/setup_vm.sh` are provider-neutral and are what the GCP VM runs.

## Current setup (2026-11-21)
| Item | Value |
|---|---|
| Project | `c2f-alpha-71008` (new, created for this event, billed to the owner's billing account) |
| VM | `c2f-vm`, `e2-small`, zone `europe-west3-b` (Frankfurt), Ubuntu 22.04, 20 GB disk, ephemeral external IP (`gcloud compute instances list`) |
| Code | `/opt/c2f`, a clone of this repo's `main`, owned by the `c2f` system user; Python venv in `/opt/c2f/.venv` |
| Cases | `/opt/c2f/cases/case_NNN.zip` (101 zips, copied from the Drive pack; not in git) |
| Secrets | `/etc/c2f/c2f.env`, root-owned, mode 600: `TEAM_API_KEY` and `OPENAI_API_KEY` (or `OPENAI_KEY`), one `NAME=value` per line, **no quotes or spaces** |
| Service | systemd unit `c2f` (restarts on crash, starts on boot). Logs: `/var/log/c2f/daemon.log` and `journalctl -u c2f` |
| Game logs | `GAME_LOG.md`, `DECISIONS.md`, `KEYS.md` are written inside `/opt/c2f` on the VM, not pushed to GitHub |
| Status when this was written | VM running, **service stopped and disabled** (turned off on purpose), `main` at `909c95a` (PR #3 not merged yet) |

A dry-run of game 0 on the VM worked end to end (key, decrypt, LLM, pricing) in about 10 s.

## How code reaches the VM (today: manually)
Pushing to `main` does **not** update the VM. The VM keeps the version it last pulled. To deploy:
```bash
G="--project=c2f-alpha-71008 --zone=europe-west3-b --account=<owner account>"
gcloud compute ssh c2f-vm $G --command 'sudo -u c2f git -C /opt/c2f pull --ff-only origin main && sudo systemctl restart c2f'
```
- Use `sudo -u c2f git ...`: plain `sudo git` fails with "dubious ownership" because the repo is owned by `c2f`.
- **Never restart during a game window** (the first 60 s of a game). Games start about every 13 minutes; check the schedule at `c2f.public.quantco.cloud/leaderboard`. A restart mid-round can lose a submission.
- `main` should only receive code that passed `python bench/eval_gate.py` and `python -m pytest tests` (the `gate` workflow). Anyone who can push to `main` can change what runs with our API keys, so keep `main` protected and reviewed.
- Possible automation (not set up): a timer on the VM that fetches `main` every minute and pulls + restarts only between games.

## Jobs on the VM (systemd)
| Unit | What it does | Log |
|---|---|---|
| `c2f` | the runner (`c2f.py run`); env pinned in `/etc/systemd/system/c2f.service` (since 2026-11-21 19:03 UTC: `OPENAI_MODEL=gpt-5.6-luna`, `C2F_CALIB=0`) | `/var/log/c2f/daemon.log` |
| `c2f-update.timer` (1 min) | `deploy/azure/c2f-update.sh`: fetch `main`, merge it (union merge for the game logs), `pip install`, restart `c2f`, never from 3 s before to 70 s after a game start | `/var/log/c2f/update.log` |
| `c2f-publish-logs.timer` (2 min) | `deploy/azure/c2f-publish-logs.sh`: push the VM's `GAME_LOG.md`, `DECISIONS.md`, `KEYS.md` to the private repo `Larsters/Start-MCN-2026-QuantCo-vm-logs` | `/var/log/c2f/publish-logs.log` |

Access: the VM reads the code repo with a read-only deploy key and writes only the logs repo (its own write key, SSH host alias `github-logs`). `main` cannot be branch-protected on this plan, so the VM never gets write access to the code repo.

`backtest.py` and `backtest_ev.py` fetch the logs repo on every run (into `refs/c2f/vm-logs`) and merge its game entries with `GAME_LOG.md`, so evaluations include games the VM played after the last merge to main. Without access to the logs repo they warn and use what they have. Override with `C2F_VM_LOGS="<url> <branch>"`, or `C2F_NO_VM_LOGS=1` to turn it off.

## Operating it
```bash
G="--project=c2f-alpha-71008 --zone=europe-west3-b --account=<owner account>"
gcloud compute ssh c2f-vm $G --command 'systemctl is-active c2f; sudo tail -30 /var/log/c2f/daemon.log'     # status + log
gcloud compute ssh c2f-vm $G --command 'sudo systemctl enable --now c2f'                                      # START submitting
gcloud compute ssh c2f-vm $G --command 'sudo systemctl disable --now c2f'                                     # STOP submitting
gcloud compute ssh c2f-vm $G --command "cd /opt/c2f && sudo systemd-run --quiet --wait --pipe --uid=c2f --property=EnvironmentFile=/etc/c2f/c2f.env --property=WorkingDirectory=/opt/c2f /opt/c2f/.venv/bin/python -u c2f.py game 0 --dry"   # dry-run game 0
gcloud compute instances stop c2f-vm $G     # power the VM off (stops compute billing); `start` brings it back
```
**Run exactly one runner at a time.** If the VM service is on, stop any daemon on a laptop (and the other way round): both would submit, double the LLM cost, and overwrite each other. A missed round costs far more than a cheap VM (a defaulting team loses roughly 2-15k per game).

## Secrets: how they got there, and rules
- Keys were never pasted into chat or committed. The owner copied a local gitignored `.env` to the VM with `gcloud compute scp`, then moved it into `/etc/c2f/c2f.env` with `sudo install -m 600 -o root -g root`.
- Verify the file without printing it: `sudo systemd-run --quiet --wait --pipe --property=EnvironmentFile=/etc/c2f/c2f.env /usr/bin/env | awk -F= '/^(TEAM_API_KEY|OPENAI)/{print $1, length($0)-length($1)-1}'` (name and length only).
- An OpenAI key that was ever pasted into a chat or document should be rotated.

## Gotchas we hit
- macOS `unzip` can't open the AES case zips or the en-dash filename in the Drive pack: use `ditto -x -k` or 7-Zip on the VM (`p7zip-full` is installed by the setup script).
- `gcloud` may default to a different Google account than the one that owns the project; pass `--account=...` explicitly (a copy to the VM failed silently-ish before that).
- `gcloud compute ssh --command` stops waiting after 120 s in some shells; long jobs (the setup script, the 371 MB case upload) should run in the background.
- `requirements.txt` is not on `main` until PR #3 merges; the setup script falls back to `pip install requests openai pypdf`.

## Rebuild from scratch
```bash
gcloud projects create <new-id> && gcloud billing projects link <new-id> --billing-account=<id>
gcloud services enable compute.googleapis.com --project=<new-id>
gcloud compute instances create c2f-vm --project=<new-id> --zone=europe-west3-b --machine-type=e2-small \
  --image-family=ubuntu-2204-lts --image-project=ubuntu-os-cloud --boot-disk-size=20GB
gcloud compute scp deploy/azure/c2f.service deploy/azure/setup_vm.sh c2f-vm:~ --project=<new-id> --zone=europe-west3-b
gcloud compute ssh c2f-vm --project=<new-id> --zone=europe-west3-b --command 'bash setup_vm.sh https://github.com/Larsters/Start-MCN-2026-QuantCo.git main'
# then copy cases/*.zip to /opt/c2f/cases, put secrets in /etc/c2f/c2f.env, dry-run game 0, enable the service
```

## Cost and teardown
`e2-small` is about a few cents per hour. When the hackathon ends: `gcloud projects delete c2f-alpha-71008` removes the VM, disk and project in one step (30-day recovery window).

## Temporary GPT-6 Luna profile

The VM trial starting with game 96 uses one combined prompt and two parallel
GPT-6 Luna samples. The first response can produce an early submission. The
final submission aggregates the available samples. Charges use the 0.30
quantile and review limits use the 0.40 quantile. The early non-device price
scale is 0.70. The profile disables split pricing, itemisation, the
mixed-model ensemble, specialist pricing, calibration and late resubmit pulses.

The checked-in profile and systemd drop-in are opt-in. To reproduce the trial
on the VM, run the following from the repository root between rounds, at
least 70 seconds after the last start and with time before the next start.

```sh
sudo install -m 600 deploy/simple-luna-trial.env /etc/c2f/simple-luna-trial.env
sudo install -D -m 644 deploy/simple-luna-trial.conf /etc/systemd/system/c2f.service.d/90-simple-luna-trial.conf
sudo systemctl daemon-reload
sudo systemctl restart c2f
systemctl is-active c2f
```

Verify the configured model and sample count in the next final game log.
The game 0 dry run on the VM returned four lines in 7.6 seconds. It verified
the execution path and made no submission. The live verdict comes from
settled rounds.

To restore the underlying VM profile, remove only the trial drop-in between
rounds, reload systemd and restart the runner.

```sh
sudo rm /etc/systemd/system/c2f.service.d/90-simple-luna-trial.conf
sudo systemctl daemon-reload
sudo systemctl restart c2f
systemctl is-active c2f
```

### Insurer limit audit

`OPENAI_MODEL=gpt-6-luna python3 review_limit_shadow.py 98 /path/to/case_098 --save-audit /tmp/audit-98.json`
runs the standalone evidence audit and compares its results with the live
quotes and settled cash bounds. The audit never changes the live service.
The initial three draws on games 96–98 changed no limits. A matching excerpt
verifies the text exists. The model still has to interpret it correctly.
