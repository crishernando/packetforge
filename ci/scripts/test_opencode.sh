#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "test:opencode"
ci_run "${PACKETFORGE_PY}" -m pytest tests/opencode -q
ci_done "test:opencode"
