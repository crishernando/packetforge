#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "run:mock"

PORT="${PACKETFORGE_MOCK_PORT:-9090}"
HOST="${PACKETFORGE_MOCK_HOST:-0.0.0.0}"
exec "${PACKETFORGE_PY}" -m uvicorn packetforge.mock_internal.server:create_mock_app \
  --factory --host "${HOST}" --port "${PORT}"
