#!/usr/bin/env bash
# Validate the DEM structurally (Pydantic + SHACL).
set -euo pipefail
DEM_ROOT="${1:-examples/arch/aerocomposite-cell/dem}"
python -m packetforge.cli arch validate --dem "$DEM_ROOT"
