#!/usr/bin/env bash
# Enforce cross-platform parity:
#   - every .sh in ci/scripts/ has a .ps1 sibling
#   - every .ps1 in ci/scripts/ has a .sh sibling
#   - no WSL references anywhere in the repo
set -euo pipefail

SCRIPT_DIR="ci/scripts"
IGNORE_FILE="$SCRIPT_DIR/.parity-ignore"
fail=0

is_ignored() {
  local name="$1"
  [[ -f "$IGNORE_FILE" ]] || return 1
  grep -Fxq "$name" "$IGNORE_FILE"
}

# .sh -> .ps1
while IFS= read -r -d '' sh; do
  bn="$(basename "$sh")"
  if is_ignored "$bn"; then continue; fi
  base="${sh%.sh}"
  if [[ ! -f "${base}.ps1" ]]; then
    echo "MISSING PowerShell sibling for: $sh"
    fail=1
  fi
done < <(find "$SCRIPT_DIR" -maxdepth 2 -type f -name "*.sh" -print0)

# .ps1 -> .sh
while IFS= read -r -d '' ps; do
  bn="$(basename "$ps")"
  if is_ignored "${bn%.ps1}.sh"; then continue; fi
  base="${ps%.ps1}"
  if [[ ! -f "${base}.sh" ]]; then
    echo "MISSING bash sibling for: $ps"
    fail=1
  fi
done < <(find "$SCRIPT_DIR" -maxdepth 2 -type f -name "*.ps1" -print0)

# WSL references
if grep -RIn --include='*.sh' --include='*.ps1' --include='*.yml' --include='*.yaml' --include='*.md' \
     -E '(\bwsl\b|\bwsl\.exe\b|\bwsl --)' . 2>/dev/null \
     | grep -v '/skills/' \
     | grep -v 'validate_parity'; then
  echo "FORBIDDEN WSL reference found"
  fail=1
fi

if [[ $fail -ne 0 ]]; then
  echo "Parity validation FAILED"
  exit 1
fi

echo "Parity validation PASSED"
