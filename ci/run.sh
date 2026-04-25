#!/usr/bin/env bash
set -euo pipefail
# ci/run.sh — cross-platform CI stage launcher (bash/Linux/macOS).
#
# Usage:  bash ci/run.sh <stage>
# Stages: see ci/stages.json
#
# Example:
#   bash ci/run.sh lint
#   bash ci/run.sh test-unit
#   bash ci/run.sh ci-local

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
STAGES_JSON="${REPO_ROOT}/ci/stages.json"
SCRIPTS_DIR="${REPO_ROOT}/ci/scripts"

if [[ $# -eq 0 ]]; then
  echo "Usage: bash ci/run.sh <stage>"
  echo ""
  echo "Available stages:"
  python3 -c "
import json
with open('${STAGES_JSON}') as f:
    data = json.load(f)
for s in data['stages']:
    print(f\"  {s['name']:<25} {s['description']}\")
"
  exit 0
fi

STAGE="$1"
shift || true

# Look up the script name from stages.json
SCRIPT_NAME="$(python3 -c "
import json, sys
with open('${STAGES_JSON}') as f:
    data = json.load(f)
for s in data['stages']:
    if s['name'] == '${STAGE}':
        print(s['script'])
        sys.exit(0)
print('', end='')
sys.exit(1)
" 2>/dev/null || true)"

if [[ -z "${SCRIPT_NAME}" ]]; then
  echo "ERROR: Unknown stage '${STAGE}'. Run 'bash ci/run.sh' for a list of available stages." >&2
  exit 1
fi

SCRIPT="${SCRIPTS_DIR}/${SCRIPT_NAME}.sh"
if [[ ! -f "${SCRIPT}" ]]; then
  echo "ERROR: Script not found: ${SCRIPT}" >&2
  exit 1
fi

exec bash "${SCRIPT}" "$@"
