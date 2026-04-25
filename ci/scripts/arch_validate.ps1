#!/usr/bin/env pwsh
# Validate the DEM structurally (Pydantic + SHACL).
$ErrorActionPreference = "Stop"
$DemRoot = if ($args.Count -ge 1) { $args[0] } else { "examples/arch/aerocomposite-cell/dem" }
python -m packetforge.cli arch validate --dem $DemRoot
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
