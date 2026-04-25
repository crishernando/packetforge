#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "test:regression"

ci_run "${PACKETFORGE_PY}" -m pytest tests/regression \
  -m regression \
  --junitxml="${CI_ARTIFACTS_DIR}/junit-regression.xml" \
  -q
ci_done "test:regression"
