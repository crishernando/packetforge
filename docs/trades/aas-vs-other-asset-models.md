# Trade Study: AAS vs Other Asset Models

## Question

Which asset/digital-twin description model should packetforge-arch emit?

## Options

| Option | Pros | Cons |
|---|---|---|
| **AAS (IEC 63278)** (chosen) | open standard, German Industrie 4.0 alignment, growing US/EU adoption, JSON+XML+RDF serializations, BaSyx tooling | submodel ecosystem still maturing, dual XML/JSON serialization choices |
| OPC UA companion specs | mature, runtime-oriented | runtime metadata only, not lifecycle |
| Eclipse Sparkplug | lightweight | telemetry-focused, not architectural |
| Custom JSON schema | total control | reinvents the wheel; no ecosystem |
| DTDL (Microsoft Digital Twins Definition Language) | good Azure tooling | Azure-centric, less neutral |

## Decision

AAS Type 1 JSON submodel. Type 2 (XML) and Type 3 (RDF) are easy follow-ons. RAMI 4.0 coordinates accompany every Component.

## Drivers

- Customer requests skew European-industrial; AAS is the de-facto answer there.
- BaSyx round-trip lets us prove correctness in CI.
- AAS submodels can be re-emitted as OPC UA companion specs if needed (one-way).

## See also

- [ADR-0025: AAS + RAMI 4.0 as first-class outputs](../adrs/0025-aas-rami-output.md)
- [AAS and RAMI](../arch/aas-and-rami.md)
