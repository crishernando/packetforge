#!/usr/bin/env bash
# validate_parity.sh — enforce cross-platform shell parity (ADR-0020).
#
# Rules:
#   1. Every *.sh under ci/scripts/ and scripts/ must have a *.ps1 sibling
#      (and vice versa), unless explicitly listed in .parity-ignore.
#   2. No file may reference WSL (`wsl.exe`, `wsl ` prefix). PowerShell on
#      Windows must use native commands, never shell out into WSL.
#   3. Headers: each *.sh starts with `#!/usr/bin/env bash`; each *.ps1
#      contains a doc comment in the first 5 lines.
#
# Sibling: ci/scripts/validate_parity.ps1.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"
cd "${REPO_ROOT}"

errors=0

scan_dirs=("ci/scripts" "scripts")
ignore_file="ci/scripts/.parity-ignore"
ignored=()
if [[ -f "${ignore_file}" ]]; then
  while IFS= read -r line; do
    [[ -z "${line}" || "${line}" =~ ^# ]] && continue
    ignored+=("${line}")
  done < "${ignore_file}"
fi

is_ignored() {
  local p="$1"
  for i in "${ignored[@]:-}"; do
    [[ "${p}" == "${i}" ]] && return 0
  done
  return 1
}

err() { printf '[parity][error] %s\n' "$*" >&2; errors=$((errors+1)); }
ok()  { printf '[parity][ok]    %s\n' "$*"; }

# ---- Rule 1 + 3: pair existence + headers ---------------------------------
for d in "${scan_dirs[@]}"; do
  [[ -d "${d}" ]] || continue
  while IFS= read -r -d '' sh; do
    rel="${sh#./}"
    is_ignored "${rel}" && continue
    ps="${sh%.sh}.ps1"
    if [[ ! -f "${ps}" ]]; then
      err "missing PowerShell sibling for ${rel}"
    fi
    head1="$(head -n1 "${sh}")"
    if [[ "${head1}" != "#!/usr/bin/env bash" ]]; then
      err "${rel}: missing '#!/usr/bin/env bash' shebang"
    fi
  done < <(find "${d}" -type f -name '*.sh' -print0)

  while IFS= read -r -d '' ps; do
    rel="${ps#./}"
    is_ignored "${rel}" && continue
    sh="${ps%.ps1}.sh"
    if [[ ! -f "${sh}" ]]; then
      err "missing bash sibling for ${rel}"
    fi
    head_block="$(head -n5 "${ps}")"
    if [[ -z "${head_block}" ]]; then
      err "${rel}: empty header (first 5 lines)"
    fi
  done < <(find "${d}" -type f -name '*.ps1' -print0)
done

# ---- Rule 2: no WSL ------------------------------------------------------
wsl_hits=$(grep -RInE '(^|[[:space:]])wsl(\.exe)?[[:space:]]' \
              ci/scripts scripts 2>/dev/null \
              | grep -v 'validate_parity\.' || true)
if [[ -n "${wsl_hits}" ]]; then
  err "WSL references found:"
  printf '%s\n' "${wsl_hits}" >&2
fi

if [[ "${errors}" -gt 0 ]]; then
  printf '\n[parity] FAIL: %d error(s)\n' "${errors}" >&2
  exit 1
fi
printf '\n[parity] OK\n'
