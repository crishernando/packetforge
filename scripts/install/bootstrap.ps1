# packetforge bootstrap — verifies prerequisites, then chains into install.ps1.
# This is the only script a fresh user needs to run on Windows; everything
# else is delegated. Sibling: scripts/install/bootstrap.sh.
#
# See ADR-0032 (home-anchored install) and docs/trades/install-strategy.md.

[CmdletBinding()]
param(
    [switch]$CIMode,
    [string]$AppHome,
    [ValidateSet('link', 'copy', 'auto')] [string]$InstallMode
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 3.0

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
. (Join-Path $ScriptDir 'lib/_install_common.ps1')

Write-PFLog 'bootstrap: checking prerequisites'

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    throw 'git is required'
}

$py = Get-PFPython
$pyVer = & $py -c 'import sys;print("%d.%d"%sys.version_info[:2])'
Write-PFLog "bootstrap: python $pyVer"
$parts = $pyVer.Split('.')
if ([int]$parts[0] -lt 3 -or ([int]$parts[0] -eq 3 -and [int]$parts[1] -lt 10)) {
    throw "python >= 3.10 required (found $pyVer)"
}

if ($AppHome)     { $env:APP_HOME = $AppHome }
if ($InstallMode) { $env:INSTALL_MODE = $InstallMode }
if ($CIMode)      { $env:CIMode = '1' }

$resolvedHome = Resolve-PFAppHome
$resolvedMode = Resolve-PFMode
Write-PFLog "bootstrap: APP_HOME=$resolvedHome"
Write-PFLog "bootstrap: INSTALL_MODE=$resolvedMode"

if (-not (Test-Path $resolvedHome)) {
    New-Item -ItemType Directory -Path $resolvedHome -Force | Out-Null
}

$env:APP_HOME = $resolvedHome
$env:INSTALL_MODE = $resolvedMode

& (Join-Path $ScriptDir 'install.ps1') @args
exit $LASTEXITCODE
