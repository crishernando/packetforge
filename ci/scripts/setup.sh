#!/usr/bin/env bash
set -euo pipefail
# Aggregate setup: venv + npm + hooks.
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "setup:all"

bash "${PACKETFORGE_REPO_ROOT}/ci/scripts/setup_venv.sh"
bash "${PACKETFORGE_REPO_ROOT}/ci/scripts/setup_npm.sh"
bash "${PACKETFORGE_REPO_ROOT}/ci/scripts/setup_hooks.sh"
ci_done "setup:all"
