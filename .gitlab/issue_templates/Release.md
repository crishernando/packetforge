<!--
GitLab Issue Template: Release
Matches GitHub ISSUE_TEMPLATE/release.yml
Labels: type:release, release-candidate
-->

/label ~"type:release" ~"release-candidate"

## Target version

<!-- The version being released (matches pyproject.toml). e.g. 0.4.0 -->

## Changelog summary

<!-- High-level summary of changes. Full CHANGELOG entry is auto-generated. -->

## Release gate checklist

- [ ] All CI jobs are green on `dev` HEAD
- [ ] `mkdocs build --strict` succeeds
- [ ] Smoke tests pass
- [ ] Coverage ≥ 85 %
- [ ] No open S1 or S2 bugs
- [ ] `pyproject.toml` version matches this release tag
- [ ] `CHANGELOG.md` has an entry for this version
- [ ] ADR filed for any breaking change (if applicable)
