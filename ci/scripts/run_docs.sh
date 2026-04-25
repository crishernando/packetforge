#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "run:docs-serve"

PORT="${PACKETFORGE_DOCS_PORT:-8000}"
exec mkdocs serve --dev-addr "127.0.0.1:${PORT}"
