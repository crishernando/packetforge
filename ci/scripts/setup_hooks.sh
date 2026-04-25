#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "setup:hooks"

if command -v pre-commit >/dev/null 2>&1; then
  ci_run pre-commit install
else
  echo "[skip] pre-commit not installed; run setup:venv first."
fi
ci_done "setup:hooks"
