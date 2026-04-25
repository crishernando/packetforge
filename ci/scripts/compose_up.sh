#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "run:compose-up"

if ! command -v docker >/dev/null 2>&1; then
  echo "[fail] docker not on PATH" >&2
  exit 1
fi
ci_run docker compose -f "${PACKETFORGE_REPO_ROOT}/docker-compose.yml" up --build -d
ci_run docker compose -f "${PACKETFORGE_REPO_ROOT}/docker-compose.yml" ps
ci_done "compose:up"
