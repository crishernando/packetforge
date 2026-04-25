#!/usr/bin/env bash
# Run change-impact analysis on the DEM diff and emit a zone classification report.
set -euo pipefail
DEM_ROOT="${1:-examples/arch/aerocomposite-cell/dem}"
BASE_REF="${2:-origin/dev}"
python -m packetforge.cli arch impact --dem "$DEM_ROOT" --base "$BASE_REF"
