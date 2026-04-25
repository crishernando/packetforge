# Viewpoint — Implementation

- **Viewpoint ID:** `implementation`
- **Stakeholders:** Software engineering, Configuration management, DevOps
- **Concerns:**
  - What software components implement the design?
  - What configuration items are baselined?
- **Standards:**
  - IEC-61131-3 all — Programming languages
  - MIL-HDBK-2549 all — Configuration management
- **Model kinds:** Software component diagram, CI list, Build/deploy notes
- **DEM elements used:** `SoftwareComponent`, `ConfigurationItem`, `Artifact`

## Render against the aero-composite cell

```bash
packetforge arch view implementation --dem examples/arch/aerocomposite-cell/dem
```

Excerpt — see [examples/arch/aerocomposite-cell/expected-output/](https://github.com/crishernando/packetforge/tree/dev/examples/arch/aerocomposite-cell/expected-output) for the full render.
