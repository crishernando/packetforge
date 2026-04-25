#!/usr/bin/env bash
set -euo pipefail
# Install Node-side tooling (Spectral) when npm is available.
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "setup:npm"

if ! command -v npm >/dev/null 2>&1; then
  echo "[skip] npm not on PATH; Node-based linters will be skipped."
  exit 0
fi

if [[ -f package-lock.json ]]; then
  ci_run npm ci --no-audit --no-fund
else
  ci_run npm install --no-audit --no-fund
fi
ci_done "setup:npm"
