#!/usr/bin/env pwsh
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. "$PSScriptRoot/_common.ps1"

Write-CiBanner 'setup:hooks'

# Wire core.hooksPath so git uses .githooks/ for bash hooks (Git Bash / Linux / macOS)
Write-CiStep "Setting core.hooksPath = .githooks"
& git -C $env:PACKETFORGE_REPO_ROOT config core.hooksPath .githooks

# Install Windows .cmd shims via install.ps1
Write-CiStep "Installing Windows hook shims (.git/hooks/*.cmd)"
$installScript = Join-Path $env:PACKETFORGE_REPO_ROOT '.githooks' 'install.ps1'
if (Test-Path $installScript) {
    & pwsh -NoProfile -File $installScript
} else {
    Write-Host "[skip] .githooks/install.ps1 not found" -ForegroundColor DarkGray
}

# pre-commit (optional, advisory)
if (Test-CommandExists 'pre-commit') {
    Invoke-Ci @('pre-commit', 'install', '--overwrite')
} else {
    Write-Host "[skip] pre-commit not installed; run setup_venv.ps1 first." -ForegroundColor DarkGray
}

Write-CiDone 'setup:hooks'
