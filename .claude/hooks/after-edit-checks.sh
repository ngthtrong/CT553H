#!/usr/bin/env bash
# PostToolUse check for CT553H: the static gate of plan-system §8, run on the file that was just edited instead of
# only at the end of a work package. Silent on success; prints the tool's own output when it fails.
# Runs async (see .claude/settings.json), so it never slows an edit down.
set -uo pipefail
APP=/home/ngthtrong/CT553H/system/app

f=$(python3 -I -c '
import json,sys
try: d=json.load(sys.stdin)
except Exception: sys.exit(0)
r=d.get("tool_response") or {}
t=d.get("tool_input") or {}
print(r.get("filePath") or t.get("file_path") or t.get("notebook_path") or "")
') || exit 0
[ -n "$f" ] || exit 0

case "$f" in
  *"/system/app/"*.py)
    [ -x "$APP/.venv/bin/ruff" ] || exit 0
    out=$("$APP/.venv/bin/ruff" check "$f" 2>&1) || { echo "ruff on $(basename "$f"):"; echo "$out" | head -20; }
    ;;
  *"/system/app/frontend/"*.ts|*"/system/app/frontend/"*.tsx)
    [ -d "$APP/frontend/node_modules" ] || exit 0
    out=$(cd "$APP/frontend" && npx tsc --noEmit 2>&1) || { echo "tsc after editing $(basename "$f"):"; echo "$out" | head -20; }
    ;;
esac
exit 0
