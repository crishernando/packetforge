# Auth strategy

## Context

Internal endpoints commonly require multiple auth modes during migration: legacy bearer tokens, modern OIDC, and zero-trust mTLS.

## Options

- **Bearer only** — Single shared secret model.
- **OIDC only** — Strong identity, but harder to bootstrap.
- **mTLS only** — Strong network identity, browser-hostile.
- **Composite (any of the above pass)** — Pluggable backends, single decision point.

## Criteria

- Migration support
- Strength
- Operational cost

## Scoring

| Criterion | Bearer only | OIDC only | mTLS only | Composite (any of the above pass) |
|---|---|---|---|---|
| Migration support | low | low | low | high |
| Strength | low | high | high | high |
| Operational cost | low | med | high | med |

## Decision

**Composite**: Bearer + OIDC + mTLS, all behind a single `AuthBackend` interface.

## Consequences

- Each backend is independently testable.
- Migrations can enable multiple backends and disable old ones in turn.
