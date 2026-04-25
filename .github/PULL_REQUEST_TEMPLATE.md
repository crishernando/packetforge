## Summary

<!-- One paragraph description of the change and the problem it solves. -->

## Linked issue

Closes #<!-- issue number -->

## Type of change

- [ ] `feat` — new feature
- [ ] `fix` — bug fix
- [ ] `chore` — maintenance, dependency bump, refactor
- [ ] `docs` — documentation only
- [ ] `security` — security patch or hardening
- [ ] `release` — release PR (use the `release.md` template instead)

## Branch target rule check

| Rule | Status |
|------|--------|
| `feature/*`, `fix/*`, `chore/*`, `docs/*`, `security/*` → target `dev` | ☐ confirmed |
| `release/*` → target `main` only | ☐ N/A |

> If your branch targets the wrong base, close this PR, retarget the branch, and reopen.

## CI checklist

- [ ] All CI jobs are green (lint, test:unit, test:contract, test:provider, test:integration, mkdocs-strict, smoke)
- [ ] Coverage has not regressed from `dev` HEAD
- [ ] `mkdocs build --strict` passes locally
- [ ] Smoke tests pass
- [ ] No `WIP` or `do-not-merge` labels on this PR

## Backwards compatibility

- [ ] No breaking changes to public API or wire format
- [ ] If breaking: ADR has been filed and `CHANGELOG.md` notes it under this version

## Migration notes

<!-- If consumers or operators need to take action, describe it here. Otherwise: "None." -->

None.

## Reviewer notes

<!-- Anything the reviewer should pay special attention to — tricky logic, performance impact, security considerations. -->

## Self-review checklist

- [ ] I have reviewed my own diff and it matches the linked issue's acceptance criteria
- [ ] I have added / updated tests for every changed behaviour
- [ ] I have updated docs for every user-visible change
- [ ] I have run `bash ci/scripts/lint.sh` and `bash ci/scripts/test_unit.sh` locally
- [ ] No debug code, `print()`, or commented-out code left in the diff
- [ ] Commit messages follow Conventional Commits (`feat:`, `fix:`, `chore:`, …)
