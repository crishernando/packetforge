#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "lint:python (ruff + mypy)"

ci_optional ruff check src tests
ci_optional ruff format --check src tests
# mypy is advisory: latent typing issues do not gate the build (see ADR-0012).
if command -v mypy >/dev/null 2>&1; then
  mypy src || printf '\n[warn] mypy reported issues (advisory; not gating)\n'
else
  printf '[skip] mypy not on PATH\n'
fi
ci_done "lint:python"
