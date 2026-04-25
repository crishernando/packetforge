#!/usr/bin/env bash
# packetforge uninstall — removes $APP_HOME/{src,bin,config/install.json}.
# Refuses to touch directories that don't carry an install record unless
# --force is given. Sibling: scripts/install/uninstall.ps1.

set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/_install_common.sh
source "${SCRIPT_DIR}/lib/_install_common.sh"

FORCE=0
for arg in "$@"; do
  case "${arg}" in
    --force|-f) FORCE=1 ;;
  esac
done

APP_HOME_RESOLVED="$(pf_resolve_app_home)"
RECORD="${APP_HOME_RESOLVED}/${PF_INSTALL_REL}"
pf_log "uninstall: APP_HOME=${APP_HOME_RESOLVED}"

if [[ ! -f "${RECORD}" ]] && [[ "${FORCE}" -ne 1 ]]; then
  pf_err "no install record at ${RECORD}; refusing (pass --force to override)"
  exit 1
fi

for sub in src bin config; do
  target="${APP_HOME_RESOLVED}/${sub}"
  if [[ -e "${target}" ]] || [[ -L "${target}" ]]; then
    pf_log "uninstall: removing ${target}"
    rm -rf "${target}"
  fi
done

# Best-effort: remove APP_HOME itself if now empty.
if [[ -d "${APP_HOME_RESOLVED}" ]]; then
  rmdir "${APP_HOME_RESOLVED}" 2>/dev/null || true
fi

pf_log "uninstall: complete"
