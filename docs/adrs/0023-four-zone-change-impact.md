# ADR-0023: Four-Zone Change Impact Routing

- Status: Accepted
- Date: 2026-04-25

## Context

DEM changes vary wildly in blast radius — a typo in a description has trivial impact; a SIL change on a safety function rewires the safety case. CI must treat them differently without becoming an obstacle.

## Decision

Route every DEM mutation into one of four zones:

- **Zone A** (auto-regen): description tweaks, tag edits — regenerate artefacts, merge with no review.
- **Zone B** (section regen + flag): non-breaking field edits — regenerate fenced sections, flag PR for reviewer.
- **Zone C** (notify): structural changes inside a subsystem — notify owners listed on affected elements.
- **Zone D** (ECO required): safety changes, zone/SL-T changes, requirement deletion, interface breakage — require a committed `ECO` element to merge.

`SafetyFunction` is unconditionally Zone D regardless of which field changes.

## Consequences

- Reviewer fatigue drops because trivial changes auto-merge.
- Critical changes cannot slip through silently.
- Zone classifier complexity is contained (one Python module, ~400 LoC) and 100% test-covered.
- The classifier is a static analysis over the DEM diff; no runtime dependency on git internals beyond reading the working tree.
