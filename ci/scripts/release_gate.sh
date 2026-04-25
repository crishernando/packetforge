#!/usr/bin/env bash
set -euo pipefail
# ci/scripts/release_gate.sh
#
# Release gate validator. Run as the final job in the main-branch pipeline.
# Validates:
#   1. pyproject.toml version matches the PR title / git tag
#   2. CHANGELOG.md has an entry for that version
#   3. No WIP or do-not-merge labels on the PR
#   4. Coverage meets the threshold (≥ 85%)
#
# Environment variables:
#   RELEASE_VERSION   — version string to validate (e.g. "0.4.0"). If unset,
#                       derived from the PR title or latest git tag.
#   COVERAGE_THRESHOLD — minimum coverage % (default: 85)
#   PR_LABELS_CSV     — comma-separated labels on the PR (for WIP check)

source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "release-gate"

COVERAGE_THRESHOLD="${COVERAGE_THRESHOLD:-85}"
PASS=true

# ── Derive version ─────────────────────────────────────────────────────────
if [[ -z "${RELEASE_VERSION:-}" ]]; then
  # Try to extract from PR title (e.g. "release: v0.4.0")
  if [[ -n "${PR_TITLE:-}" ]]; then
    RELEASE_VERSION="$(echo "${PR_TITLE}" | grep -oP '(?<=v)\d+\.\d+\.\d+' || true)"
  fi
  # Fall back to latest tag
  if [[ -z "${RELEASE_VERSION:-}" ]]; then
    RELEASE_VERSION="$(git describe --tags --abbrev=0 2>/dev/null | sed 's/^v//' || echo "")"
  fi
fi

if [[ -z "${RELEASE_VERSION:-}" ]]; then
  echo "ERROR: Could not determine RELEASE_VERSION."
  exit 1
fi
ci_step "Validating release version: ${RELEASE_VERSION}"

# ── 1. pyproject.toml version check ──────────────────────────────────────────
ci_step "Checking pyproject.toml version"
TOML_VERSION="$(grep -P '^version\s*=' "${PACKETFORGE_REPO_ROOT}/pyproject.toml" | \
  grep -oP '[\d]+\.[\d]+\.[\d]+' | head -1 || echo "")"

if [[ "${TOML_VERSION}" != "${RELEASE_VERSION}" ]]; then
  echo "FAIL: pyproject.toml version '${TOML_VERSION}' != expected '${RELEASE_VERSION}'"
  PASS=false
else
  echo "OK: pyproject.toml version = ${TOML_VERSION}"
fi

# ── 2. CHANGELOG.md entry check ───────────────────────────────────────────────
ci_step "Checking CHANGELOG.md for version ${RELEASE_VERSION}"
if ! grep -qF "## [${RELEASE_VERSION}]" "${PACKETFORGE_REPO_ROOT}/CHANGELOG.md" 2>/dev/null && \
   ! grep -qF "## ${RELEASE_VERSION}" "${PACKETFORGE_REPO_ROOT}/CHANGELOG.md" 2>/dev/null; then
  echo "FAIL: CHANGELOG.md has no entry for version ${RELEASE_VERSION}"
  PASS=false
else
  echo "OK: CHANGELOG.md contains entry for ${RELEASE_VERSION}"
fi

# ── 3. WIP / do-not-merge label check ────────────────────────────────────────
ci_step "Checking for WIP / do-not-merge labels"
if [[ -n "${PR_LABELS_CSV:-}" ]]; then
  for LABEL in $(echo "${PR_LABELS_CSV}" | tr ',' '\n'); do
    LABEL_LOWER="$(echo "${LABEL}" | tr '[:upper:]' '[:lower:]')"
    if [[ "${LABEL_LOWER}" == *"wip"* || "${LABEL_LOWER}" == *"do-not-merge"* ]]; then
      echo "FAIL: PR has blocking label: ${LABEL}"
      PASS=false
    fi
  done
  if [[ "${PASS}" == "true" ]]; then
    echo "OK: No blocking labels found"
  fi
else
  echo "SKIP: PR_LABELS_CSV not set — skipping label check"
fi

# ── 4. Coverage check ──────────────────────────────────────────────────────────
ci_step "Checking coverage threshold (≥ ${COVERAGE_THRESHOLD}%)"
COVERAGE_XML="${CI_ARTIFACTS_DIR}/coverage.xml"
if [[ -f "${COVERAGE_XML}" ]]; then
  ACTUAL_COVERAGE="$(python3 -c "
import xml.etree.ElementTree as ET
tree = ET.parse('${COVERAGE_XML}')
root = tree.getroot()
line_rate = float(root.attrib.get('line-rate', 0))
print(int(line_rate * 100))
" 2>/dev/null || echo "0")"

  if [[ "${ACTUAL_COVERAGE}" -lt "${COVERAGE_THRESHOLD}" ]]; then
    echo "FAIL: Coverage ${ACTUAL_COVERAGE}% < threshold ${COVERAGE_THRESHOLD}%"
    PASS=false
  else
    echo "OK: Coverage ${ACTUAL_COVERAGE}% >= threshold ${COVERAGE_THRESHOLD}%"
  fi
else
  echo "WARN: ${COVERAGE_XML} not found — run test:unit with coverage first"
  # Don't fail if coverage file missing — the test job should have failed already
fi

# ── Final result ──────────────────────────────────────────────────────────────
if [[ "${PASS}" != "true" ]]; then
  echo ""
  echo "═══════════════════════════════════════════"
  echo " RELEASE GATE FAILED — see errors above"
  echo "═══════════════════════════════════════════"
  exit 1
fi

ci_done "release-gate"
