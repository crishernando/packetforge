# Trade Study: Standards Coverage

## Question

Which standards should ship in the registry, and which deliberately not?

## Options

| Tier | Standards | In/Out |
|---|---|---|
| **Architecture description** | ISO/IEC/IEEE 42010, INCOSE SE, ISO/IEC/IEEE 15288 | **in** — foundational |
| **Manufacturing operations** | IEC 62264 (ISA-95), IEC 61512 (ISA-88) | **in** — discrete + batch |
| **Functional safety** | IEC 61508, IEC 62061, ISO 13849-1, IEC 61511 | **in** — covers machinery + process |
| **Industrial security** | IEC 62443 family (-2-1, -3-2, -3-3, -4-1, -4-2) | **in** — five parts |
| **Asset administration** | IEC 63278 (AAS), RAMI 4.0 | **in** — digital twin |
| **Quality systems** | AS9100D, ISO 9001 | **in** — aerospace + general |
| **Test documentation** | IEEE 829 | **in** — universal |
| **Software engineering** | ISO/IEC/IEEE 12207, IEEE 1016 | **in** |
| **Hazard analysis** | ISO 31000, MIL-STD-882E | **in** |
| **HMI / Alarms** | ISA-101, ISA-18.2 / IEC 62682 | **in** |
| Automotive (ISO 26262) | | **out** — overlaps 61508; add later if demand |
| Medical (IEC 62304, ISO 14971) | | **out** — adjacent industry; future extension |
| Rail (EN 50128) | | **out** — adjacent industry; future extension |
| Aviation (DO-178C, DO-254, ARP4754A) | | **out** — adjacent industry; large effort to add properly |

## Decision

28 entries shipped covering 12 bands. Adjacent-industry standards (automotive/medical/rail/aviation) are deliberately deferred — adding them properly requires shape work, not just registry entries, and shipping shallow stubs would mislead users.

## Drivers

- Cover the union of "advanced manufacturing + industrial machinery" deeply; defer adjacent industries until there is a sponsor.
- Every shipped entry has matching SHACL shape coverage.

## See also

- [ADR-0021: DEM as source of truth](../adrs/0021-dem-as-source-of-truth.md)
- [Standards](../arch/standards.md)
