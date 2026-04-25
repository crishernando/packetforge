# ADR-0012: Shell-script CI abstraction

- Status: Accepted
- Date: 2025-04-25

## Context

Multiple surfaces (GitLab CI, GitHub Actions, VS Code Tasks, Make, local devs) need to run the same canonical steps.

## Decision

Every canonical step is a `ci/scripts/<step>.sh`. YAMLs and Makefiles only orchestrate.

## Consequences

- Each surface stays minimal and identical.
- An orphan-script audit ensures every script is referenced.
