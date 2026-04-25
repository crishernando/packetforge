#!/usr/bin/env bash
set -euo pipefail
# ci/scripts/smoke.sh
#
# Lightweight smoke test — verifies the package imports cleanly and the
# gateway app can instantiate without errors. Does NOT require Docker or
# external services.
#
# Runtime: < 10 s.

source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "smoke"

ci_step "Import smoke: packetforge top-level"
"${PACKETFORGE_PY}" -c "import packetforge; print('packetforge version:', packetforge.__version__)"

ci_step "Import smoke: gateway app"
"${PACKETFORGE_PY}" -c "
from packetforge.gateway.app import build_app
from packetforge.gateway.config import GatewayConfig
cfg = GatewayConfig(provider_base_url='http://localhost:9999', api_key='smoke-test')
app = build_app(cfg)
print('gateway app instantiated OK:', app)
"

ci_step "Import smoke: packet models"
"${PACKETFORGE_PY}" -c "
from packetforge.packet.models import TaskPacket
print('TaskPacket OK')
"

ci_step "Import smoke: provider protocol"
"${PACKETFORGE_PY}" -c "
from packetforge.provider.language_model import LanguageModel
print('LanguageModel OK')
"

ci_step "CLI smoke"
"${PACKETFORGE_PY}" -m packetforge --help >/dev/null && echo "CLI --help OK"

ci_done "smoke"
