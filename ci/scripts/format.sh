#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "format (ruff format)"

ci_optional ruff format src tests examples
ci_optional ruff check --fix src tests
ci_done "format"
