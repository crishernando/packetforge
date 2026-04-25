#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "build:schemas"

OUT="${CI_ARTIFACTS_DIR}/schemas"
mkdir -p "${OUT}"
ci_run "${PACKETFORGE_PY}" -m packetforge.cli schemas export "${OUT}"
ls -la "${OUT}"
ci_done "build:schemas -> ${OUT}"
