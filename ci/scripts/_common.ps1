# ci/scripts/_common.ps1 — shared environment for every CI script (PowerShell).
# Sibling: ci/scripts/_common.sh. Single source of truth for CI orchestration
# on Windows. Safe to dot-source multiple times.

if (-not $env:PACKETFORGE_REPO_ROOT) {
    $env:PACKETFORGE_REPO_ROOT = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
}
Set-Location $env:PACKETFORGE_REPO_ROOT

if (-not $env:CI_ARTIFACTS_DIR) {
    $env:CI_ARTIFACTS_DIR = Join-Path $env:PACKETFORGE_REPO_ROOT '.ci-artifacts'
}
if (-not (Test-Path $env:CI_ARTIFACTS_DIR)) {
    New-Item -ItemType Directory -Path $env:CI_ARTIFACTS_DIR -Force | Out-Null
}

# Python interpreter (venv > $PYTHON > system).
$venvPy = Join-Path $env:PACKETFORGE_REPO_ROOT '.venv\Scripts\python.exe'
if (Test-Path $venvPy) {
    $env:PACKETFORGE_PY = $venvPy
} elseif ($env:PYTHON) {
    $env:PACKETFORGE_PY = $env:PYTHON
} else {
    $cmd = Get-Command python3 -ErrorAction SilentlyContinue
    if (-not $cmd) { $cmd = Get-Command python -ErrorAction SilentlyContinue }
    if ($cmd) { $env:PACKETFORGE_PY = $cmd.Source }
}

$venvBin = Join-Path $env:PACKETFORGE_REPO_ROOT '.venv\Scripts'
if (Test-Path $venvBin) { $env:PATH = "$venvBin;$env:PATH" }

function ci_banner([string]$Name) {
    Write-Host ""
    Write-Host "============================================================"
    Write-Host "  $Name"
    Write-Host "============================================================"
    Write-Host ""
}
function ci_done([string]$Name) { Write-Host "<<< $Name OK" }
function ci_run {
    param([Parameter(ValueFromRemainingArguments = $true)][string[]] $Args)
    Write-Host ">>> $($Args -join ' ')"
    & $Args[0] @($Args[1..($Args.Length - 1)])
    if ($LASTEXITCODE -ne 0) { throw "command failed: $($Args -join ' ')" }
}
