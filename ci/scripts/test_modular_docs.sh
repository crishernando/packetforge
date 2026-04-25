#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "test:modular-docs"
ci_run "${PACKETFORGE_PY}" -m pytest tests/modular_docs -q
ci_done "test:modular-docs"
