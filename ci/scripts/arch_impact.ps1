#!/usr/bin/env pwsh
# Run change-impact analysis on the DEM diff and emit a zone classification report.
$ErrorActionPreference = "Stop"
$DemRoot = if ($args.Count -ge 1) { $args[0] } else { "examples/arch/aerocomposite-cell/dem" }
$BaseRef = if ($args.Count -ge 2) { $args[1] } else { "origin/dev" }
python -m packetforge.cli arch impact --dem $DemRoot --base $BaseRef
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
