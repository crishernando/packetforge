# Preview pipelines

Every PR opened against `dev` or `main` runs the full preview pipeline
(`.github/workflows/preview.yml`): lint, all test suites, modular-docs lint,
docs build, and a temporary Pages preview deployment scoped to that PR.

## What runs

| Job | Script | Notes |
|-----|--------|-------|
| `preview:lint` | `ci/scripts/lint_python.sh`, `lint_openapi.sh`, `lint_modular_docs.sh` | ruff, mypy, OpenAPI, MOD rules |
| `preview:test-unit` | `ci/scripts/test_unit.sh` | |
| `preview:test-contract` | `ci/scripts/test_contract.sh` | |
| `preview:test-provider` | `ci/scripts/test_provider.sh` | |
| `preview:test-integration` | `ci/scripts/test_integration.sh` | |
| `preview:test-modular-docs` | `ci/scripts/test_modular_docs.sh` | |
| `preview:smoke` | `ci/scripts/test_arch.sh` (when present) | |
| `preview:docs-build` | `ci/scripts/docs.sh` with `PAGES_PREFIX=/preview/pr-N/` | |
| `preview:deploy` | `peaceiris/actions-gh-pages@v3` | falls back to artifact upload if disabled |
| `preview:summary` | `ci/scripts/preview_summary.sh` | sticky PR comment |

## Where to find a preview

```
https://crishernando.github.io/packetforge/preview/pr-<N>/
```

The sticky comment posted on the PR links there.

## When PR targets `main`

Additional `release:*` jobs run:

- `release:gate` — version bump check, CHANGELOG entry, tag uniqueness.
- `release:full-regression` — entire regression corpus.
- `release:coverage-threshold` — fails if coverage drops below 85 %.
- `release:dem-gates` — `arch validate gate FAT` and `gate SAT` when a DEM is
  present.

These are activated by `if: github.base_ref == 'main'` so the job graph stays
identical between `dev` and `main`; only the gates differ.

## GitLab equivalent

`.gitlab-ci.yml` runs the same jobs on `merge_request_event`. Preview hosted at
`${CI_PAGES_URL}/preview/mr-${CI_MERGE_REQUEST_IID}/`. The bot comment is
posted by `ci/scripts/preview_summary.sh`, which detects `$GITHUB_TOKEN` vs
`$GITLAB_TOKEN` / `$CI_JOB_TOKEN` and uses the right API.

## Cleanup

`cleanup-preview.yml` removes the `pr-<N>` directory from the `gh-pages`
branch when the PR closes. GitLab artifacts auto-expire after 7 days.

## Related

- [ADR-0031 MR preview pipelines](../adrs/0031-mr-preview-pipelines.md)
- [Pages deployment](pages-deployment.md)
- [Modular docs authoring](modular-docs-authoring.md)
