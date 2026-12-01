# Deploying the public demo — Degron Footprint

Block D of the thesis software (plan-system groups 8–9; D-S1 scope change of 29 Nov 2026,
[scope-change-2026-11-29.md](scope-change-2026-11-29.md)). Written 30 Nov 2026 for a person doing this for the first
time on a new account. **Every step that creates an account, a machine, a domain, a mail service or a cost is done by
the operator (Trọng), not by an assistant** (R-12). The local installation (INSTALL.md) is unaffected by anything here.

What you get: one small server running the same Docker images as the local installation, in the **accounts mode**
(`DF_AUTH_MODE=accounts`), behind Caddy with automatic HTTPS, serving the fast `m3-ext4.0-platt-v1` model by default
(LoRA-D not served, [serving-decision-2026-11-30-public.md](app/serving-decision-2026-11-30-public.md)). Only ports 80
and 443 face the internet; administration is reached through an SSH tunnel.

**Do not open the site to the public before** the checks of §8 pass on the server. The software checks (D2–D6) passed
on 30 Nov 2026 ([acceptance-system-2026-11-30.md](app/acceptance-system-2026-11-30.md)).

## 0. What you need

| Item | Notes |
| --- | --- |
| A cloud account | Recommended: Oracle Cloud **Always Free**, one Ampere A1 VM, 2 OCPU / 12 GB ([deploy-options-2026-11-30.md](deploy-options-2026-11-30.md)). Re-read the provider's free-tier page on the day you sign up — the A1 allowance was cut in August 2026 |
| A domain name (or subdomain) | You need to create one DNS `A` record. A free subdomain service works if it supports `A` records |
| An SMTP account | For verification, password-reset and notice e-mails (Q8). Any provider that gives SMTP host, port, user, password and lets you send from your domain |
| On your laptop | `ssh`, `rsync`, `age` (for backups: `age-keygen`), this repository with `data/` present |
| Time | About two hours the first time, most of it waiting for the build and the ETL |

## 1. Create the account and protect yourself from charges

1. Sign up for Oracle Cloud Free Tier. Choose your **home region** carefully: Always Free A1 capacity is per region
   and the home region cannot be changed later.
2. **Do not upgrade to Pay As You Go.** Always Free resources stay free on a Free Tier account; anything that needs
   an upgrade is outside this plan.
3. Billing safety net (do it now, before creating anything): *Billing & Cost Management → Budgets → Create budget*,
   scope the whole tenancy, amount the smallest your currency allows, with an alert rule at 1 % of actual spend to
   your e-mail. Take a screenshot of the budget page — it is part of the evidence for plan-system 8.5.
4. Write down today's date and the free-tier terms you read; the demo runs **until the free tier ends** (D-S1).

## 2. Create the server

1. *Compute → Instances → Create instance*: image **Ubuntu 24.04 (aarch64)**, shape **VM.Standard.A1.Flex** with
   **2 OCPU and 12 GB** — not more, or the instance can be disabled. Boot volume **100 GB** (inside the 200 GB free).
