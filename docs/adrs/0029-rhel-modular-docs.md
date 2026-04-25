# ADR-0029: Adopting Red Hat Modular Documentation

**Status:** Accepted
**Date:** 2026-04-25

## Context

The packetforge documentation already uses MkDocs for the user-facing
markdown site, but lacks a deterministic structural discipline. Red Hat
Modular Documentation (RHEL Modular) provides:

- Strict module / assembly separation rooted in user stories
- A single-purpose-per-module rule that scales to large corpora
- A widely-adopted file-naming and ID convention
- Enforceable validation rules

## Decision

Adopt the RHEL Modular philosophy as packetforge's structural backbone for
new documentation. Implement an in-repo linter
(`packetforge_modular_docs.validator`) that enforces 20 rules
(`MOD001`–`MOD020`).

The `docs/modular/` tree contains the conformant corpus and is mandatory for
all new contributor- or operator-facing documentation. Existing markdown
documentation under `docs/` remains in place (see ADR-0030 for the
coexistence strategy).

## Consequences

- Every new module receives an immediate and machine-checkable spec
- The linter is wired into CI as a required check (`lint:modular-docs`)
- Authors get the `packetforge docs new` scaffold + the `packetforge docs
  audit` recomposability report
- Self-documentation: the modular system documents itself as a
  concept/procedure/reference triple under `docs/modular/`

## Links

- [Modular doc rules reference](../modular/modules/references/ref-modular-doc-rules.adoc)
- [Modular doc authoring assembly](../modular/assemblies/assembly-modular-doc-authoring.adoc)
- [Red Hat Modular Documentation](https://redhat-documentation.github.io/modular-docs/)
