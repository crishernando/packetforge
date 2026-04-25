#!/usr/bin/env pwsh
#Requires -Version 7.0
# ci/scripts/_common.ps1 — shared environment for every CI PowerShell script.
#
# Mirror of _common.sh. Dot-source this at the top of every *.ps1:
#   . "$PSScriptRoot/_common.ps1"
#
# Idempotent. Safe to dot-source multiple times.

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true

# ── Repo root ────────────────────────────────────────────────────────────────
if (-not $env:PACKETFORGE_REPO_ROOT) {
    $env:PACKETFORGE_REPO_ROOT = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
}
Set-Location $env:PACKETFORGE_REPO_ROOT

# ── Artifacts directory ───────────────────────────────────────────────────────
if (-not $env:CI_ARTIFACTS_DIR) {
    $env:CI_ARTIFACTS_DIR = Join-Path $env:PACKETFORGE_REPO_ROOT '.ci-artifacts'
}
New-Item -ItemType Directory -Force -Path $env:CI_ARTIFACTS_DIR | Out-Null

# ── Python interpreter ────────────────────────────────────────────────────────
if (-not $env:PACKETFORGE_PY) {
    $venvPy = Join-Path $env:PACKETFORGE_REPO_ROOT '.venv' 'Scripts' 'python.exe'
    $venvPyUnix = Join-Path $env:PACKETFORGE_REPO_ROOT '.venv' 'bin' 'python'
    if (Test-Path $venvPy) {
        $env:PACKETFORGE_PY = $venvPy
    } elseif (Test-Path $venvPyUnix) {
        $env:PACKETFORGE_PY = $venvPyUnix
    } elseif ($env:PYTHON) {
        $env:PACKETFORGE_PY = $env:PYTHON
    } else {
        $env:PACKETFORGE_PY = (Get-Command python3 -ErrorAction SilentlyContinue)?.Source `
                           ?? (Get-Command python -ErrorAction SilentlyContinue)?.Source `
                           ?? 'python'
    }
}

# ── PATH: prepend venv bin ────────────────────────────────────────────────────
$venvScripts = Join-Path $env:PACKETFORGE_REPO_ROOT '.venv' 'Scripts'
$venvBin     = Join-Path $env:PACKETFORGE_REPO_ROOT '.venv' 'bin'
foreach ($venvDir in @($venvScripts, $venvBin)) {
    if ((Test-Path $venvDir) -and ($env:PATH -notlike "*$venvDir*")) {
        $env:PATH = "$venvDir$([System.IO.Path]::PathSeparator)$env:PATH"
    }
}

# ── CI mode flag ───────────────────────────────────────────────────────────────
if (-not $env:PACKETFORGE_CI) { $env:PACKETFORGE_CI = '1' }

# ── Banner helpers ─────────────────────────────────────────────────────────────
$_BAR = '============================================================'

function Write-CiBanner {
    param([string]$Title)
    Write-Host ""
    Write-Host $_BAR -ForegroundColor Cyan
    Write-Host "  $Title" -ForegroundColor Cyan
    Write-Host $_BAR -ForegroundColor Cyan
    Write-Host ""
}

function Write-CiStep {
    param([string]$Message)
    Write-Host ""
    Write-Host ">>> $Message" -ForegroundColor Yellow
}

function Write-CiDone {
    param([string]$Stage = 'stage')
    Write-Host ""
    Write-Host "<<< $Stage OK" -ForegroundColor Green
}

# ── Tool presence check ────────────────────────────────────────────────────────
function Test-CommandExists {
    param([string]$Command)
    return $null -ne (Get-Command $Command -ErrorAction SilentlyContinue)
}

# ── Invoke-Step: run a scriptblock with timing and error handling ───────────────
function Invoke-Step {
    param(
        [string]$Name,
        [scriptblock]$Action
    )
    Write-CiStep $Name
    $sw = [System.Diagnostics.Stopwatch]::StartNew()
    try {
        & $Action
        $sw.Stop()
        Write-Host "    [ok] $Name ($([int]$sw.Elapsed.TotalSeconds)s)" -ForegroundColor Green
    } catch {
        $sw.Stop()
        Write-Error "    [fail] $Name ($([int]$sw.Elapsed.TotalSeconds)s): $_"
        exit 1
    }
}

# ── Invoke-Ci: run a command, printing it first ────────────────────────────────
function Invoke-Ci {
    param([string[]]$Cmd)
    Write-CiStep ($Cmd -join ' ')
    & $Cmd[0] $Cmd[1..($Cmd.Length-1)]
    if ($LASTEXITCODE -and $LASTEXITCODE -ne 0) {
        Write-Error "Command failed with exit code $LASTEXITCODE"
        exit $LASTEXITCODE
    }
}

# ── Invoke-CiOptional: skip gracefully if tool absent ─────────────────────────
function Invoke-CiOptional {
    param(
        [string]$Tool,
        [string[]]$Args
    )
    if (-not (Test-CommandExists $Tool)) {
        Write-Host "[skip] $Tool not on PATH; skipping: $($Args -join ' ')" -ForegroundColor DarkGray
        return
    }
    Invoke-Ci (@($Tool) + $Args)
}

# ── Platform detection ─────────────────────────────────────────────────────────
$Script:IsWindowsCI = $IsWindows -or ($env:OS -eq 'Windows_NT')
$Script:IsCI        = ($env:CI -eq 'true') -or ($env:GITLAB_CI -eq 'true') -or ($env:GITHUB_ACTIONS -eq 'true')
