#!/usr/bin/env pwsh
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. "$PSScriptRoot/_common.ps1"

Write-CiBanner 'changelog-update'

param(
    [switch]$Stdout,
    [string]$Version = ''
)

# All logic lives in the cross-platform Python helper. No bash dependency.
$pyHelper = Join-Path $env:PACKETFORGE_REPO_ROOT 'ci' 'scripts' 'lib' 'changelog_update.py'

if (-not (Test-Path $pyHelper)) {
    Write-Error "Python helper not found: $pyHelper"
    exit 1
}

$callArgs = [System.Collections.Generic.List[string]]::new()
if ($Stdout)  { $callArgs.Add('--stdout') }
if ($Version) { $callArgs.Add('--version'); $callArgs.Add($Version) }

Invoke-Ci (@($env:PACKETFORGE_PY, $pyHelper) + $callArgs.ToArray())

Write-CiDone 'changelog-update'
