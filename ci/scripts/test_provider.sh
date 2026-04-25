#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "test:provider-conformance"

ci_run "${PACKETFORGE_PY}" -m pytest tests/provider_conformance \
  --junitxml="${CI_ARTIFACTS_DIR}/junit-provider.xml" \
  -q
ci_done "test:provider-conformance"
