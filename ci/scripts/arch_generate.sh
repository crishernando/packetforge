#!/usr/bin/env bash
# Generate all standard artifacts from the DEM into a preview directory.
set -euo pipefail
DEM_ROOT="${1:-examples/arch/aerocomposite-cell/dem}"
OUT_DIR="${2:-build/arch-preview}"
mkdir -p "$OUT_DIR"
python -m packetforge.cli arch generate add --phase 1 --dem "$DEM_ROOT" --out "$OUT_DIR"
python -m packetforge.cli arch generate srs --dem "$DEM_ROOT" --out "$OUT_DIR"
python -m packetforge.cli arch generate rtm --dem "$DEM_ROOT" --out "$OUT_DIR"
python -m packetforge.cli arch generate n_squared --dem "$DEM_ROOT" --out "$OUT_DIR"
python -m packetforge.cli arch generate hazard_log --dem "$DEM_ROOT" --out "$OUT_DIR"
python -m packetforge.cli arch generate zone_conduit --dem "$DEM_ROOT" --out "$OUT_DIR"
python -m packetforge.cli arch generate signal_list --dem "$DEM_ROOT" --out "$OUT_DIR"
python -m packetforge.cli arch generate aas --dem "$DEM_ROOT" --out "$OUT_DIR"
echo "Artifacts written to $OUT_DIR"
