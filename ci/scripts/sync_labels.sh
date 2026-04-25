#!/usr/bin/env bash
set -euo pipefail
# ci/scripts/sync_labels.sh
#
# Syncs GitHub labels from .github/labels.yml using `gh label create`.
# Idempotent — uses --force to update existing labels.
#
# Requires: gh CLI, python3 (for YAML parsing)

source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "sync-labels"

: "${GH_TOKEN:?GH_TOKEN must be set}"
: "${REPO:?REPO must be set}"
export GH_TOKEN

LABELS_FILE="${PACKETFORGE_REPO_ROOT}/.github/labels.yml"

ci_step "Syncing labels from ${LABELS_FILE}"

python3 - <<PYEOF
import yaml, subprocess, sys

with open("${LABELS_FILE}") as f:
    data = yaml.safe_load(f)

labels = data.get("labels", [])
errors = []
for label in labels:
    name = label["name"]
    color = label.get("color", "ededed")
    description = label.get("description", "")
    cmd = [
        "gh", "label", "create", name,
        "--repo", "${REPO}",
        "--color", color,
        "--description", description,
        "--force",
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode == 0:
        print(f"  ✓ {name}")
    else:
        print(f"  ✗ {name}: {result.stderr.strip()}", file=sys.stderr)
        errors.append(name)

if errors:
    print(f"\nFailed labels: {errors}", file=sys.stderr)
    sys.exit(1)
else:
    print(f"\nAll {len(labels)} labels synced.")
PYEOF

ci_done "sync-labels"
