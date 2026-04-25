#!/usr/bin/env pwsh
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. "$PSScriptRoot/_common.ps1"

Write-CiBanner 'run:compose-down'
if (-not (Test-CommandExists 'docker')) { Write-Error "[fail] docker not on PATH"; exit 1 }
$composeFile = Join-Path $env:PACKETFORGE_REPO_ROOT 'docker-compose.yml'
Invoke-Ci @('docker', 'compose', '-f', $composeFile, 'down', '--remove-orphans')
Write-CiDone 'compose:down'
