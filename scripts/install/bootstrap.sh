#!/usr/bin/env bash
# packetforge bootstrap — verifies prerequisites, then chains into install.sh.
# This is the only script a fresh user needs to run; everything else is
# delegated. Sibling: scripts/install/bootstrap.ps1.
#
# See ADR-0032 (home-anchored install) and docs/trades/install-strategy.md.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/_install_common.sh
source "${SCRIPT_DIR}/lib/_install_common.sh"

pf_log "bootstrap: checking prerequisites"

if ! command -v git >/dev/null 2>&1; then
  pf_err "git is required"; exit 1
fi
PY="$(pf_python)"
PY_VER="$("${PY}" -c 'import sys; print("%d.%d"%sys.version_info[:2])')"
pf_log "bootstrap: python ${PY_VER}"

case "${PY_VER}" in
  3.1[0-9]|3.[2-9][0-9]) ;;
  *)
    pf_err "python >= 3.10 required (found ${PY_VER})"; exit 1
    ;;
esac

APP_HOME_RESOLVED="$(pf_resolve_app_home)"
INSTALL_MODE_RESOLVED="$(pf_resolve_mode)"
pf_log "bootstrap: APP_HOME=${APP_HOME_RESOLVED}"
pf_log "bootstrap: INSTALL_MODE=${INSTALL_MODE_RESOLVED}"

mkdir -p "${APP_HOME_RESOLVED}"

exec env \
  APP_HOME="${APP_HOME_RESOLVED}" \
  INSTALL_MODE="${INSTALL_MODE_RESOLVED}" \
  bash "${SCRIPT_DIR}/install.sh" "$@"
