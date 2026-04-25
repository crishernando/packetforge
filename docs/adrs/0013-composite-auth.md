# ADR-0013: Composite Auth (Bearer + OIDC + mTLS)

- Status: Accepted
- Date: 2025-04-25

## Context

Internal endpoints commonly require multiple auth modes during migration.

## Decision

Implement a single `AuthBackend` interface with Bearer, HMAC, OIDC, mTLS, and a Composite backend that allows on first pass.

## Consequences

- Each backend is independently testable.
- Migrations can stage multiple backends.
