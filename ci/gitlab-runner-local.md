# Running the GitLab CI pipeline locally

You don't need a hosted GitLab to validate `.gitlab-ci.yml`. Both options below
keep parity with what the GitLab runner would do, since every job ultimately
shells out to a script in `ci/scripts/`.

## Option 1 — Just run the scripts directly (preferred)

```bash
bash ci/scripts/setup.sh
bash ci/scripts/lint.sh
bash ci/scripts/test_all.sh
bash ci/scripts/docs.sh
bash ci/scripts/package.sh
```

Or run the whole pipeline in one shot:

```bash
bash ci/scripts/ci_local.sh
```

## Option 2 — `gitlab-runner exec`

The `gitlab-runner` binary can execute one job at a time using the local Docker
daemon (so you get the same `python:3.12-slim` image as production):

```bash
# Install: https://docs.gitlab.com/runner/install/

gitlab-runner exec docker setup
gitlab-runner exec docker test:unit
gitlab-runner exec docker build:docs
```

Limitations: `gitlab-runner exec` does not honour all `include:` keys, but
because each job is a single `bash ci/scripts/<x>.sh` line we don't depend on
fancy YAML.

## Option 3 — `make -C ci`

Every shell script also has a make target. Useful from `cd packetforge`:

```bash
make -C ci setup
make -C ci lint
make -C ci test
make -C ci docs
make -C ci ci-local
```

## Artifacts

Every script writes JUnit XML and coverage XML into `$CI_ARTIFACTS_DIR`
(default `./.ci-artifacts`). After a local run:

```bash
ls .ci-artifacts/
# junit.xml  coverage.xml
```

These are the same files GitLab's `artifacts:reports:` keys consume.
