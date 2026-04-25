#!/usr/bin/env bash
# release_gates.sh — main-only gates that augment the standard preview pipeline.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "release:gates"

# Gate 1: version bump check
if git diff --name-only origin/main..HEAD | grep -q "^pyproject.toml$"; then
  ci_step "version bump detected"
else
  ci_step "no version bump (allowed for non-release PRs)"
fi

# Gate 2: CHANGELOG entry
if git diff --name-only origin/main..HEAD | grep -q "^CHANGELOG"; then
  ci_step "CHANGELOG entry present"
else
  echo "::warning::No CHANGELOG entry on a main-targeted PR."
fi

# Gate 3: full regression (call existing script when present)
if [[ -x ci/scripts/test_regression.sh ]]; then
  ci_run bash ci/scripts/test_regression.sh
fi

# Gate 4: coverage threshold
if [[ -f .ci-artifacts/coverage.xml ]]; then
  COV=$("${PACKETFORGE_PY}" -c "
import xml.etree.ElementTree as ET, sys
try:
    r = ET.parse('.ci-artifacts/coverage.xml').getroot()
    rate = float(r.attrib.get('line-rate','0'))
    print(int(rate*100))
except Exception:
    print(0)
")
  echo "coverage = ${COV}%"
  if (( COV < 85 )); then
    echo "::error::Coverage ${COV}% below 85% threshold."
    exit 1
  fi
fi

# Gate 5: DEM gates (FAT/SAT) — best effort
if "${PACKETFORGE_PY}" -m packetforge.cli arch --help >/dev/null 2>&1; then
  if [[ -d dem ]]; then
    ci_run "${PACKETFORGE_PY}" -m packetforge.cli arch validate gate FAT || true
    ci_run "${PACKETFORGE_PY}" -m packetforge.cli arch validate gate SAT || true
  fi
fi

ci_done "release:gates"
