# packetforge uninstall — removes $APP_HOME\{src,bin,config\install.json}.
# Refuses to touch directories without an install record unless -Force is passed.
# Sibling: scripts/install/uninstall.sh.

[CmdletBinding()]
param([switch]$Force)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 3.0

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
. (Join-Path $ScriptDir 'lib/_install_common.ps1')

$AppHome = Resolve-PFAppHome
$Record = Join-Path $AppHome $PF_INSTALL_REL
Write-PFLog "uninstall: APP_HOME=$AppHome"

if (-not (Test-Path $Record) -and -not $Force) {
    throw "no install record at $Record; refusing (pass -Force to override)"
}

foreach ($sub in @('src', 'bin', 'config')) {
    $target = Join-Path $AppHome $sub
    if (Test-Path $target) {
        Write-PFLog "uninstall: removing $target"
        Remove-Item -Recurse -Force $target
    }
}

if (Test-Path $AppHome) {
    $remaining = Get-ChildItem -Force $AppHome -ErrorAction SilentlyContinue
    if (-not $remaining) {
        Remove-Item -Force $AppHome -ErrorAction SilentlyContinue
    }
}

Write-PFLog 'uninstall: complete'
