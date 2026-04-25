# packetforge run — invokes the installed launcher, falling back to the
# in-repo CLI when no install exists. Sibling: scripts/install/run.sh.

[CmdletBinding()]
param([Parameter(ValueFromRemainingArguments = $true)] [string[]] $Args)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 3.0

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
. (Join-Path $ScriptDir 'lib/_install_common.ps1')

$AppHome = Resolve-PFAppHome
$Launcher = Join-Path (Join-Path $AppHome $PF_BIN_REL) 'packetforge.cmd'
if (Test-Path $Launcher) {
    & $Launcher @Args
    exit $LASTEXITCODE
}

Write-PFWarn 'no install detected; running from repo source'
$RepoRoot = Get-PFRepoRoot -ScriptDir $ScriptDir
$py = Get-PFPython
$srcDir = Join-Path $RepoRoot 'src'
$env:PYTHONPATH = if ($env:PYTHONPATH) { "$srcDir;$env:PYTHONPATH" } else { $srcDir }
& $py -m packetforge.cli @Args
exit $LASTEXITCODE
