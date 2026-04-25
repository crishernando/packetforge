#!/usr/bin/env bash
# packetforge update — re-runs install against the current repo to refresh
# the materialized tree. Idempotent. Sibling: scripts/install/update.ps1.

set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/_install_common.sh
source "${SCRIPT_DIR}/lib/_install_common.sh"

APP_HOME_RESOLVED="$(pf_resolve_app_home)"
if [[ ! -f "${APP_HOME_RESOLVED}/${PF_INSTALL_REL}" ]]; then
  pf_warn "no install record at ${APP_HOME_RESOLVED}; running fresh install"
fi

pf_log "update: re-installing into ${APP_HOME_RESOLVED}"
exec bash "${SCRIPT_DIR}/install.sh" "$@"
