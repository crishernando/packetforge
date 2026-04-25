# Viewpoint — Behavioral

- **Viewpoint ID:** `behavioral`
- **Stakeholders:** Controls engineering, Operations
- **Concerns:**
  - What states does the cell move through?
  - What are the operational scenarios?
- **Standards:**
  - IEC-61512-1 §5.4 — Phase state model
- **Model kinds:** Statechart, Sequence diagram, Phase state machine
- **DEM elements used:** `StateMachineModel`, `OperationalScenario`, `InteractionModel`, `ISA88ProcedureElement`

## Render against the aero-composite cell

```bash
packetforge arch view behavioral --dem examples/arch/aerocomposite-cell/dem
```

Excerpt — see [examples/arch/aerocomposite-cell/expected-output/](https://github.com/crishernando/packetforge/tree/dev/examples/arch/aerocomposite-cell/expected-output) for the full render.
