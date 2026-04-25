# ADR-0008: MkDocs Material publication

- Status: Accepted
- Date: 2025-04-25

## Context

We need a polished docs site that publishes from Markdown without a Node toolchain.

## Decision

Use MkDocs Material with `mkdocstrings-python` for API reference. Mermaid via `pymdownx.superfences` custom fence.

## Consequences

- Docs build is `pip` only.
- GitLab Pages publishes the `site/` directory directly.
