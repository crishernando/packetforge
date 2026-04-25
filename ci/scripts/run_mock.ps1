#!/usr/bin/env pwsh
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. "$PSScriptRoot/_common.ps1"

Write-CiBanner 'run:mock'
$port = if ($env:PACKETFORGE_MOCK_PORT) { $env:PACKETFORGE_MOCK_PORT } else { '9090' }
$host_ = if ($env:PACKETFORGE_MOCK_HOST) { $env:PACKETFORGE_MOCK_HOST } else { '0.0.0.0' }
& $env:PACKETFORGE_PY -m uvicorn packetforge.mock_internal.server:create_mock_app --factory --host $host_ --port $port
