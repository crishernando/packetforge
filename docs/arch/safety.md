# Safety

packetforge-arch supports functional-safety workflows aligned with **IEC 61508** (general), **IEC 62061** + **ISO 13849-1** (machinery), and **IEC 61511** (process). The hazard log generator and the safety viewpoint are the entry points.

## DEM kinds for safety

| Kind | Purpose |
|---|---|
| `Hazard` | identified hazardous event with severity, frequency, and exposure |
| `Mitigation` | the technical or procedural control that reduces residual risk |
| `SafetyFunction` | a discrete safety function with assigned SIL (61508/61511) or PL (13849) |
| `SafetyRequirement` | derived requirement that drives a SafetyFunction |
| `Verification` | the evidence that a SafetyFunction performs as required |

## Hazard log generation

```bash
packetforge arch generate hazard_log --dem <root> --out artifacts/HazardLog.md
```

Produces a markdown table grouped by severity, then a per-hazard detail section showing: description, hazard class, severity (S1–S4 or equivalent), affected stakeholders, mitigations, residual risk, and traces to safety requirements.

## Always-Zone-D rule

`SafetyFunction` is the only DEM kind that is **unconditionally** classified as Zone D in the change-impact engine. Any modification — even a typo fix to a description — requires an ECO. This is intentional: safety changes are never "small".

The rule lives in `src/packetforge_arch/changes/impact.py` and is covered by an explicit unit test (`tests/arch/unit/changes/test_safety_always_zone_d.py`).

## Tying safety to hazards

Every `SafetyFunction` must point at one or more `Hazard`s through the `addresses_hazard` field. The CDR gate fails if a SafetyFunction is orphaned (addresses no hazard) or if a Sev-S2+ hazard has no addressing SafetyFunction.

## Verification evidence

Each `SafetyFunction` collects `Verification` elements that are themselves traced to `TestCase` results. The FAT gate cross-checks: every SafetyFunction must have at least one passing or formally waived verification.

## Reports

- `HazardLog.md` — the canonical hazard analysis output, one entry per hazard with severity decomposition.
- The CDR and FAT gate reports include a "Safety" section that lists all SafetyFunctions with their assigned SIL/PL, addressed hazards, and verification status.

## See also

- [Trade study: safety flow](../trades/safety-flow.md)
- [Standards: IEC 61508 / 62061 / 13849-1 / 61511](standards.md)
