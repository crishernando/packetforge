# Viewpoint — Information

- **Viewpoint ID:** `information`
- **Stakeholders:** MES integration, Data engineering, IT/OT
- **Concerns:**
  - What information flows between layers?
  - Are AAS submodels and UNS topics defined?
- **Standards:**
  - IEC-62264-2 §5 — Object attributes
  - IEC-63278 §7 — AAS submodels
- **Model kinds:** UNS tag register, AAS submodel index, Object diagram
- **DEM elements used:** `Signal`, `SoftwareComponent`, `Artifact`, `PhysicalElement`

## Render against the aero-composite cell

```bash
packetforge arch view information --dem examples/arch/aerocomposite-cell/dem
```

Excerpt — see [examples/arch/aerocomposite-cell/expected-output/](https://github.com/crishernando/packetforge/tree/dev/examples/arch/aerocomposite-cell/expected-output) for the full render.
