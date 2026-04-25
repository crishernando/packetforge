#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "test:unit"

ci_run "${PACKETFORGE_PY}" -m pytest tests/unit \
  --junitxml="${CI_ARTIFACTS_DIR}/junit-unit.xml" \
  --cov=packetforge \
  --cov-report=term-missing \
  --cov-report="xml:${CI_ARTIFACTS_DIR}/coverage-unit.xml" \
  --cov-report="html:${CI_ARTIFACTS_DIR}/htmlcov-unit" \
  -q
ci_done "test:unit"
