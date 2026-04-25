#!/usr/bin/env pwsh
#Requires -Version 7.0
# .githooks/install.ps1 — Register git hooks on Windows (PowerShell 7+).
#
# Creates .git/hooks/<name>.cmd shims that invoke the corresponding .ps1
# hook via pwsh. This allows Windows-native git (not Git Bash) to call
# PowerShell hooks through the standard git hook mechanism.
#
# Usage (run once after cloning):
#   pwsh -NoProfile -File .githooks/install.ps1
#
# Alternatively, ci/scripts/setup.ps1 calls this automatically.
# See docs/adrs/ADR-0020 and docs/guides/local-dev.md.

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true

$repoRoot  = & git rev-parse --show-toplevel
$gitHooks  = Join-Path $repoRoot '.git' 'hooks'
$ghooksDir = Join-Path $repoRoot '.githooks'

New-Item -ItemType Directory -Force -Path $gitHooks | Out-Null

$hooks = @('commit-msg', 'prepare-commit-msg', 'pre-push')

foreach ($hookName in $hooks) {
    $ps1Source = Join-Path $ghooksDir "$hookName.ps1"
    $cmdTarget = Join-Path $gitHooks "$hookName.cmd"

    if (-not (Test-Path $ps1Source)) {
        Write-Host "[skip] No .ps1 found for hook '$hookName'" -ForegroundColor DarkGray
        continue
    }

    # Write a .cmd shim that delegates to pwsh
    # The shim passes all git-supplied arguments through to the PS1 hook.
    $shimContent = "@echo off`r`npwsh -NoProfile -File `"$ps1Source`" %*`r`n"
    Set-Content -Path $cmdTarget -Value $shimContent -Encoding ASCII
    Write-Host "Installed: $cmdTarget -> $hookName.ps1" -ForegroundColor Green
}

# Also wire core.hooksPath so git uses .githooks/ for bash hooks on Linux/macOS.
# On Windows, the .cmd shims above take precedence when git invokes hooks.
Write-Host ""
Write-Host "Setting git config core.hooksPath = .githooks" -ForegroundColor Cyan
& git config core.hooksPath .githooks

Write-Host ""
Write-Host "Hook installation complete." -ForegroundColor Green
Write-Host "  - Windows (pwsh): .git/hooks/*.cmd shims installed"
Write-Host "  - Linux/macOS/Git Bash: core.hooksPath = .githooks"
