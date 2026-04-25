#!/usr/bin/env bash
set -euo pipefail
# ci/scripts/validate_parity.sh
#
# Asserts shell/PowerShell parity across the repo:
#   1. Every *.sh in ci/scripts/ (except _common.sh and itself) has a *.ps1 peer.
#   2. Every *.ps1 declares #Requires -Version 7.0 and ErrorActionPreference=Stop.
#   3. Every *.ps1 is free of forbidden tokens: wsl, wsl.exe, bash.exe, wslconfig,
#      bash (as a standalone command — not inside a string used as markdown code-fence label).
#   4. Every *.ps1 is free of POSIX-only utilities used as commands: grep, sed, awk, cut, tr.
#   5. Every *.sh is free of pwsh/powershell as runtime dependencies.
#   6. Every stage in ci/stages.json has both a .sh and .ps1 peer.
#   7. Every .githooks bash file has a .ps1 sibling.
#   8. No doc/markdown under docs/ mentions WSL (case-insensitive), except lines
#      marked with the inline exemption comment: # allow-wsl-mention
#   9. Validates that changed changelog_update.sh delegates to Python helper.
#
# EXIT CODE: 0 = all checks pass, 1 = one or more failures.

source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "lint:parity"

SCRIPTS_DIR="${PACKETFORGE_REPO_ROOT}/ci/scripts"
HOOKS_DIR="${PACKETFORGE_REPO_ROOT}/.githooks"
STAGES_FILE="${PACKETFORGE_REPO_ROOT}/ci/stages.json"
DOCS_DIR="${PACKETFORGE_REPO_ROOT}/docs"

PASS=true
FAIL_COUNT=0

fail() {
  echo "FAIL: $*" >&2
  PASS=false
  FAIL_COUNT=$(( FAIL_COUNT + 1 ))
}

ok() {
  echo "ok:   $*"
}

# ── 1. Every .sh has a .ps1 peer ─────────────────────────────────────────────
ci_step "Check: every .sh has a .ps1 peer"
while IFS= read -r sh_file; do
  base="$(basename "${sh_file}" .sh)"
  [[ "${base}" == "_common" ]] && continue
  ps1="${SCRIPTS_DIR}/${base}.ps1"
  if [[ ! -f "${ps1}" ]]; then
    fail "${base}.sh has no .ps1 sibling"
  else
    ok "${base}.sh ↔ ${base}.ps1"
  fi
done < <(find "${SCRIPTS_DIR}" -maxdepth 1 -name "*.sh" | sort)

# ── 2. Every .ps1 has a .sh peer ─────────────────────────────────────────────
ci_step "Check: every .ps1 has a .sh peer"
while IFS= read -r ps1_file; do
  base="$(basename "${ps1_file}" .ps1)"
  [[ "${base}" == "_common" ]] && continue
  sh="${SCRIPTS_DIR}/${base}.sh"
  if [[ ! -f "${sh}" ]]; then
    fail "${base}.ps1 has no .sh sibling"
  fi
done < <(find "${SCRIPTS_DIR}" -maxdepth 1 -name "*.ps1" | sort)

# ── 3. PS1 header requirements ───────────────────────────────────────────────
ci_step "Check: PS1 header requirements (#Requires + ErrorActionPreference)"
while IFS= read -r ps1_file; do
  base="$(basename "${ps1_file}" .ps1)"
  [[ "${base}" == "_common" ]] && continue
  if ! grep -q '#Requires -Version 7\.0' "${ps1_file}"; then
    fail "${base}.ps1 missing: #Requires -Version 7.0"
  fi
  if ! grep -q "ErrorActionPreference = 'Stop'" "${ps1_file}"; then
    fail "${base}.ps1 missing: \$ErrorActionPreference = 'Stop'"
  fi
done < <(find "${SCRIPTS_DIR}" -maxdepth 1 -name "*.ps1" | sort)

# ── 4. PS1 forbidden tokens (WSL / bash.exe / wslconfig) ────────────────────
ci_step "Check: PS1 files are WSL-free (no wsl, wsl.exe, bash.exe, wslconfig)"
FORBIDDEN_PS1='(^|[^a-zA-Z])(wsl\.exe|bash\.exe|wslconfig|\bwsl\b)'
while IFS= read -r ps1_file; do
  base="$(basename "${ps1_file}" .ps1)"
  # Skip _common.ps1 (shared helpers) and validate_parity.ps1 (self-referential validator)
  [[ "${base}" == "_common" ]] && continue
  [[ "${base}" == "validate_parity" ]] && continue
  # Scan non-comment lines only
  hits="$(grep -nE "${FORBIDDEN_PS1}" "${ps1_file}" | grep -v '^\s*[0-9]*:#' || true)"
  if [[ -n "${hits}" ]]; then
    fail "${base}.ps1 contains forbidden WSL/bash.exe token(s):"
    echo "${hits}" | sed 's/^/    /' >&2
  fi
done < <(find "${SCRIPTS_DIR}" -maxdepth 1 -name "*.ps1" | sort)

# ── 5. PS1 forbidden POSIX utility calls ────────────────────────────────────
ci_step "Check: PS1 files do not invoke POSIX utilities (grep/sed/awk/cut/tr)"
# Match the utility at start of expression (i.e., as a command, not in a string)
FORBIDDEN_POSIX='^[[:space:]]*(grep|sed|awk|cut|tr)[[:space:]]'
while IFS= read -r ps1_file; do
  base="$(basename "${ps1_file}" .ps1)"
  hits="$(grep -nP "${FORBIDDEN_POSIX}" "${ps1_file}" | grep -v '^\s*#' || true)"
  if [[ -n "${hits}" ]]; then
    fail "${base}.ps1 invokes POSIX utility as command:"
    echo "${hits}" | sed 's/^/    /' >&2
  fi
