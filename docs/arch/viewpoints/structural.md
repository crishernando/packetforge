# Viewpoint — Structural

- **Viewpoint ID:** `structural`
- **Stakeholders:** Systems engineering, Mechanical engineering, Electrical engineering
- **Concerns:**
  - What are the building blocks?
  - How are they connected?
- **Standards:**
  - INCOSE-SE-HBv4 Ch. 4 — Architecture description
  - ISO-IEC-IEEE-42010-2022 §5.6 — Structural views
- **Model kinds:** BDD, IBD, Interface table
- **DEM elements used:** `LogicalSubsystem`, `SystemElement`, `Interface`, `InterfaceControlDocument`

## Render against the aero-composite cell

```bash
packetforge arch view structural --dem examples/arch/aerocomposite-cell/dem
```

Excerpt — see [examples/arch/aerocomposite-cell/expected-output/](https://github.com/crishernando/packetforge/tree/dev/examples/arch/aerocomposite-cell/expected-output) for the full render.
