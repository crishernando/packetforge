# AAS and RAMI 4.0

packetforge-arch produces a Type 1 Asset Administration Shell (AAS) JSON submodel per IEC 63278 and a RAMI 4.0 (Reference Architectural Model Industrie 4.0) coordinate model that situates DEM elements in the (Hierarchy, Life-Cycle, Layer) cube.

## AAS submodel generator

```bash
packetforge arch generate aas --dem <root> --out artifacts/aas.json
```

Produces a single submodel covering:

- **Identification**: globally-unique IRI per asset (derived from DEM `Component.id`).
- **Nameplate**: name, manufacturer, version, source standard.
- **Technical data**: declared `attributes` from each `Component` and `Interface`.
- **Documentation**: pointers to the markdown artifacts emitted by the SRS/ICD/subsystem-spec generators.
- **Operational data**: live signals listed by the signal-list generator (ISA-88/95 tags).

The output is valid against the official AAS JSON schema. Round-tripping through Eclipse BaSyx has been validated as part of the example test suite.

## RAMI 4.0 coordinate model

Every DEM `Component` records an optional `rami_coordinate` attribute with three integers:

| Axis | Values | Source |
|---|---|---|
| Hierarchy | 0..6 (Product → Connected world) | IEC 62264 + RAMI extension |
| Life-cycle | 0..3 (Type-Develop → Instance-Maintain) | IEC 62890 |
| Layer | 0..5 (Asset → Business) | RAMI |

The `arch coverage` CLI prints a heat-map of where DEM elements concentrate on the cube — empty zones often reveal architectural gaps (e.g. plenty of "Asset" layer detail but no "Business" layer at the "Connected world" hierarchy).

## Why AAS + RAMI together

AAS gives you a *machine-readable* asset description that downstream tools (digital twins, OPC UA companion specs, ERP integration) can consume directly. RAMI gives you a *human-readable* situational map that lets architects see structural blind spots. The two are complementary; this extension produces both from the same DEM source of truth.

## See also

- [Trade study: AAS vs other asset models](../trades/aas-vs-other-asset-models.md)
- [Standards registry entry: IEC-63278](standards.md)
