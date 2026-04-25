# validate_parity.ps1 — enforce cross-platform shell parity (ADR-0020).
# Sibling: ci/scripts/validate_parity.sh.
# Rules: every *.sh under ci/scripts/ and scripts/ has a *.ps1 sibling
# (and vice versa); no WSL references; required headers.

[CmdletBinding()] param()
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 3.0

$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
Set-Location $RepoRoot

$errors = 0
$scanDirs = @('ci/scripts', 'scripts')
$ignoreFile = 'ci/scripts/.parity-ignore'
$ignored = @()
if (Test-Path $ignoreFile) {
    $ignored = Get-Content $ignoreFile |
        Where-Object { $_ -and -not $_.StartsWith('#') }
}

function Test-Ignored([string]$rel) { return $ignored -contains $rel }
function Write-ParityErr([string]$msg) {
    Write-Host "[parity][error] $msg"
    $script:errors++
}

foreach ($d in $scanDirs) {
    if (-not (Test-Path $d)) { continue }
    Get-ChildItem -Path $d -Recurse -File -Filter '*.sh' | ForEach-Object {
        $rel = $_.FullName.Substring($RepoRoot.Length + 1) -replace '\\', '/'
        if (Test-Ignored $rel) { return }
        $ps = $_.FullName -replace '\.sh$', '.ps1'
        if (-not (Test-Path $ps)) {
            Write-ParityErr "missing PowerShell sibling for $rel"
        }
        $first = (Get-Content $_.FullName -First 1)
        if ($first -ne '#!/usr/bin/env bash') {
            Write-ParityErr "${rel}: missing '#!/usr/bin/env bash' shebang"
        }
    }
    Get-ChildItem -Path $d -Recurse -File -Filter '*.ps1' | ForEach-Object {
        $rel = $_.FullName.Substring($RepoRoot.Length + 1) -replace '\\', '/'
        if (Test-Ignored $rel) { return }
        $sh = $_.FullName -replace '\.ps1$', '.sh'
        if (-not (Test-Path $sh)) {
            Write-ParityErr "missing bash sibling for $rel"
        }
    }
}

# WSL check
$wslHits = Get-ChildItem -Path ci/scripts, scripts -Recurse -File -Include *.sh, *.ps1 |
    Where-Object { $_.Name -notlike 'validate_parity.*' } |
    Select-String -Pattern '(^|[\s])wsl(\.exe)?[\s]'
if ($wslHits) {
    Write-ParityErr "WSL references found:"
    $wslHits | ForEach-Object { Write-Host $_.ToString() }
}

if ($errors -gt 0) {
    Write-Host ""
    Write-Host "[parity] FAIL: $errors error(s)"
    exit 1
}
Write-Host ""
Write-Host "[parity] OK"
