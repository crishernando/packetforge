<!--
GitLab MR Template: Release PR (dev → main)
Matches GitHub PULL_REQUEST_TEMPLATE/release.md
-->

## Release MR — `vX.Y.Z`

> This MR was created by the release pipeline or manually from `dev` → `main`.
> All gates must be ✅ before merging.

## Version

- Target version: `v`
- Linked release issue: Closes #

## Pre-merge gate checklist

### Version & changelog
- [ ] `pyproject.toml` `version` matches the release tag
- [ ] `CHANGELOG.md` has a dated entry for this version
- [ ] Git tag `vX.Y.Z` will be created on merge

### CI status
- [ ] `dev` branch CI is green at HEAD
- [ ] All required status checks pass on this MR
- [ ] Coverage ≥ 85 %
- [ ] `mkdocs build --strict` passes

### Quality gates
- [ ] No open S1 or S2 bug issues
- [ ] No `WIP` or `Draft` labels
- [ ] Smoke tests pass

### Documentation
- [ ] Docs build succeeds
- [ ] `docs/guides/` updated for new features or changed behaviour
- [ ] ADR filed for any breaking change

## Breaking changes

- [ ] No breaking changes — OR —
- [ ] Breaking changes documented in `CHANGELOG.md` with migration notes

## Sign-off

<!-- @crishernando -->
