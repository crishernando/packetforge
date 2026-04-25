#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "lint:modular-docs"

TARGET="${1:-docs/modular}"
ci_run "${PACKETFORGE_PY}" -m packetforge.cli docs lint "${TARGET}" --format text
ci_done "lint:modular-docs"
