# Viewpoint — Functional

- **Viewpoint ID:** `functional`
- **Stakeholders:** Systems engineering, Process engineering
- **Concerns:**
  - What functions does the cell perform and how do they interact?
  - How are functions allocated to subsystems?
- **Standards:**
  - INCOSE-SE-HBv4 Ch. 4 — Functional decomposition
  - IEC-61512-1 §5 — ISA-88 procedural model
- **Model kinds:** FFBD, N² matrix, ISA-88 procedure tree, Function allocation table
- **DEM elements used:** `SystemFunction`, `FunctionAllocation`, `ActivityModel`, `Interface`, `ISA88ProcedureElement`, `ISA88Recipe`

## Render against the aero-composite cell

```bash
packetforge arch view functional --dem examples/arch/aerocomposite-cell/dem
```

Excerpt — see [examples/arch/aerocomposite-cell/expected-output/](https://github.com/crishernando/packetforge/tree/dev/examples/arch/aerocomposite-cell/expected-output) for the full render.
