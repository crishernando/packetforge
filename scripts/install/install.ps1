# packetforge install — materializes the home-anchored layout under APP_HOME.
#
# Layout (ADR-0032):
#   $APP_HOME\
#     ├─ src\        symlink or copy of the repo source tree
#     ├─ bin\        launcher shims (packetforge.cmd)
#     └─ config\install.json   ACID-written record
#
# Honors APP_HOME, INSTALL_MODE=link|copy|auto, and CIMode/CI.
# Sibling: scripts/install/install.sh.

[CmdletBinding()]
param(
    [switch]$CIMode
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 3.0

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
. (Join-Path $ScriptDir 'lib/_install_common.ps1')

$RepoRoot = Get-PFRepoRoot -ScriptDir $ScriptDir
$AppHome = Resolve-PFAppHome
$Mode = Resolve-PFMode
$Version = Get-PFVersion
$IsCI = ($CIMode -or (Test-PFIsCI))

Write-PFLog "install: APP_HOME=$AppHome"
Write-PFLog "install: source=$RepoRoot"
Write-PFLog "install: mode=$Mode"
Write-PFLog "install: ci=$IsCI version=$Version"

$BinDir = Join-Path $AppHome $PF_BIN_REL
$ConfigDir = Join-Path $AppHome 'config'
foreach ($d in @($BinDir, $ConfigDir)) {
    if (-not (Test-Path $d)) { New-Item -ItemType Directory -Path $d -Force | Out-Null }
}

$SrcDest = Join-Path $AppHome 'src'
Invoke-PFLinkOrCopy -Mode $Mode -Source $RepoRoot -Destination $SrcDest

# Drop a launcher shim (.cmd) so packetforge is on PATH on Windows.
$Launcher = Join-Path $BinDir 'packetforge.cmd'
$LauncherBody = @'
@echo off
setlocal
set HERE=%~dp0
set APP_HOME_DIR=%HERE%..
set SRC_DIR=%APP_HOME_DIR%\src\src
if not exist "%SRC_DIR%" set SRC_DIR=%APP_HOME_DIR%\src
set PYTHONPATH=%SRC_DIR%;%PYTHONPATH%
python -m packetforge.cli %*
'@
Set-Content -Path $Launcher -Value $LauncherBody -Encoding ascii

Write-PFInstallRecord `
    -AppHome $AppHome -SourceDir $RepoRoot -Mode $Mode `
    -Version $Version -Ci $IsCI -BinDir $BinDir | Out-Null

Write-PFLog "install: complete — launcher at $Launcher"
Write-PFLog "install: add '$BinDir' to your PATH"
