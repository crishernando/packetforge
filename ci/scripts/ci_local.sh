#!/usr/bin/env bash
set -euo pipefail
# Run the full pipeline that GitLab CI runs, locally. Same scripts, same order.
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "ci:local — full pipeline mirror"

bash "${PACKETFORGE_REPO_ROOT}/ci/scripts/lint.sh"
bash "${PACKETFORGE_REPO_ROOT}/ci/scripts/test_unit.sh"
bash "${PACKETFORGE_REPO_ROOT}/ci/scripts/test_provider.sh"
bash "${PACKETFORGE_REPO_ROOT}/ci/scripts/test_integration.sh"
bash "${PACKETFORGE_REPO_ROOT}/ci/scripts/test_regression.sh"
bash "${PACKETFORGE_REPO_ROOT}/ci/scripts/test_contract.sh"
bash "${PACKETFORGE_REPO_ROOT}/ci/scripts/coverage.sh"
bash "${PACKETFORGE_REPO_ROOT}/ci/scripts/docs.sh"
bash "${PACKETFORGE_REPO_ROOT}/ci/scripts/package.sh"
bash "${PACKETFORGE_REPO_ROOT}/ci/scripts/generate_schemas.sh"
bash "${PACKETFORGE_REPO_ROOT}/ci/scripts/validate_yaml.sh"

ci_banner "ci:local OK — artifacts in ${CI_ARTIFACTS_DIR}"
ls -la "${CI_ARTIFACTS_DIR}"
