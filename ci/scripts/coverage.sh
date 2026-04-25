#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "coverage:report"

# Re-run the unit suite with coverage and emit Cobertura + HTML to artifacts.
ci_run "${PACKETFORGE_PY}" -m pytest tests/unit \
  --cov=packetforge \
  --cov-report=term \
  --cov-report="xml:${CI_ARTIFACTS_DIR}/coverage.xml" \
  --cov-report="html:${CI_ARTIFACTS_DIR}/htmlcov" \
  -q

# Print a single TOTAL line that GitLab's coverage regex
# `/TOTAL.*\s+(\d+%)$/` will match.
ci_run "${PACKETFORGE_PY}" -m coverage report --skip-empty --skip-covered=false || true
ci_done "coverage:report"
