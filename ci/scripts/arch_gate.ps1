#!/usr/bin/env pwsh
# Run a phase gate (PDR/CDR/FAT/SAT) against the DEM.
$ErrorActionPreference = "Stop"
if ($args.Count -lt 1) { Write-Error "gate name required (PDR|CDR|FAT|SAT)"; exit 2 }
$Gate = $args[0]
$DemRoot = if ($args.Count -ge 2) { $args[1] } else { "examples/arch/aerocomposite-cell/dem" }
python -m packetforge.cli arch validate gate $Gate --dem $DemRoot
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