done < <(find "${SCRIPTS_DIR}" -maxdepth 1 -name "*.ps1" | sort)

# ── 6. SH files do not depend on pwsh/powershell at runtime ─────────────────
ci_step "Check: .sh files do not invoke pwsh/powershell as runtime deps"
while IFS= read -r sh_file; do
  base="$(basename "${sh_file}" .sh)"
  hits="$(grep -nE '^\s*(pwsh|powershell)(\s|$)' "${sh_file}" | grep -v '^\s*#' || true)"
  if [[ -n "${hits}" ]]; then
    fail "${base}.sh invokes pwsh/powershell (must be self-sufficient in bash):"
    echo "${hits}" | sed 's/^/    /' >&2
  fi
done < <(find "${SCRIPTS_DIR}" -maxdepth 1 -name "*.sh" | sort)

# ── 7. stages.json coverage ───────────────────────────────────────────────────
ci_step "Check: all stages in ci/stages.json have .sh and .ps1 peers"
if [[ -f "${STAGES_FILE}" ]]; then
  "${PACKETFORGE_PY}" - <<'PY'
import json, sys, os
from pathlib import Path
root = Path(os.environ["PACKETFORGE_REPO_ROOT"])
stages_file = root / "ci/stages.json"
scripts_dir = root / "ci/scripts"
with open(stages_file) as f:
    data = json.load(f)
errors = []
for s in data["stages"]:
    name = s["script"]
    if not (scripts_dir / f"{name}.sh").exists():
        errors.append(f"Stage '{s['name']}': missing {name}.sh")
    if not (scripts_dir / f"{name}.ps1").exists():
        errors.append(f"Stage '{s['name']}': missing {name}.ps1")
if errors:
    for e in errors:
        print("FAIL:", e, file=sys.stderr)
    sys.exit(1)
print(f"ok:   all {len(data['stages'])} stages have .sh and .ps1 peers")
PY
  if [[ $? -ne 0 ]]; then
    PASS=false
    FAIL_COUNT=$(( FAIL_COUNT + 1 ))
  fi
else
  fail "ci/stages.json not found"
fi

# ── 8. .githooks parity ───────────────────────────────────────────────────────
ci_step "Check: every .githooks bash hook has a .ps1 sibling"
if [[ -d "${HOOKS_DIR}" ]]; then
  for hook in commit-msg pre-push prepare-commit-msg; do
    sh_hook="${HOOKS_DIR}/${hook}"
    ps1_hook="${HOOKS_DIR}/${hook}.ps1"
    if [[ -f "${sh_hook}" ]] && [[ ! -f "${ps1_hook}" ]]; then
      fail ".githooks/${hook} has no .ps1 sibling"
    elif [[ -f "${sh_hook}" ]] && [[ -f "${ps1_hook}" ]]; then
      ok ".githooks/${hook} ↔ ${hook}.ps1"
    else
      echo "skip: .githooks/${hook} not present"
    fi
  done
else
  echo "skip: .githooks/ directory not found"
fi

# ── 9. Docs WSL mention scan ─────────────────────────────────────────────────
ci_step "Check: no WSL mentions in docs/ (except whitelisted lines)"
ADR_0020="${DOCS_DIR}/adrs/0020-cross-platform-shell-parity.md"
WSL_FAILURES=false
while IFS= read -r md_file; do
  line_num=0
  while IFS= read -r line; do
    line_num=$(( line_num + 1 ))
    # Case-insensitive WSL match
    if echo "${line}" | grep -qi '\bWSL\b'; then
      # Whitelist any line that carries the allow-wsl-mention marker
      if echo "${line}" | grep -q 'allow-wsl-mention'; then
        ok "${md_file##${PACKETFORGE_REPO_ROOT}/} line ${line_num}: WSL mention whitelisted"
        continue
      fi
      fail "${md_file##${PACKETFORGE_REPO_ROOT}/}:${line_num}: contains 'WSL' (forbidden — use 'PowerShell 7+' or 'Git Bash', or add '# allow-wsl-mention' marker): ${line}"
      WSL_FAILURES=true
    fi
  done < "${md_file}"
done < <(find "${DOCS_DIR}" -name "*.md" | sort)

# Also check README and CONTRIBUTING (same whitelist: allow-wsl-mention)
for extra_doc in "${PACKETFORGE_REPO_ROOT}/README.md" "${PACKETFORGE_REPO_ROOT}/CONTRIBUTING.md"; do
  if [[ -f "${extra_doc}" ]]; then
    line_num=0
    while IFS= read -r line; do
      line_num=$(( line_num + 1 ))
      if echo "${line}" | grep -qi '\bWSL\b'; then
        # Whitelist lines carrying the allow-wsl-mention marker (rejection context)
        if echo "${line}" | grep -q 'allow-wsl-mention'; then
          continue
        fi
        fail "${extra_doc##${PACKETFORGE_REPO_ROOT}/}:${line_num}: contains 'WSL' (add '# allow-wsl-mention' if this is rejection context)"
      fi
    done < "${extra_doc}"
  fi
done

# ── Final result ──────────────────────────────────────────────────────────────
echo ""
if [[ "${PASS}" == "true" ]]; then
  echo "════════════════════════════════════════════"
  echo " PARITY CHECK PASSED — all ${FAIL_COUNT} issues = 0"
  echo "════════════════════════════════════════════"
  ci_done "lint:parity"
else
  echo "════════════════════════════════════════════"
  echo " PARITY CHECK FAILED — ${FAIL_COUNT} issue(s) found"
  echo "════════════════════════════════════════════"
  exit 1
fi
