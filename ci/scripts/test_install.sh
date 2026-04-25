#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "test:install"
ci_run "${PACKETFORGE_PY}" -m pytest tests/install -q
ci_done "test:install"
