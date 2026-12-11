#!/usr/bin/env sh
# Rev N periodic update check: read-only, writes a plan under reports/updates/. Never installs.
set -u
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
OUT="$ROOT/reports/updates"; mkdir -p "$OUT"
python3 -S "$ROOT/maintenance/update_check.py" --online --plan-dir "$OUT" > "$OUT/last-run.txt" 2>&1
code=$?
printf '%s exit=%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$code" >> "$OUT/history.log"
# 0 current | 3 updates | 4 security update | 2 error  -> owner reviews reports/updates/*.md
exit 0
