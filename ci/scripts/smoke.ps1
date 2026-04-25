#!/usr/bin/env pwsh
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. "$PSScriptRoot/_common.ps1"

Write-CiBanner 'smoke'
Write-CiStep 'Import smoke: packetforge top-level'
Invoke-Ci @($env:PACKETFORGE_PY, '-c', 'import packetforge; print("packetforge version:", packetforge.__version__)')
Write-CiStep 'Import smoke: gateway app'
Invoke-Ci @($env:PACKETFORGE_PY, '-c', @'
from packetforge.gateway.app import build_app
from packetforge.gateway.config import GatewayConfig
cfg = GatewayConfig(provider_base_url="http://localhost:9999", api_key="smoke-test")
app = build_app(cfg)
print("gateway app instantiated OK:", app)
'@)
Write-CiStep 'Import smoke: packet models'
Invoke-Ci @($env:PACKETFORGE_PY, '-c', 'from packetforge.packet.models import TaskPacket; print("TaskPacket OK")')
Write-CiStep 'CLI smoke'
& $env:PACKETFORGE_PY -m packetforge --help | Out-Null
Write-Host "CLI --help OK" -ForegroundColor Green
Write-CiDone 'smoke'
