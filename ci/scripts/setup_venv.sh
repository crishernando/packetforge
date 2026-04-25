#!/usr/bin/env bash
set -euo pipefail
# Create or refresh a project venv with dev extras.
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "setup:venv"

if [[ ! -d "${PACKETFORGE_REPO_ROOT}/.venv" ]]; then
  ci_step "creating .venv"
  python3 -m venv "${PACKETFORGE_REPO_ROOT}/.venv"
fi
# shellcheck disable=SC1091
source "${PACKETFORGE_REPO_ROOT}/.venv/bin/activate"
ci_run python -m pip install --upgrade pip wheel setuptools
ci_run pip install -e ".[dev]"
ci_done "setup:venv"
