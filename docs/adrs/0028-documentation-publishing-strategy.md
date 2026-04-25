# ADR-0028: Documentation publishing strategy

**Status:** Accepted
**Date:** 2026-04-25
**Deciders:** packetforge contributors

## Context

We need a deterministic, reproducible publishing pipeline for the packetforge
documentation site that:

- Publishes the canonical site on every merge to `main`.
- Provides a continuously updated dev preview on every merge to `dev`.
- Provides per-PR previews scoped to a unique URL.
- Keeps multi-version archives (one URL per release).
- Mirrors GitLab Pages (back-port) without code duplication.

## Decision

- **Canonical:** GitHub Pages, deployed via the official actions
  (`configure-pages@v5`, `upload-pages-artifact@v3`, `deploy-pages@v4`) from
  the `main` branch.
- **Versioning:** [`mike`](https://github.com/jimporter/mike), the tool
  recommended by Material for MkDocs. Each tag becomes a versioned slug;
  `latest` follows the most recent release.
- **Dev preview:** `dev` branch deploys under `/staging/` via the same
  workflow with `PAGES_PREFIX=/staging/` honored by `ci/scripts/docs.sh`.
- **PR previews:** PR builds upload an artifact and (when project Pages settings
  permit) deploy under `/preview/pr-<N>/` via the preview workflow.
- **Mirror:** GitLab Pages job in `.gitlab-ci.yml` runs the same
  `ci/scripts/docs.sh` (PowerShell-equivalent script available) so a GitLab
  mirror builds the same site bit-for-bit.
- **Branding:** Custom logo (`docs/assets/logo.svg`) and favicon
  (`docs/assets/favicon.ico`) ship in the repo.
- **Custom domain:** A `CNAME` file (when added under `docs/`) is preserved by
  `mkdocs build` and copied into the artifact root.

## Consequences

- Two GitHub workflows manage docs: `pages.yml` (canonical + mike) and
  `preview.yml` (per-PR preview).
- Both workflows call `bash ci/scripts/docs.sh`. No build logic lives in YAML.
- `mike` requires a `gh-pages` branch to push to, created on first deploy.
- GitLab Pages has a 1 GB total size limit and 30-day artifact expiry on the
  free tier; documented in `docs/guides/pages-deployment.md`.

## Alternatives considered

- **Read the Docs**: Rejected — third-party hosting; we already have GitHub
  Pages in our default surface and want zero out-of-platform dependencies.
- **Vercel / Netlify**: Rejected — single-platform plan creates lock-in.
- **GitHub Pages without mike**: Rejected — no version archive means
  documentation breaks on every URL referenced by an old release.

## Links

- [Pages deployment guide](../guides/pages-deployment.md)
- [mike — versioning for mkdocs](https://github.com/jimporter/mike)
- [Material for MkDocs publishing docs](https://squidfunk.github.io/mkdocs-material/publishing-your-site/)
