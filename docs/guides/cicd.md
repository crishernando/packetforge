# CI/CD

packetforge treats **GitLab CI as canonical** and mirrors to GitHub Actions
with byte-for-byte equivalent steps. Both call into the same shell scripts
under `ci/scripts/`, so a green local run is a green CI run.

## Four-way orchestration

| Surface             | What invokes it                                                              |
|---------------------|------------------------------------------------------------------------------|
| GitLab CI           | `.gitlab-ci.yml` jobs `setup`, `lint`, `test:unit`, …, `pages`              |
| GitHub Actions      | `.github/workflows/ci.yml` mirror jobs                                       |
| VS Code Tasks       | `.vscode/tasks.json` picker entries calling the same scripts                 |
| Make                | `ci/Makefile` targets, used by humans and by `make -C ci ci-local`           |

All four invoke the same `ci/scripts/*.sh` files. There is no logic in the
YAML — only ordering and matrix.

## Local pipeline parity

```bash
# run the full pipeline locally, exactly as CI does
make -C ci ci-local
```

That target shells out to `ci/scripts/ci_local.sh`, which runs in order:

1. `setup.sh` — venv + extras
2. `lint.sh` — ruff + mypy + openapi spectral (skipped with a clear notice
   if `npx --no-install` cannot resolve `@stoplight/spectral-cli`)
3. `test_unit.sh`
4. `test_contract.sh`
5. `test_provider.sh`
6. `test_integration.sh`
7. `test_regression.sh`
8. `docs.sh` — `mkdocs build --strict`
9. `package.sh` — wheel + sdist into `dist/`

## `gitlab-runner exec docker` parity

You can run any GitLab CI job in a local docker:

```bash
gitlab-runner exec docker test:unit
gitlab-runner exec docker pages
```

Because each job is just `bash ci/scripts/<step>.sh`, the docker run does
exactly what your laptop does.

## GitLab Pages

The `pages` job runs `ci/scripts/docs.sh` and publishes `site/` to
`https://<group>.gitlab.io/<project>/`. The Material theme palette toggle
is the default UX.

## GitHub mirror

`.github/workflows/ci.yml` mirrors every job. The only practical
difference is the runner image (`ubuntu-latest` vs the GitLab default
runner). Because the scripts are platform-neutral bash, the mirror needs
no maintenance — it imports the same files.

See [ADR-0011](../adrs/0011-gitlab-ci-canonical.md) and
[ADR-0012](../adrs/0012-shell-script-ci.md).
