#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "test:watch"

# Prefer pytest-watch if installed, fall back to a simple loop.
if command -v ptw >/dev/null 2>&1; then
  ci_run ptw tests/unit -- -q
else
  echo "[info] pytest-watch (ptw) not installed; install via 'pip install pytest-watch' for hot reload."
  ci_run "${PACKETFORGE_PY}" -m pytest tests/unit -q
fi
