# ADR-0030: Modular adoc + markdown coexistence (additive)

**Status:** Accepted
**Date:** 2026-04-25

## Context

Adopting Red Hat Modular Documentation (ADR-0029) raises the question of
whether to migrate the existing markdown corpus or run both formats
side-by-side. We have an existing user-facing markdown site under `docs/`
with full topology (Architecture / Guides / Reference / Trades / ADRs /
Examples) referenced by `mkdocs.yml`.

## Decision

**Additive, not migration.** Keep all existing markdown in place; add a
parallel modular tree at `docs/modular/`. The modular tree:

- Is the canonical source for newly authored content
- Renders as a separate "Modular Docs" tab in the MkDocs nav
- Uses `mkdocs-asciidoc` (or a small build-time `asciidoctor` invocation
  fallback) so both formats render together
- Cross-links freely with the markdown tree via plain relative URLs

## Consequences

- No mass migration: zero risk of regressing existing content
- Authors get to pick the right format per content type (for now)
- Eventually the project may migrate older topics into modular form on a
  case-by-case basis; ADR-0029's linter catches regressions either way

## Links

- [ADR-0029 Adopting Red Hat Modular Documentation](0029-rhel-modular-docs.md)
- [Modular doc authoring guide](../guides/modular-docs-authoring.md)
