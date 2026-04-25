# ci/Makefile — thin wrappers over ci/scripts/*.sh.
#
# Invariant: every target's recipe is a single `bash ./ci/scripts/<x>.sh`
# call. No inline logic. This keeps Make, GitLab CI, GitHub Actions, and
# VS Code Tasks behaviorally identical.
#
# Usage from the repo root:
#   make -C ci <target>
# or from inside the ci/ directory:
#   make <target>

ROOT := $(realpath $(dir $(lastword $(MAKEFILE_LIST)))/..)
SCRIPTS := $(ROOT)/ci/scripts

.DEFAULT_GOAL := help

.PHONY: help \
        setup setup-venv setup-npm setup-hooks \
        lint lint-python lint-openapi format \
        test-unit test-contract test-provider test-integration test-regression test-all \
        coverage docs package schemas \
        run-gateway run-mock run-docs compose-up compose-down \
        validate-yaml ci-local all

help:
	@echo "packetforge CI targets (all delegate to ci/scripts/*.sh):"
	@echo ""
	@echo "  setup            full dev environment (venv + npm + hooks)"
	@echo "  setup-venv       Python venv + pip install -e .[dev]"
	@echo "  setup-npm        Node tooling (Spectral)"
	@echo "  setup-hooks      pre-commit hooks"
	@echo ""
	@echo "  lint             ruff + mypy + Spectral"
	@echo "  lint-python      ruff + mypy"
	@echo "  lint-openapi     Spectral on specs/openapi/gateway.yaml"
	@echo "  format           ruff format + ruff --fix"
	@echo ""
	@echo "  test-unit        pytest unit + coverage"
	@echo "  test-contract    schemathesis contract tests"
	@echo "  test-provider    provider conformance matrix"
	@echo "  test-integration gateway + mock end-to-end"
	@echo "  test-regression  7-task behavioral corpus"
	@echo "  test-all         every test stage"
	@echo ""
	@echo "  coverage         coverage XML + HTML to .ci-artifacts/"
	@echo "  docs             mkdocs build --strict"
	@echo "  package          python -m build (wheel + sdist)"
	@echo "  schemas          export JSON schemas"
	@echo ""
	@echo "  run-gateway      uvicorn dev server"
	@echo "  run-mock         mock internal endpoint"
	@echo "  run-docs         mkdocs serve"
	@echo "  compose-up       docker compose up -d"
	@echo "  compose-down     docker compose down"
	@echo ""
	@echo "  validate-yaml    parse all CI YAML/JSONC config"
	@echo "  ci-local         the full GitLab pipeline, locally"
	@echo "  all              alias for ci-local"

setup:            ; bash $(SCRIPTS)/setup.sh
setup-venv:       ; bash $(SCRIPTS)/setup_venv.sh
setup-npm:        ; bash $(SCRIPTS)/setup_npm.sh
setup-hooks:      ; bash $(SCRIPTS)/setup_hooks.sh

lint:             ; bash $(SCRIPTS)/lint.sh
lint-python:      ; bash $(SCRIPTS)/lint_python.sh
lint-openapi:     ; bash $(SCRIPTS)/lint_openapi.sh
format:           ; bash $(SCRIPTS)/format.sh

test-unit:        ; bash $(SCRIPTS)/test_unit.sh
test-contract:    ; bash $(SCRIPTS)/test_contract.sh
test-provider:    ; bash $(SCRIPTS)/test_provider.sh
test-integration: ; bash $(SCRIPTS)/test_integration.sh
test-regression:  ; bash $(SCRIPTS)/test_regression.sh
test-all:         ; bash $(SCRIPTS)/test_all.sh

coverage:         ; bash $(SCRIPTS)/coverage.sh
docs:             ; bash $(SCRIPTS)/docs.sh
package:          ; bash $(SCRIPTS)/package.sh
schemas:          ; bash $(SCRIPTS)/generate_schemas.sh

run-gateway:      ; bash $(SCRIPTS)/run_gateway.sh
run-mock:         ; bash $(SCRIPTS)/run_mock.sh
run-docs:         ; bash $(SCRIPTS)/run_docs.sh
compose-up:       ; bash $(SCRIPTS)/compose_up.sh
compose-down:     ; bash $(SCRIPTS)/compose_down.sh

validate-yaml:    ; bash $(SCRIPTS)/validate_yaml.sh
ci-local:         ; bash $(SCRIPTS)/ci_local.sh
all:              ci-local
