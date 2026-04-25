#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "lint:all"

bash "${PACKETFORGE_REPO_ROOT}/ci/scripts/lint_python.sh"
bash "${PACKETFORGE_REPO_ROOT}/ci/scripts/lint_openapi.sh"
ci_done "lint:all"
