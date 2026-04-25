# Standards Coverage

packetforge-arch ships a curated **standards registry** containing 28 entries that span systems engineering, manufacturing, functional safety, industrial security, quality, and test documentation. Each registry entry maps a canonical standard reference to one or more DEM kinds and shape checks.

## Bands covered

| Band | Standards |
|---|---|
| Architecture description | ISO/IEC/IEEE 42010:2022 |
| Systems engineering process | INCOSE SE Handbook v5, ISO/IEC/IEEE 15288 |
| Manufacturing operations | IEC 62264 (ISA-95), IEC 61512 (ISA-88) |
| Functional safety | IEC 61508, IEC 62061, ISO 13849-1, IEC 61511 |
| Industrial security | IEC 62443-2-1, -3-2, -3-3, -4-1, -4-2 |
| Asset administration | IEC 63278 (AAS), RAMI 4.0 |
| Quality systems | AS9100D, ISO 9001 |
| Test documentation | IEEE 829 |
| Software engineering | ISO/IEC/IEEE 12207, IEEE 1016 |
| Hazard analysis | ISO 31000, MIL-STD-882E |
| HMI/operator | ISA-101 |
| Alarms | ISA-18.2 / IEC 62682 |

The full registry is under `src/packetforge_arch/standards/registry.py` with one Python record per entry: `id`, `name`, `version`, `url`, `relevant_kinds`, `compliance_checks`.

## Querying coverage

```bash
packetforge arch standards-map --dem <root>
```

Prints which standards are referenced by the DEM and which mandatory checks are satisfied. Use `--strict` to fail on any gap. Use `--standard IEC-62443` to filter to one band.

```bash
packetforge arch coverage --dem <root>
```

Prints requirement coverage per standard: how many requirements claim conformance and how many of those have verifying test cases.

## Mapping standards to DEM kinds

The standards registry doesn't replace the SHACL shapes — it complements them. Shapes enforce *structural* validity (e.g. a `Hazard` must have a `severity`); the registry enforces *programmatic* validity (e.g. a project that claims IEC 62443 compliance must have at least one `Zone` and `Conduit` element).

## Adding a standard

1. Add a `StandardEntry` to `src/packetforge_arch/standards/registry.py`.
2. If new SHACL shapes are needed, drop them into `src/packetforge_arch/shacl/`.
3. Add a unit test under `tests/arch/unit/standards/`.
4. Reference the standard from any DEM element via the `standards: ["IEC-62443-3-2"]` list.
