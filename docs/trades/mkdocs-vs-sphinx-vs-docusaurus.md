# Documentation platform

## Context

We need a single-page-app-quality docs site that publishes from Markdown without a Node toolchain.

## Options

- **MkDocs Material** — Python-only, Material theme, mkdocstrings for API ref.
- **Sphinx** — Python-native, RST-first, mature.
- **Docusaurus** — React-based, requires Node toolchain.

## Criteria

- Toolchain alignment
- Author UX
- API-ref quality
- Theme polish

## Scoring

| Criterion | MkDocs Material | Sphinx | Docusaurus |
|---|---|---|---|
| Toolchain alignment | high | high | low |
| Author UX | high | med | high |
| API-ref quality | high | high | med |
| Theme polish | high | med | high |

## Decision

**MkDocs Material** with `mkdocstrings-python` for API reference.

## Consequences

- No Node dependency for docs.
- The same `dev` extras install everything needed to author and build the site.
