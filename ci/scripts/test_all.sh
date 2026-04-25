#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "test:all"

bash "${PACKETFORGE_REPO_ROOT}/ci/scripts/test_unit.sh"
bash "${PACKETFORGE_REPO_ROOT}/ci/scripts/test_provider.sh"
bash "${PACKETFORGE_REPO_ROOT}/ci/scripts/test_integration.sh"
bash "${PACKETFORGE_REPO_ROOT}/ci/scripts/test_regression.sh"
bash "${PACKETFORGE_REPO_ROOT}/ci/scripts/test_contract.sh"
ci_done "test:all"
