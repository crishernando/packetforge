# Pages deployment

This guide covers how the packetforge docs site is published, on both
GitHub Pages (canonical) and GitLab Pages (mirror).

## Topology

```
main branch     → https://crishernando.github.io/packetforge/            (latest tag, alias `latest`)
dev  branch     → https://crishernando.github.io/packetforge/staging/    (rolling preview)
PR #N           → https://crishernando.github.io/packetforge/preview/pr-N/
tag vX.Y.Z      → https://crishernando.github.io/packetforge/X.Y.Z/      (mike-versioned slug)
```

## How it works

Both pushes (to `main`/`dev`) and pull requests trigger `.github/workflows/pages.yml`,
which runs `bash ci/scripts/docs.sh`. The script honors `PAGES_PREFIX` so the
same build produces production, staging, or preview output.

| Trigger                | `PAGES_PREFIX`           | Destination                        |
|------------------------|--------------------------|------------------------------------|
| `push` to `main`       | (empty)                  | site root + `mike deploy latest`   |
| `push` to `dev`        | `/staging/`              | `/staging/` subpath                |
| `pull_request`         | (empty, artifact only)   | downloadable artifact only         |
| preview workflow on PR | `/preview/pr-<N>/`       | `/preview/pr-<N>/` subpath         |

## mike — multi-version docs

[`mike`](https://github.com/jimporter/mike) commits each rendered version into
the `gh-pages` branch under its own slug. The version selector at the top of
the site (powered by Material for MkDocs `extra.version.provider: mike`)
exposes them.

### Deploy a tagged release

```bash
git checkout vX.Y.Z
mike deploy --push --update-aliases X.Y.Z latest
mike set-default --push latest
```

### Deploy the dev rolling preview

```bash
git checkout dev
mike deploy --push dev
```

Both flows are automated by the GitHub workflow on push.

## GitHub Pages setup

1. Push the `pages.yml` workflow to a branch.
2. In the repo settings, set **Pages → Source = GitHub Actions** (the parent
   agent does this once after the workflow is committed).
3. Run the workflow once so `gh-pages` exists for `mike` to push into.

## GitLab Pages parity

`.gitlab-ci.yml` defines a `pages` job that runs `ci/scripts/docs.sh` and
moves `site/` to `public/`. Manual deploy on `main`, automatic deploy on `dev`
under `/staging/` via the same `PAGES_PREFIX` env var.

GitLab Pages supports per-MR previews via Project → Pages → "Use unique domain"
+ the `pages:preview` job in `.gitlab/ci_templates/docs.gitlab-ci.yml`.

## Custom domain

To use a custom domain (`docs.example.com`):

1. Add a `CNAME` file at `docs/CNAME` containing the domain.
2. Configure DNS: `CNAME docs → crishernando.github.io.`
3. In repo settings, **Pages → Custom domain** = `docs.example.com`. Wait for
   the DNS check to pass and enable HTTPS.
4. For GitLab, set `PAGES_DOMAIN` and configure the same CNAME under
   Pages settings.

## Troubleshooting

| Symptom                           | Fix                                                     |
|-----------------------------------|---------------------------------------------------------|
| 404 on root after first deploy    | First Pages deploy can take ~1 minute to propagate.     |
| `mike` complains about no remote  | Run `git fetch origin gh-pages` once locally.           |
| Version selector empty            | Confirm `extra.version.provider: mike` in `mkdocs.yml`. |
| Strict build fails on broken link | Run `mkdocs build --strict` locally; fix flagged links. |
| GitLab Pages site too large       | Use `expire_in: 7 days` on PR-preview artifacts.        |

## Related

- [ADR-0028 Documentation publishing strategy](../adrs/0028-documentation-publishing-strategy.md)
- [Preview pipelines guide](preview-pipelines.md)
