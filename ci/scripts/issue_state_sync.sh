#!/usr/bin/env bash
set -euo pipefail
# ci/scripts/issue_state_sync.sh
#
# Syncs issue state labels based on PR lifecycle events.
# Called by .github/workflows/issue-state-sync.yml.
#
# Environment variables:
#   GH_TOKEN          — GitHub token
#   REPO              — owner/repo
#   PR_NUMBER         — pull request number
#   PR_ACTION         — opened | closed | ready_for_review | converted_to_draft
#   PR_MERGED         — "true" if the PR was merged (only relevant when action=closed)
#   PR_BASE_BRANCH    — target branch of the PR
#   PR_BODY           — PR description body (used to extract Closes #N)

source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "issue-state-sync"

: "${GH_TOKEN:?GH_TOKEN must be set}"
: "${REPO:?REPO must be set}"
: "${PR_NUMBER:?PR_NUMBER must be set}"
: "${PR_ACTION:?PR_ACTION must be set}"
export GH_TOKEN

# ── Extract issue numbers from PR body ───────────────────────────────────────
ISSUE_NUMBERS="$(echo "${PR_BODY:-}" | \
  python3 -c "
import sys, re
body = sys.stdin.read()
# Match 'Closes #N', 'Fixes #N', 'Resolves #N' (case-insensitive)
pattern = r'(?:closes|fixes|resolves)\s+#(\d+)'
matches = re.findall(pattern, body, re.IGNORECASE)
print(' '.join(set(matches)))
")"

if [[ -z "${ISSUE_NUMBERS}" ]]; then
  ci_step "No linked issues found in PR body — nothing to sync."
  exit 0
fi

ci_step "Linked issues: ${ISSUE_NUMBERS}"

update_issue_labels() {
  local issue_number="$1"
  local remove_labels_py="$2"
  local add_labels_py="$3"

  CURRENT_LABELS="$(gh api "repos/${REPO}/issues/${issue_number}" --jq '[.labels[].name]')"
  NEW_LABELS="$(echo "${CURRENT_LABELS}" | python3 -c "
import sys, json
labels = json.load(sys.stdin)
remove = ${remove_labels_py}
add = ${add_labels_py}
labels = [l for l in labels if l not in remove]
for a in add:
    if a not in labels:
        labels.append(a)
print(json.dumps(labels))
")"

  gh api \
    --method PATCH \
    "repos/${REPO}/issues/${issue_number}" \
    --field "labels=${NEW_LABELS}"
}

for ISSUE in ${ISSUE_NUMBERS}; do
  ci_step "Processing issue #${ISSUE} — action: ${PR_ACTION}"

  case "${PR_ACTION}" in
    opened|ready_for_review)
      # PR opened or moved to ready: set in-review
      update_issue_labels "${ISSUE}" \
        "['state:ready', 'state:in-progress', 'state:blocked']" \
        "['state:in-review']"
      # Link the PR in a comment
      gh api \
        --method POST \
        "repos/${REPO}/issues/${ISSUE}/comments" \
        --field "body=PR #${PR_NUMBER} has been opened targeting \`${PR_BASE_BRANCH:-dev}\`. Issue moved to \`state:in-review\`."
      ;;

    converted_to_draft)
      # PR reverted to draft: back to in-progress
      update_issue_labels "${ISSUE}" \
        "['state:in-review']" \
        "['state:in-progress']"
      ;;

    closed)
      if [[ "${PR_MERGED:-false}" == "true" ]]; then
        # Merged into dev (or main): done
        update_issue_labels "${ISSUE}" \
          "['state:in-review', 'state:in-progress', 'state:ready']" \
          "['state:done', 'branch:merged']"
        # Close the issue
        gh api \
          --method PATCH \
          "repos/${REPO}/issues/${ISSUE}" \
          --field "state=closed" \
          --field "state_reason=completed"
        gh api \
          --method POST \
          "repos/${REPO}/issues/${ISSUE}/comments" \
          --field "body=PR #${PR_NUMBER} has been merged. Issue closed automatically."
      else
        # PR closed without merge: revert to ready
        update_issue_labels "${ISSUE}" \
          "['state:in-review', 'state:in-progress']" \
          "['state:ready']"
        gh api \
          --method POST \
          "repos/${REPO}/issues/${ISSUE}/comments" \
          --field "body=PR #${PR_NUMBER} was closed without merging. Issue reverted to \`state:ready\`."
      fi
      ;;
  esac
done

ci_done "issue-state-sync"
