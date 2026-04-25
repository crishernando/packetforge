#!/usr/bin/env bash
set -euo pipefail
# ci/scripts/changelog_update.sh
#
# Generates a CHANGELOG entry from commits since the last git tag.
# Grouped by Conventional Commits type.
#
# Identical output on GitHub Actions, GitLab CI, or local invocation.
# No external service dependency — only `git`.
#
# Usage:
#   bash ci/scripts/changelog_update.sh                 # updates CHANGELOG.md
#   bash ci/scripts/changelog_update.sh --stdout        # prints to stdout only
#   bash ci/scripts/changelog_update.sh --version 0.4.0 # override version

source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "changelog-update"

STDOUT_ONLY=false
VERSION_OVERRIDE=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --stdout) STDOUT_ONLY=true; shift ;;
    --version) VERSION_OVERRIDE="$2"; shift 2 ;;
    *) echo "Unknown argument: $1"; exit 1 ;;
  esac
done

cd "${PACKETFORGE_REPO_ROOT}"

# ── Determine version ────────────────────────────────────────────────────────
if [[ -n "${VERSION_OVERRIDE}" ]]; then
  VERSION="${VERSION_OVERRIDE}"
elif [[ -n "${RELEASE_VERSION:-}" ]]; then
  VERSION="${RELEASE_VERSION}"
else
  # Read from pyproject.toml
  VERSION="$(grep -P '^version\s*=' pyproject.toml | grep -oP '[\d]+\.[\d]+\.[\d]+' | head -1 || echo "0.0.0")"
fi
RELEASE_DATE="$(date -u +%Y-%m-%d)"

# ── Find last tag ─────────────────────────────────────────────────────────────
LAST_TAG="$(git describe --tags --abbrev=0 2>/dev/null || true)"
if [[ -n "${LAST_TAG}" ]]; then
  ci_step "Generating changelog from ${LAST_TAG}..HEAD"
  LOG_RANGE="${LAST_TAG}..HEAD"
else
  ci_step "No previous tag found — generating from all commits"
  LOG_RANGE=""
fi

# ── Collect commits by type ───────────────────────────────────────────────────
python3 - <<'PYEOF' "${LOG_RANGE}" "${VERSION}" "${RELEASE_DATE}" "${STDOUT_ONLY}" "${PACKETFORGE_REPO_ROOT}"
import subprocess, sys, re

log_range = sys.argv[1]
version = sys.argv[2]
release_date = sys.argv[3]
stdout_only = sys.argv[4] == "true"
repo_root = sys.argv[5]

# Get commit log
cmd = ["git", "log", "--pretty=format:%H %s"]
if log_range:
    cmd.append(log_range)
result = subprocess.run(cmd, capture_output=True, text=True, cwd=repo_root)
commits = result.stdout.strip().splitlines()

# Parse conventional commits
# Groups and their display names (ordered)
GROUP_ORDER = [
    ("feat",     "Features"),
    ("fix",      "Bug Fixes"),
    ("security", "Security"),
    ("perf",     "Performance Improvements"),
    ("refactor", "Refactoring"),
    ("build",    "Build System"),
    ("ci",       "CI / CD"),
    ("docs",     "Documentation"),
    ("test",     "Tests"),
    ("chore",    "Chores"),
    ("release",  "Releases"),
    ("revert",   "Reverts"),
    ("other",    "Other Changes"),
]

groups: dict[str, list[str]] = {k: [] for k, _ in GROUP_ORDER}
pattern = re.compile(r"^([a-zA-Z]+)(?:\(([^)]+)\))?(!)?:\s+(.+)$")

breaking_notes: list[str] = []

for line in commits:
    if not line.strip():
        continue
    sha, _, subject = line.partition(" ")
    sha_short = sha[:7]
    m = pattern.match(subject)
    if m:
        ctype = m.group(1).lower()
        scope = m.group(2)
        breaking = m.group(3)
        desc = m.group(4)
        scope_str = f"**{scope}**: " if scope else ""
        entry = f"- {scope_str}{desc} (`{sha_short}`)"
        if breaking:
            entry += " ⚠️ **BREAKING**"
            breaking_notes.append(f"- {desc}")
        if ctype in groups:
            groups[ctype].append(entry)
        else:
            groups["other"].append(entry)
    else:
        # Non-conventional commit — put in other
        groups["other"].append(f"- {subject} (`{sha_short}`)")

# Build the changelog section
lines = [f"## [{version}] — {release_date}", ""]

if breaking_notes:
    lines.append("### ⚠️ Breaking Changes")
    lines.extend(breaking_notes)
    lines.append("")

has_content = False
for group_key, group_name in GROUP_ORDER:
    entries = groups.get(group_key, [])
    if entries:
        lines.append(f"### {group_name}")
        lines.extend(entries)
        lines.append("")
        has_content = True

if not has_content:
    lines.append("_No user-facing changes in this release._")
    lines.append("")

entry_text = "\n".join(lines)

if stdout_only == "true":
    print(entry_text)
else:
    # Prepend to CHANGELOG.md after the title line
    changelog_path = f"{repo_root}/CHANGELOG.md"
    try:
        with open(changelog_path) as f:
            existing = f.read()
    except FileNotFoundError:
        existing = "# Changelog\n\nAll notable changes to this project will be documented here.\n\n"

    # Insert after the first H1 line
    lines_existing = existing.split("\n")
    insert_at = 0
    for i, l in enumerate(lines_existing):
        if l.startswith("# "):
            insert_at = i + 1
            break
    # Skip blank lines after the title
    while insert_at < len(lines_existing) and not lines_existing[insert_at].strip():
        insert_at += 1

    new_content = "\n".join(
        lines_existing[:insert_at] + [""] + entry_text.split("\n") + lines_existing[insert_at:]
    )
    with open(changelog_path, "w") as f:
        f.write(new_content)
    print(f"CHANGELOG.md updated with v{version} entry.")

PYEOF

ci_done "changelog-update"
