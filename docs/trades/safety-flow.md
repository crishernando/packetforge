# Trade Study: Safety Flow

## Question

How should safety analysis be structured in the DEM?

## Options

| Option | Pros | Cons |
|---|---|---|
| **Hazard → Mitigation → SafetyFunction → SafetyRequirement → Verification** (chosen) | covers IEC 61508, IEC 62061, ISO 13849-1, IEC 61511 with one model; matches industry mental model | five element kinds to maintain |
| Single `SafetyItem` element with role field | fewer kinds | conflates very different concepts; weaker SHACL |
| External tool (e.g. medini analyze) integration only | best-in-class HAZOP UI | proprietary, hard to keep in sync with DEM |
| FTA-only | mature analysis | doesn't capture the full lifecycle |

## Decision

Five distinct kinds with explicit relations. `SafetyFunction` is unconditionally Zone D in the change-impact engine. Hazard log generator produces the canonical view; FTA can be added later as a generator if demand exists.

## Drivers

- Auditors expect to trace from hazard → mitigation → verifying test.
- Standards prescribe distinct concepts; collapsing them makes compliance arguments harder.

## See also

- [ADR-0023: Four-zone change impact routing](../adrs/0023-four-zone-change-impact.md)
- [Safety](../arch/safety.md)
