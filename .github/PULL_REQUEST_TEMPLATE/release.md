## Release PR — `vX.Y.Z`

> **Note:** This PR was created automatically by the `release-pr.yml` workflow.
> All gates must be ✅ before merging into `main`.

## Version

<!-- Confirm the version being released -->
- Target version: `v`
- Linked release issue: Closes #

## Pre-merge gate checklist

### Version & changelog
- [ ] `pyproject.toml` `version` field matches the release tag (e.g. `0.4.0`)
- [ ] `CHANGELOG.md` has a dated entry for this version with all notable changes
- [ ] Git tag `vX.Y.Z` will be created on merge (handled by `release-pr.yml`)

### CI status
- [ ] `dev` branch CI is green at HEAD
- [ ] All required status checks pass on this PR: lint, test:unit, test:contract, test:provider, test:integration, test:regression, mkdocs-strict, smoke, release-gate
- [ ] Coverage ≥ 85% (enforced by `ci/scripts/release_gate.sh`)
- [ ] `mkdocs build --strict` passes

### Quality gates
- [ ] No open S1 or S2 bug issues
- [ ] No `WIP` or `do-not-merge` labels on this PR
- [ ] Smoke tests pass against the release artefacts

### Documentation
- [ ] Docs build succeeds (`bash ci/scripts/docs.sh`)
- [ ] `docs/guides/` updated for any new features or changed behaviour
- [ ] ADR filed for any breaking change (link: )

### Breaking changes
- [ ] No breaking changes in this release  — OR —
- [ ] Breaking changes are documented in `CHANGELOG.md` with migration notes
- [ ] ADR filed: `docs/adrs/`

## Auto-generated changelog

<!-- The changelog section below is populated by ci/scripts/changelog_update.sh.
     Do not edit manually — it will be overwritten on the next release. -->

```
(auto-populated)
```

## Sign-off

By merging this PR I confirm that all gate items above are satisfied and that
this release is fit for production use.

Sign-off: <!-- @crishernando -->
