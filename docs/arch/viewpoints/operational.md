# Viewpoint — Operational

- **Viewpoint ID:** `operational`
- **Stakeholders:** Operations, Production engineering, Plant management
- **Concerns:**
  - How does this cell fit within the ISA-95 plant hierarchy?
  - What is the end-to-end production flow and capacity?
- **Standards:**
  - IEC-62264-1 §5 — Functional hierarchy
  - IEC-62264-3 §6 — Activity models
- **Model kinds:** ISA-95 hierarchy diagram, Operational flow diagram, Capacity table
- **DEM elements used:** `OperationalConcept`, `ProductDefinition`, `ProductionCapability`, `ProcessSegment`, `JobOrder`, `LogicalSubsystem`

## Render against the aero-composite cell

```bash
packetforge arch view operational --dem examples/arch/aerocomposite-cell/dem
```

Excerpt — see [examples/arch/aerocomposite-cell/expected-output/](https://github.com/crishernando/packetforge/tree/dev/examples/arch/aerocomposite-cell/expected-output) for the full render.
