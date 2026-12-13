#!/usr/bin/env bash
# Scheduled, encrypted backup of the public demo (block D, D10; plan-system 8.5). Run by deploy/degron-backup.timer.
#
# 1. `ops/backup.py backup` (the one-command backup of plan-system 4.1: database dump + project files + manifest of
#    hashes; it stops api/worker for a consistent copy and starts them again);
# 2. one tar of that directory, encrypted with `age` to a PUBLIC key whose private half is NOT on the server, so a
#    stolen disk or backup bucket reveals nothing (accounts, password hashes and user sequences are inside);
# 3. optionally copied off the machine with rclone to a remote the operator configured (`rclone config`);
# 4. local copies older than DF_BACKUP_KEEP days are deleted.
#
# Settings come from /etc/degron-backup.env (root-only): DF_BACKUP_AGE_RECIPIENT (required, "age1…"),
# DF_BACKUP_DIR (default /var/backups/degron-footprint), DF_BACKUP_KEEP (days, default 7),
# DF_BACKUP_RCLONE_REMOTE (optional, e.g. "b2:degron-backups"). Nothing here sends data anywhere unless the operator
# sets that last variable.
set -euo pipefail
APP="$(cd "$(dirname "$0")/.." && pwd)"
: "${DF_BACKUP_AGE_RECIPIENT:?set DF_BACKUP_AGE_RECIPIENT (age public key) in /etc/degron-backup.env}"
DIR="${DF_BACKUP_DIR:-/var/backups/degron-footprint}"
KEEP="${DF_BACKUP_KEEP:-7}"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
umask 077
mkdir -p "$DIR"
RAW="$(mktemp -d "$DIR/raw-$STAMP.XXXX")"
trap 'rm -rf "$RAW"' EXIT
python3 "$APP/ops/backup.py" backup --project "${DF_BACKUP_PROJECT:-degron-footprint}" --out "$RAW"
OUT="$DIR/degron-footprint-$STAMP.tar.age"
tar -C "$RAW" -cf - . | age -r "$DF_BACKUP_AGE_RECIPIENT" -o "$OUT"
sha256sum "$OUT" > "$OUT.sha256"
if [ -n "${DF_BACKUP_RCLONE_REMOTE:-}" ]; then
  rclone copy --no-traverse "$OUT" "$DF_BACKUP_RCLONE_REMOTE"
  rclone copy --no-traverse "$OUT.sha256" "$DF_BACKUP_RCLONE_REMOTE"
fi
find "$DIR" -maxdepth 1 -name 'degron-footprint-*.tar.age*' -mtime +"$KEEP" -delete
echo "backup written: $OUT ($(du -h "$OUT" | cut -f1))"
