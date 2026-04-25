#!/usr/bin/env bash
# packetforge run — invokes the installed launcher, falling back to the
# in-repo CLI when no install exists. Sibling: scripts/install/run.ps1.

set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/_install_common.sh
source "${SCRIPT_DIR}/lib/_install_common.sh"

APP_HOME_RESOLVED="$(pf_resolve_app_home)"
LAUNCHER="${APP_HOME_RESOLVED}/${PF_BIN_REL}/packetforge"

if [[ -x "${LAUNCHER}" ]]; then
  exec "${LAUNCHER}" "$@"
fi

pf_warn "no install detected; running from repo source"
REPO_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"
PY="$(pf_python)"
export PYTHONPATH="${REPO_ROOT}/src${PYTHONPATH:+:${PYTHONPATH}}"
exec "${PY}" -m packetforge.cli "$@"
