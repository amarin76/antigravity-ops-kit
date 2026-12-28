#!/usr/bin/env bash
set -euo pipefail

# Run an unattended Ralph-style Antigravity loop (cron or launchd safe)
for i in $(seq 1 5); do
  agy -p "$(cat examples/weekly_factory_prompt.md)" --sandbox || break
  python3 .agents/stop_quality_gate.py < /dev/null | grep -q '"decision": "continue"' || break
done
