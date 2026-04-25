#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "docs:build (mkdocs --strict)"

# PAGES_PREFIX honored by both GitHub Pages (dev staging /staging/, PR previews
# /preview/pr-N/) and GitLab Pages (which serves under a subpath when
# `pages.path_prefix` is set). Defaults to empty string for production deploy.
PAGES_PREFIX="${PAGES_PREFIX:-}"
OUT="${CI_ARTIFACTS_DIR}/site"

# When PAGES_PREFIX is set, write site into that subdirectory so the deploy
# artifact root contains the prefix path. Avoids needing post-build copy.
if [[ -n "${PAGES_PREFIX}" ]]; then
  STRIPPED="${PAGES_PREFIX#/}"
  STRIPPED="${STRIPPED%/}"
  TARGET="${OUT}/${STRIPPED}"
  ci_run mkdocs build --strict --site-dir "${TARGET}"
  ci_done "docs:build -> ${TARGET} (prefix=${PAGES_PREFIX})"
else
  ci_run mkdocs build --strict --site-dir "${OUT}"
  ci_done "docs:build -> ${OUT}"
fi
