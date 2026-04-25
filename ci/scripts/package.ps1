#!/usr/bin/env pwsh
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. "$PSScriptRoot/_common.ps1"

Write-CiBanner 'package:build (wheel + sdist)'
& $env:PACKETFORGE_PY -c "import build" 2>$null
if ($LASTEXITCODE -ne 0) {
    Invoke-Ci @($env:PACKETFORGE_PY, '-m', 'pip', 'install', '--quiet', 'build')
}
$dist = Join-Path $env:CI_ARTIFACTS_DIR 'dist'
New-Item -ItemType Directory -Force -Path $dist | Out-Null
Invoke-Ci @($env:PACKETFORGE_PY, '-m', 'build', '--outdir', $dist)
Get-ChildItem $dist | Format-Table Name, Length
Write-CiDone "package:build -> $dist"
