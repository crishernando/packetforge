# Security

packetforge-arch implements the **IEC 62443** zone-and-conduit model end-to-end. The network/security viewpoint, the zone/conduit generator, and the SHACL shapes work together to produce an auditable security architecture from the DEM.

## DEM kinds for security

| Kind | Purpose |
|---|---|
| `Zone` | logical grouping of assets sharing a common security level target (SL-T) |
| `Conduit` | controlled communication channel between zones |
| `SecurityRequirement` | requirement traced to IEC 62443 part/clause |
| `Threat` | identified threat actor or technique |
| `Control` | implemented technical or procedural countermeasure |

## Zone/conduit generator

```bash
packetforge arch generate zone_conduit --dem <root> --out artifacts/ZoneConduit.md
```

Produces a markdown report with:

- a summary table of all zones (id, name, SL-T, contained components)
- a summary table of all conduits (id, source zone, sink zone, allowed protocols, SL-T)
- a per-zone detail section listing required security controls per IEC 62443-3-3 foundational requirement (FR1–FR7)
- a coverage matrix showing which controls satisfy which security requirements

A mermaid diagram is embedded showing the zone graph with conduits as edges, color-coded by SL-T target.

## Security levels (SL-T)

The shape `gate_cdr.ttl` enforces that every `Zone` declares an `sl_t` integer 1–4 with a free-text rationale. Conduits adopt the higher SL-T of their endpoints unless explicitly overridden.

## Threat modelling

Each `Threat` element references one or more `Asset` or `Zone` elements and is mitigated by one or more `Control` elements. The N² generator highlights threats that traverse conduits — these are flagged for special review.

## Reports

- `ZoneConduit.md` — the canonical security architecture output.
- The CDR gate report includes a "Security" section that lists every Zone with its SL-T and every Conduit with its protocol set.
- The standards-map command shows which IEC 62443 parts are covered (62443-2-1 program, 62443-3-2 zones/conduits, 62443-3-3 system requirements, 62443-4-1 secure development, 62443-4-2 component requirements).

## CI integration

Zone changes default to Zone B (section regen + reviewer flag); creating or removing a Zone, or changing its SL-T, escalates to Zone D (ECO required) because such changes invalidate the threat model.

## See also

- [Standards: IEC 62443 family](standards.md)
- [Network/security viewpoint](viewpoints/network_security.md)
