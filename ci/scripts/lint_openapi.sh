#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "lint:openapi (Spectral)"

SPEC="${PACKETFORGE_REPO_ROOT}/specs/openapi/gateway.yaml"
RULESET="${PACKETFORGE_REPO_ROOT}/specs/spectral.yaml"

if [[ ! -f "$SPEC" ]]; then
  echo "[fail] OpenAPI spec missing: $SPEC" >&2
  exit 2
fi

# Always validate that the OpenAPI YAML at least parses, even without Spectral.
ci_step "validating $SPEC parses as YAML"
"${PACKETFORGE_PY}" - <<PY
import sys, yaml
with open("${SPEC}", "r", encoding="utf-8") as fh:
    data = yaml.safe_load(fh)
assert isinstance(data, dict), "OpenAPI doc must be a YAML mapping"
assert data.get("openapi", "").startswith("3."), "openapi version must be 3.x"
print("[ok] OpenAPI YAML parses; openapi:", data.get("openapi"))
PY

# Spectral via npx (no-install) — works whether installed locally or not.
if command -v npx >/dev/null 2>&1; then
  if npx --no-install --yes @stoplight/spectral-cli --version >/dev/null 2>&1; then
    ci_run npx --no-install @stoplight/spectral-cli lint \
      --ruleset "$RULESET" "$SPEC"
  else
    echo "[skip] @stoplight/spectral-cli not installed; run ci/scripts/setup_npm.sh first."
  fi
else
  echo "[skip] npx not on PATH; Spectral lint skipped."
fi
ci_done "lint:openapi"
