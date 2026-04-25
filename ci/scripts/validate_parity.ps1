#!/usr/bin/env pwsh
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. "$PSScriptRoot/_common.ps1"

Write-CiBanner 'lint:parity'

$scriptsDir  = Join-Path $env:PACKETFORGE_REPO_ROOT 'ci' 'scripts'
$hooksDir    = Join-Path $env:PACKETFORGE_REPO_ROOT '.githooks'
$stagesFile  = Join-Path $env:PACKETFORGE_REPO_ROOT 'ci' 'stages.json'
$docsDir     = Join-Path $env:PACKETFORGE_REPO_ROOT 'docs'
$adr0020     = Join-Path $docsDir 'adrs' '0020-cross-platform-shell-parity.md'

$pass      = $true
$failCount = 0

function Write-Fail {
    param([string]$Msg)
    Write-Host "FAIL: $Msg" -ForegroundColor Red
    $script:pass = $false
    $script:failCount++
}

function Write-Ok {
    param([string]$Msg)
    Write-Host "ok:   $Msg" -ForegroundColor Green
}

# ── 1. Every .sh has a .ps1 peer ─────────────────────────────────────────────
Write-CiStep "Check: every .sh has a .ps1 peer"
Get-ChildItem $scriptsDir -Filter '*.sh' | Sort-Object Name | ForEach-Object {
    $base = $_.BaseName
    if ($base -eq '_common') { return }
    $ps1 = Join-Path $scriptsDir "$base.ps1"
    if (-not (Test-Path $ps1)) { Write-Fail "$base.sh has no .ps1 sibling" }
    else { Write-Ok "$base.sh <-> $base.ps1" }
}

# ── 2. Every .ps1 has a .sh peer ─────────────────────────────────────────────
Write-CiStep "Check: every .ps1 has a .sh peer"
Get-ChildItem $scriptsDir -Filter '*.ps1' | Sort-Object Name | ForEach-Object {
    $base = $_.BaseName
    if ($base -eq '_common') { return }
    $sh = Join-Path $scriptsDir "$base.sh"
    if (-not (Test-Path $sh)) { Write-Fail "$base.ps1 has no .sh sibling" }
}

# ── 3. PS1 header requirements ───────────────────────────────────────────────
Write-CiStep "Check: PS1 header requirements (#Requires + ErrorActionPreference)"
Get-ChildItem $scriptsDir -Filter '*.ps1' | Sort-Object Name | ForEach-Object {
    $base    = $_.BaseName
    if ($base -eq '_common') { return }
    $content = Get-Content $_.FullName -Raw
    if ($content -notmatch '#Requires -Version 7\.0') {
        Write-Fail "$base.ps1 missing: #Requires -Version 7.0"
    }
    if ($content -notmatch "ErrorActionPreference = 'Stop'") {
        Write-Fail "$base.ps1 missing: `$ErrorActionPreference = 'Stop'"
    }
}

# ── 4. PS1 forbidden WSL/bash.exe tokens ─────────────────────────────────────
Write-CiStep "Check: PS1 files are WSL-free (no wsl, wsl.exe, bash.exe, wslconfig)"
$forbiddenPs1 = [regex]'(?i)\b(wsl\.exe|bash\.exe|wslconfig|wsl)\b'
Get-ChildItem $scriptsDir -Filter '*.ps1' | Sort-Object Name | ForEach-Object {
    $base  = $_.BaseName
    $lines = Get-Content $_.FullName
    $lineNum = 0
    foreach ($line in $lines) {
        $lineNum++
        # Skip pure comment lines
        if ($line.TrimStart() -match '^#') { continue }
        if ($forbiddenPs1.IsMatch($line)) {
            Write-Fail "$base.ps1 line $lineNum`: forbidden WSL/bash.exe token: $line"
        }
    }
}

# ── 5. PS1 forbidden POSIX utility calls ─────────────────────────────────────
Write-CiStep "Check: PS1 files do not invoke POSIX utilities as commands"
$posixPattern = [regex]'^\s*(grep|sed|awk|cut|tr)\s'
Get-ChildItem $scriptsDir -Filter '*.ps1' | Sort-Object Name | ForEach-Object {
    $base  = $_.BaseName
    $lines = Get-Content $_.FullName
    $lineNum = 0
    foreach ($line in $lines) {
        $lineNum++
        if ($line.TrimStart() -match '^#') { continue }
        if ($posixPattern.IsMatch($line)) {
            Write-Fail "$base.ps1 line $lineNum`: POSIX utility invoked as command: $line"
        }
    }
}

