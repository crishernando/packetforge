#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "test:contract"

ci_run "${PACKETFORGE_PY}" -m pytest tests/contract \
  -m contract \
  --junitxml="${CI_ARTIFACTS_DIR}/junit-contract.xml" \
  -q
ci_done "test:contract"
