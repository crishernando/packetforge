#!/usr/bin/env pwsh
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. "$PSScriptRoot/_common.ps1"

Write-CiBanner 'run:gateway'
$port = if ($env:PACKETFORGE_GATEWAY_PORT) { $env:PACKETFORGE_GATEWAY_PORT } else { '8080' }
$host_ = if ($env:PACKETFORGE_GATEWAY_HOST) { $env:PACKETFORGE_GATEWAY_HOST } else { '0.0.0.0' }
& $env:PACKETFORGE_PY -m uvicorn packetforge.gateway.app:create_app --factory --host $host_ --port $port --reload
