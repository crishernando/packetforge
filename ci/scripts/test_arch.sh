#!/usr/bin/env bash
# Run the packetforge-arch test suite.
set -euo pipefail
pytest tests/arch -q
