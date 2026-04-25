#!/usr/bin/env pwsh
# Generate all standard artifacts from the DEM into a preview directory.
$ErrorActionPreference = "Stop"
$DemRoot = if ($args.Count -ge 1) { $args[0] } else { "examples/arch/aerocomposite-cell/dem" }
$OutDir = if ($args.Count -ge 2) { $args[1] } else { "build/arch-preview" }
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
python -m packetforge.cli arch generate add --phase 1 --dem $DemRoot --out $OutDir
python -m packetforge.cli arch generate srs --dem $DemRoot --out $OutDir
python -m packetforge.cli arch generate rtm --dem $DemRoot --out $OutDir
python -m packetforge.cli arch generate n_squared --dem $DemRoot --out $OutDir
python -m packetforge.cli arch generate hazard_log --dem $DemRoot --out $OutDir
python -m packetforge.cli arch generate zone_conduit --dem $DemRoot --out $OutDir
python -m packetforge.cli arch generate signal_list --dem $DemRoot --out $OutDir
python -m packetforge.cli arch generate aas --dem $DemRoot --out $OutDir
Write-Host "Artifacts written to $OutDir"
