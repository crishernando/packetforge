#!/usr/bin/env bash
# Run a phase gate (PDR/CDR/FAT/SAT) against the DEM.
set -euo pipefail
GATE="${1:?gate name required (PDR|CDR|FAT|SAT)}"
DEM_ROOT="${2:-examples/arch/aerocomposite-cell/dem}"
python -m packetforge.cli arch validate gate "$GATE" --dem "$DEM_ROOT"
