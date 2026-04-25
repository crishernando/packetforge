# packetforge update — re-runs install to refresh the materialized tree.
# Idempotent. Sibling: scripts/install/update.sh.

[CmdletBinding()]
param([switch]$CIMode)

$ErrorActionPreference = 'Stop'
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
. (Join-Path $ScriptDir 'lib/_install_common.ps1')

$AppHome = Resolve-PFAppHome
$record = Join-Path $AppHome $PF_INSTALL_REL
if (-not (Test-Path $record)) {
    Write-PFWarn "no install record at $AppHome; running fresh install"
}

Write-PFLog "update: re-installing into $AppHome"
$installArgs = @()
if ($CIMode) { $installArgs += '-CIMode' }
& (Join-Path $ScriptDir 'install.ps1') @installArgs
exit $LASTEXITCODE