2. Add your SSH public key. Note the public IP address.
3. Networking: in the subnet's security list (or a network security group) allow inbound **TCP 22 from your own IP
   only**, **TCP 80 and 443 from anywhere**. Nothing else. Outbound: allow all (the server must reach your SMTP host
   on 587/465 and Let's Encrypt).
4. On the server: `sudo apt update && sudo apt -y upgrade && sudo apt -y install docker.io docker-compose-v2 git age ufw`
   (Ubuntu's packages are fine; or Docker's own repository). Add yourself to the `docker` group and log in again.
5. Host firewall, as a second layer: `sudo ufw allow from <your-ip> to any port 22 proto tcp && sudo ufw allow 80/tcp && sudo ufw allow 443/tcp && sudo ufw enable`.
   Note: Docker publishes ports through iptables and can bypass ufw; the compose files publish only 80/443 publicly
   and 8080 on 127.0.0.1, which is what you want.

## 3. DNS

Create an `A` record for your name (for example `degron.example.org`) pointing at the server's public IP. Wait until
`dig +short degron.example.org` on your laptop prints that IP. Caddy cannot get a certificate before.

## 4. Code and reference data

The repository is private and the data under `data/` is not in git. Copy only what the server needs, from your laptop:

```bash
rsync -a --exclude 'data' --exclude '.venv*' --exclude 'node_modules' --exclude 'output' ./ ubuntu@<ip>:/opt/degron/
```

```bash
rsync -a --relative \
  data/raw/human-reviewed-2026-10-12.fasta.gz data/raw/uniprot-features-2026-11-23 data/raw/alphafold-2026-11-23 \
  data/raw/clinvar/variant_summary.txt.gz data/interim/gps-peptidome-rep1.tsv \
  data/processed/learning-curve-sat-ext4.0.npz data/processed/calibration-p6-model.npz \
  data/processed/lora-d-serving-v1 data/README.md \
  ubuntu@<ip>:/opt/degron/
```

About 650 MB (ClinVar is 435 MB). Every file is checked against its SHA-256 by the ETL (`etl/sources.yaml`), so a
damaged copy is refused rather than loaded. **Do not copy a backup of your local installation**: it contains your
own projects. The public database starts empty of user data and is filled by the ETL only.

The `research/` files the ETL reads (model results and the R3 gate) come with the first `rsync`.

## 5. Configuration

On the server, in `/opt/degron/system/app`:

```bash
cp .env.example .env && chmod 600 .env
python3 -c "import secrets; print(secrets.token_urlsafe(24))"   # paste as POSTGRES_PASSWORD
```

Edit `.env`:

| Variable | Value |
| --- | --- |
| `POSTGRES_PASSWORD` | the random value above |
| `SITE_ADDRESS` | your domain, e.g. `degron.example.org` |
| `DF_MAIL_FROM`, `DF_SMTP_HOST`, `DF_SMTP_PORT`, `DF_SMTP_USERNAME`, `DF_SMTP_PASSWORD`, `DF_SMTP_STARTTLS` | from your SMTP provider |
| `DF_DEMO_TILES` | the guest sample tiles, e.g. `["A6NMZ7:28","P04637:11","P60484:5"]` — pick 3–5 tiles measured in domain |
| `DF_MAX_ACCOUNTS` | the account cap (Q9), default 50 |
| `DF_QUOTA_*` | default per-account limits; the administrator can change them later in the interface |
| `TOPIC_DIR` | `../..` (the `/opt/degron` checkout) |

Leave `WITH_LORA` and `DF_DEFAULT_MODEL_ID` as they are: `compose.public.yml` fixes the image (no PyTorch) and the
default model itself. Never commit `.env`.

## 6. Build, load the reference data, start

```bash
cd /opt/degron/system/app
alias dcp='docker compose -f docker-compose.yml -f compose.public.yml'
dcp build                                   # native arm64 build on the A1 machine, ~10–20 min
dcp --profile tools run --rm etl            # fills PostgreSQL and the model volume, ~15–30 min
dcp up -d --wait                            # db, api, worker, web, caddy
dcp logs caddy | grep -i certificate        # Caddy obtained the certificate
```

The image is built on the server itself, so nothing is pushed to a registry.

Create the first administrator (the password is asked twice and never appears in the shell history):

```bash
dcp exec api python -m api.admin_cli create-admin --email you@example.org --display-name "Your name"
```

## 7. Administration through an SSH tunnel

`/v1/admin*` is refused at the public entry point (403). To use the Admin page:

```bash
ssh -N -L 8080:127.0.0.1:8080 ubuntu@<ip>
```

Then open `http://localhost:8080/admin` on your laptop and sign in with the administrator account. From there: lock or
unlock accounts, change roles and limits, issue a one-time reset code when e-mail cannot reach someone, read the audit
log. The administrator sees counts and states only, never project contents.

## 8. Check before you announce the address (this is D11)

Run from your laptop and send the outputs back:

```bash
curl -sI http://<domain>/ | head -3                       # 308 to https
curl -sI https://<domain>/ | grep -iE 'strict-transport|content-security|permissions-policy|x-content-type'
curl -s -o /dev/null -w '%{http_code}\n' https://<domain>/v1/admin/status    # 403
curl -s https://<domain>/healthz                          # default_model_id m3-ext4.0-platt-v1
nmap -Pn -p 1-10000 <ip>                                  # only 22 (your IP), 80, 443
```

Then the assistant runs the real-backend end-to-end suite against the domain (`E2E_REAL=1 E2E_BASE_URL=https://<domain>`,
a test account you create and pass in environment variables, never in the repository), the access matrix over HTTPS and
a latency measurement, and writes `system/app/acceptance-deploy-<date>.md`. **Until that record exists, nothing may say
the demo "is deployed".**

## 9. Backups

1. On your **laptop**: `age-keygen -o degron-backup.key` — keep this file off the server (password manager, encrypted
   disk). It prints the public key `age1…`.
2. On the server, as root: write `/etc/degron-backup.env` (mode 600):
   ```
   DF_BACKUP_AGE_RECIPIENT=age1...your public key...
   DF_BACKUP_DIR=/var/backups/degron-footprint
   DF_BACKUP_KEEP=7
   # DF_BACKUP_RCLONE_REMOTE=remote:bucket   # optional, after `rclone config`; free object storage of your choice
   ```
3. Install the timer: `sudo cp deploy/degron-backup.{service,timer} /etc/systemd/system/ && sudo systemctl daemon-reload && sudo systemctl enable --now degron-backup.timer`.
   Run once now: `sudo systemctl start degron-backup.service && journalctl -u degron-backup -n 20`.
4. **Test a restore on another machine** (plan-system 8.5) before you rely on it: copy one `.tar.age` and your key,
   `age -d -i degron-backup.key backup.tar.age | tar -x -C restore/`, start a fresh stack there and
   `python3 ops/backup.py restore restore/ --project <name>`. The restore checks every hash and the schema first.

A backup holds accounts (e-mail addresses, password hashes) and user sequences: treat it like the server itself.

## 10. Updates and rollback

```bash
cd /opt/degron/system/app
docker tag degron-footprint/backend:public degron-footprint/backend:public-prev    # keep the running image
docker tag degron-footprint/web degron-footprint/web:prev
sudo systemctl start degron-backup.service                                          # backup first, always
# copy the new code from your laptop (rsync as in §4), then:
dcp build && dcp up -d --wait
curl -s https://<domain>/healthz
```

The API applies database migrations when it starts. Rollback: retag the `-prev` images, `dcp up -d`, and if a
migration ran, restore the backup taken just before (`ops/backup.py restore`, which refuses a schema mismatch and asks
before overwriting).

## 11. Inactive accounts and data retention

The API deletes an account unused for 30 days, after an e-mail notice 5 days before (members of its shared projects
are told too); unconfirmed registrations are removed after 30 days; administrator accounts are never removed by this
rule. This is what the privacy page promises (D-S1 Q6). Nothing to configure.

## 12. Removing everything (so nothing can ever be charged)

1. Take a final backup if you want to keep anything; then `dcp down -v` on the server (deletes the containers **and
   the volumes**, i.e. every account and project).
2. In the Oracle console: terminate the instance and **tick "delete the attached boot volume"**; delete any block
   volume, volume backup, reserved public IP and custom image you made.
3. Delete the DNS record; cancel or delete the SMTP account and its API keys; delete the backup bucket if you made one.
4. Check *Billing → Cost analysis* shows nothing running, keep the budget alert until the next billing period, then
   close the cloud account if you no longer need it.
5. Destroy the `age` private key if the backups are gone.
