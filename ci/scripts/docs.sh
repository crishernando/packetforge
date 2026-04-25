#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "docs:build (mkdocs --strict)"

OUT="${CI_ARTIFACTS_DIR}/site"
ci_run mkdocs build --strict --site-dir "${OUT}"
ci_done "docs:build -> ${OUT}"
