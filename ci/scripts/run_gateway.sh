#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "run:gateway"

PORT="${PACKETFORGE_GATEWAY_PORT:-8080}"
HOST="${PACKETFORGE_GATEWAY_HOST:-0.0.0.0}"
exec "${PACKETFORGE_PY}" -m uvicorn packetforge.gateway.app:create_app \
  --factory --host "${HOST}" --port "${PORT}" --reload
