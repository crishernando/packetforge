#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "test:integration"

# Integration tests use httpx.ASGITransport against in-process apps; no
# docker-compose required for the offline run. The compose-based path is
# exercised only by the `test:integration:compose` variant in GitLab CI.
ci_run "${PACKETFORGE_PY}" -m pytest tests/integration \
  -m integration \
  --junitxml="${CI_ARTIFACTS_DIR}/junit-integration.xml" \
  -q
ci_done "test:integration"
