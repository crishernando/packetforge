#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "run:compose-down"

if ! command -v docker >/dev/null 2>&1; then
  echo "[fail] docker not on PATH" >&2
  exit 1
fi
ci_run docker compose -f "${PACKETFORGE_REPO_ROOT}/docker-compose.yml" down --remove-orphans
ci_done "compose:down"
