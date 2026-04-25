# CI/CD Integration

packetforge-arch is designed to be invoked from CI as a set of focused jobs. The shipped scripts are thin wrappers around `python -m packetforge.cli arch ...`; both bash and PowerShell siblings exist for every script (cross-platform parity rule).

## Jobs

| Job | Script | What it does |
|---|---|---|
| `lint:dem` | `arch_validate.{sh,ps1}` | structural validation (Pydantic + SHACL) |
| `arch:gate:CDR` | `arch_gate.{sh,ps1} CDR` | runs CDR gate; fails build on FAIL |
| `arch:gate:FAT` | `arch_gate.{sh,ps1} FAT` | runs FAT gate; fails build on FAIL |
| `arch:impact` | `arch_impact.{sh,ps1}` | classifies DEM diff into zones; annotates PR |
| `arch:generate-preview` | `arch_generate.{sh,ps1}` | renders all artifacts as build artifacts |
| `test:arch` | `test_arch.{sh,ps1}` | runs `pytest tests/arch -q` |
| `validate:parity` | `validate_parity.{sh,ps1}` | enforces every `.sh` has a `.ps1` sibling |

## GitHub Actions

The standard workflow file (`.github/workflows/ci.yml`) gains a job matrix that runs all the above on every PR. Gate jobs upload `gate-*-report.md` and `gate-*-junit.xml` as artifacts; the JUnit XML appears natively in the GitHub PR check view.

The change-impact job posts a PR comment summarising:

- elements changed by zone (A/B/C/D counts)
- artifacts that need regeneration
- Zone D blockers (with ECO presence/absence)

## GitLab CI

The canonical CI is GitLab (`.gitlab-ci.yml` per ADR-0011). The same jobs surface JUnit through the MR widget, and the change-impact job comments on the MR via the GitLab API.

## VS Code tasks (optional)

If a `.vscode/tasks.json` is present, packetforge-arch tasks are added (`arch: validate`, `arch: gate CDR`, `arch: generate ADD`, `arch: impact dry-run`). Each task uses the bash script on POSIX and the PowerShell sibling on Windows.

## Make targets (optional)

A top-level `Makefile`, if present, gains `arch-validate`, `arch-gate-cdr`, `arch-gate-fat`, `arch-generate`, `arch-impact`, `arch-test` targets. Each delegates to the cross-platform script.

## Parity validator

`ci/scripts/validate_parity.sh` (and `.ps1` sibling) walks `ci/scripts/` and fails if any `.sh` lacks a sibling `.ps1` or vice versa. It also greps for any reference to `wsl`, `wsl.exe`, or `wsl --` and fails if found — WSL is forbidden anywhere in the build.

## Caching

The DEM store reads are deterministic and cheap; no special CI cache is needed. The `pip install -e ".[dev,arch]"` step benefits from the standard pip cache.
