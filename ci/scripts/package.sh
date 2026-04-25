#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "package:build (wheel + sdist)"

if ! "${PACKETFORGE_PY}" -c "import build" 2>/dev/null; then
  ci_run "${PACKETFORGE_PY}" -m pip install --quiet build
fi
DIST="${CI_ARTIFACTS_DIR}/dist"
mkdir -p "${DIST}"
ci_run "${PACKETFORGE_PY}" -m build --outdir "${DIST}"
ls -la "${DIST}"
ci_done "package:build -> ${DIST}"