# ── 6. SH files do not depend on pwsh at runtime ─────────────────────────────
Write-CiStep "Check: .sh files do not invoke pwsh/powershell as runtime"
$pwshPattern = [regex]'^\s*(pwsh|powershell)(\s|$)'
Get-ChildItem $scriptsDir -Filter '*.sh' | Sort-Object Name | ForEach-Object {
    $base  = $_.BaseName
    $lines = Get-Content $_.FullName
    $lineNum = 0
    foreach ($line in $lines) {
        $lineNum++
        if ($line.TrimStart() -match '^#') { continue }
        if ($pwshPattern.IsMatch($line)) {
            Write-Fail "$base.sh line $lineNum`: invokes pwsh/powershell (must be bash-self-sufficient): $line"
        }
    }
}

# ── 7. stages.json coverage ───────────────────────────────────────────────────
Write-CiStep "Check: all stages in ci/stages.json have .sh and .ps1 peers"
if (Test-Path $stagesFile) {
    $stages = (Get-Content $stagesFile | ConvertFrom-Json).stages
    foreach ($s in $stages) {
        $name = $s.script
        $shPath  = Join-Path $scriptsDir "$name.sh"
        $ps1Path = Join-Path $scriptsDir "$name.ps1"
        if (-not (Test-Path $shPath))  { Write-Fail "Stage '$($s.name)': missing $name.sh" }
        if (-not (Test-Path $ps1Path)) { Write-Fail "Stage '$($s.name)': missing $name.ps1" }
    }
    Write-Ok "Checked $($stages.Count) stages from ci/stages.json"
} else {
    Write-Fail "ci/stages.json not found"
}

# ── 8. .githooks parity ───────────────────────────────────────────────────────
Write-CiStep "Check: .githooks bash hooks have .ps1 siblings"
if (Test-Path $hooksDir) {
    foreach ($hookName in @('commit-msg', 'pre-push', 'prepare-commit-msg')) {
        $shHook  = Join-Path $hooksDir $hookName
        $ps1Hook = Join-Path $hooksDir "$hookName.ps1"
        if ((Test-Path $shHook) -and -not (Test-Path $ps1Hook)) {
            Write-Fail ".githooks/$hookName has no .ps1 sibling"
        } elseif ((Test-Path $shHook) -and (Test-Path $ps1Hook)) {
            Write-Ok ".githooks/$hookName <-> $hookName.ps1"
        }
    }
}

# ── 9. Docs WSL scan ──────────────────────────────────────────────────────────
Write-CiStep "Check: no WSL mentions in docs/ (except whitelisted lines)"
$wslPattern = [regex]'(?i)\bWSL\b'
$mdFiles    = Get-ChildItem $docsDir -Filter '*.md' -Recurse
$mdFiles   += @(
    (Get-Item (Join-Path $env:PACKETFORGE_REPO_ROOT 'README.md')     -ErrorAction SilentlyContinue),
    (Get-Item (Join-Path $env:PACKETFORGE_REPO_ROOT 'CONTRIBUTING.md') -ErrorAction SilentlyContinue)
) | Where-Object { $_ }

foreach ($mdFile in $mdFiles) {
    $lines   = Get-Content $mdFile.FullName
    $lineNum = 0
    foreach ($line in $lines) {
        $lineNum++
        if ($wslPattern.IsMatch($line)) {
            # Whitelist: ADR-0020 lines with allow-wsl-mention marker
            if ($mdFile.FullName -eq $adr0020 -and $line -match 'allow-wsl-mention') {
                Write-Ok "ADR-0020 line $lineNum`: WSL mention whitelisted"
                continue
            }
            Write-Fail "$($mdFile.FullName -replace [regex]::Escape($env:PACKETFORGE_REPO_ROOT + [IO.Path]::DirectorySeparatorChar), ''):$lineNum`: contains 'WSL' (forbidden)"
        }
    }
}

# ── Final ─────────────────────────────────────────────────────────────────────
Write-Host ""
if ($pass) {
    Write-Host "════════════════════════════════════════════" -ForegroundColor Green
    Write-Host " PARITY CHECK PASSED — 0 issues" -ForegroundColor Green
    Write-Host "════════════════════════════════════════════" -ForegroundColor Green
    Write-CiDone 'lint:parity'
} else {
    Write-Host "════════════════════════════════════════════" -ForegroundColor Red
    Write-Host " PARITY CHECK FAILED — $failCount issue(s)" -ForegroundColor Red
    Write-Host "════════════════════════════════════════════" -ForegroundColor Red
    exit 1
}
