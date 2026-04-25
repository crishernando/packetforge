# ADR-0025: AAS + RAMI 4.0 as First-Class Outputs

- Status: Accepted
- Date: 2026-04-25

## Context

Industrial customers increasingly require an Asset Administration Shell (IEC 63278) submodel for digital-twin and ERP integration. RAMI 4.0 coordinates situate components in the Hierarchy/Lifecycle/Layer cube and reveal architectural blind spots.

## Decision

Ship an AAS JSON submodel generator and a RAMI coordinate model as first-class outputs of packetforge-arch — not optional, not separate tools. Every `Component` element carries an optional `rami_coordinate`. Every DEM passes through the AAS generator at FAT closure.

## Consequences

- Aligns with German Industrie 4.0 and emerging US/EU regulatory direction.
- Eclipse BaSyx round-trip is part of the example test suite — drift is detected.
- Adds AAS schema dependency (vendored as a JSON file).
- Trade study `trades/aas-vs-other-asset-models.md` documents why we picked AAS over OPC UA companion specs alone.
