#!/usr/bin/env pwsh
# Run the packetforge-arch test suite.
$ErrorActionPreference = "Stop"
pytest tests/arch -q
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
