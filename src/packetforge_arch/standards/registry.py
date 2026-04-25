"""Hard-coded registry of every standard cited by the DEM.

Each entry carries id, full title, year, governing body, scope summary,
canonical URL, and the most-likely-cited clauses. The registry is used by
viewpoint modules, generators, and the documentation page
``docs/arch/standards.md``.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class StandardEntry:
    id: str
    title: str
    year: str
    body: str
    scope: str
    url: str
    key_clauses: tuple[str, ...] = field(default_factory=tuple)


REGISTRY: dict[str, StandardEntry] = {
    e.id: e
    for e in [
        StandardEntry(
            id="INCOSE-SE-HBv4",
            title="INCOSE Systems Engineering Handbook v4",
            year="2015",
            body="INCOSE",
            scope="Systems engineering process baseline used by the DEM lifecycle.",
            url="https://www.incose.org/products-and-publications/se-handbook",
            key_clauses=("Ch. 4 Technical Processes", "Ch. 5 Verification & Validation"),
        ),
        StandardEntry(
            id="IEC-29148",
            title="ISO/IEC/IEEE 29148 — Requirements engineering",
            year="2018",
            body="ISO/IEC/IEEE",
            scope="Requirements process and content for systems and software.",
            url="https://www.iso.org/standard/72089.html",
            key_clauses=("§5 Process", "§9 Requirements specification"),
        ),
        StandardEntry(
            id="ISO-IEC-IEEE-42010-2022",
            title="ISO/IEC/IEEE 42010 — Architecture description",
            year="2022",
            body="ISO/IEC/IEEE",
            scope="Architecture description framework: stakeholders, concerns, viewpoints, views.",
            url="https://www.iso.org/standard/74393.html",
            key_clauses=("§5.6 Architecture description", "§6 Viewpoints"),
        ),
        StandardEntry(
            id="IEC-62264-1",
            title="IEC 62264-1 — Enterprise-control system integration: Models & terminology",
            year="2013",
            body="IEC",
            scope="ISA-95 hierarchy and object models for enterprise/control integration.",
            url="https://webstore.iec.ch/publication/6675",
            key_clauses=("§5 Hierarchy", "§7 Object models"),
        ),
        StandardEntry(
            id="IEC-62264-2",
            title="IEC 62264-2 — Object model attributes",
            year="2013",
            body="IEC",
            scope="ISA-95 Part 2 attribute definitions used by the information viewpoint.",
            url="https://webstore.iec.ch/publication/6676",
        ),
        StandardEntry(
            id="IEC-62264-3",
            title="IEC 62264-3 — Activity models for MOM",
            year="2016",
            body="IEC",
            scope="Manufacturing operations management activity models.",
            url="https://webstore.iec.ch/publication/24797",
        ),
        StandardEntry(
            id="IEC-62264-4",
            title="IEC 62264-4 — Object models and attributes for MOM integration",
            year="2015",
            body="IEC",
            scope="Detailed MOM object models and integration attributes.",
            url="https://webstore.iec.ch/publication/22321",
        ),
        StandardEntry(
            id="IEC-61512-1",
            title="IEC 61512-1 — Batch control: Models & terminology (ISA-88)",
            year="1997",
            body="IEC",
            scope="ISA-88 procedure/recipe model for the behavioral viewpoint.",
            url="https://webstore.iec.ch/publication/5528",
            key_clauses=("§5 Procedural model", "§6 Recipe model"),
        ),
        StandardEntry(
            id="RAMI-4.0",
            title="RAMI 4.0 / IEC PAS 63088 — Reference architecture for Industry 4.0",
            year="2017",
            body="IEC",
            scope="3D reference architecture: layers × life-cycle × hierarchy.",
            url="https://webstore.iec.ch/publication/30082",
        ),
        StandardEntry(
            id="IEC-PAS-63088",
            title="IEC PAS 63088 — Smart manufacturing reference architecture (RAMI 4.0)",
            year="2017",
            body="IEC",
            scope="Same as RAMI-4.0; tracked separately when cited explicitly.",
            url="https://webstore.iec.ch/publication/30082",
        ),
        StandardEntry(
            id="IEC-63278",
            title="IEC 63278-1 — Asset Administration Shell (AAS)",
            year="2023",
            body="IEC",
            scope="AAS structure for digital twin information exchange.",
            url="https://webstore.iec.ch/publication/65628",
            key_clauses=("§7 Submodels", "§8 Identifiers"),
        ),
        StandardEntry(
            id="IDTA-AAS",
            title="IDTA Asset Administration Shell submodel templates",
            year="2024",
            body="IDTA",
            scope="Industry-curated AAS submodel templates (Nameplate, Documentation, ...).",
            url="https://industrialdigitaltwin.org/en/content-hub",
        ),
        StandardEntry(
            id="IEC-62443-3-2",
            title="IEC 62443-3-2 — Security risk assessment for system design",
            year="2020",
            body="IEC",
            scope="Zone & conduit definition + target SLs.",
            url="https://webstore.iec.ch/publication/30727",
            key_clauses=("§4 ZCR steps", "§5 Documentation"),
        ),
        StandardEntry(
            id="IEC-62443-3-3",
            title="IEC 62443-3-3 — System security requirements and security levels",
            year="2013",
            body="IEC",
            scope="Foundational requirements (FR1..FR7) and SL-T capabilities.",
            url="https://webstore.iec.ch/publication/7033",
        ),
        StandardEntry(
            id="IEC-62443-2-4",
            title="IEC 62443-2-4 — Security program requirements for IACS service providers",
            year="2015",
            body="IEC",
            scope="Service-provider security capabilities; integrator responsibilities.",
            url="https://webstore.iec.ch/publication/22810",
        ),
        StandardEntry(
            id="IEC-61508-2",
            title="IEC 61508-2 — Functional safety: requirements for E/E/PE systems",
            year="2010",
            body="IEC",
            scope="Functional safety lifecycle and SIL allocation for hardware.",
            url="https://webstore.iec.ch/publication/5516",
            key_clauses=("§7 Hardware safety integrity",),
        ),
        StandardEntry(
            id="IEC-62061",
            title="IEC 62061 — Functional safety for machinery",
            year="2021",
            body="IEC",
            scope="SIL determination for safety-related electrical control systems on machinery.",
            url="https://webstore.iec.ch/publication/59927",
        ),
        StandardEntry(
            id="ISO-13849-1",
            title="ISO 13849-1 — Safety of machinery: safety-related parts of control systems",
            year="2023",
            body="ISO",
            scope="Performance Level (PL) determination and validation.",
            url="https://www.iso.org/standard/73481.html",
            key_clauses=("§4 Safety functions", "§6 Categories"),
        ),
        StandardEntry(
            id="ANSI-B11",
            title="ANSI B11 — Machine safety standards",
            year="2020",
            body="ANSI",
            scope="US-aligned machine safety risk assessment + safeguards.",
            url="https://www.b11standards.org/standards",
        ),
        StandardEntry(
            id="ISA-18.2",
            title="ANSI/ISA-18.2 / IEC 62682 — Management of alarm systems",
            year="2016",
            body="ISA / IEC",
            scope="Alarm-management lifecycle, philosophy document, rationalisation.",
            url="https://www.isa.org/standards-and-publications/isa-standards/isa-18-2",
        ),
        StandardEntry(
            id="IEC-62682",
            title="IEC 62682 — Management of alarm systems for the process industries",
            year="2022",
            body="IEC",
            scope="International twin to ISA-18.2.",
            url="https://webstore.iec.ch/publication/67714",
        ),
        StandardEntry(
            id="ISA-101",
            title="ANSI/ISA-101.01 — Human-machine interfaces for process automation",
            year="2015",
            body="ISA",
            scope="HMI lifecycle, style guide, performance metrics.",
            url="https://www.isa.org/standards-and-publications/isa-standards/isa-101-01",
        ),
        StandardEntry(
            id="AS9100D",
            title="AS9100D — Quality management for aviation, space, defense",
            year="2016",
            body="SAE / IAQG",
            scope="Aerospace quality management overlay on ISO 9001.",
            url="https://www.sae.org/standards/content/as9100d/",
        ),
        StandardEntry(
            id="IEEE-829",
            title="IEEE 829 — Software & system test documentation (now ISO/IEC/IEEE 29119-3)",
            year="2008",
            body="IEEE",
            scope="Test plan, design, procedure, and report templates.",
            url="https://standards.ieee.org/ieee/829/3787/",
        ),
        StandardEntry(
            id="IEC-61131-3",
            title="IEC 61131-3 — Programmable controllers: programming languages",
            year="2013",
            body="IEC",
            scope="LD / FBD / SFC / IL / ST / CFC for the implementation viewpoint.",
            url="https://webstore.iec.ch/publication/4552",
        ),
        StandardEntry(
            id="IEC-62890",
            title="IEC 62890 — Lifecycle management for products and systems used in IACS",
            year="2020",
            body="IEC",
            scope="Lifecycle stages used by RAMI 4.0 axis.",
            url="https://webstore.iec.ch/publication/30654",
        ),
        StandardEntry(
            id="IEC-60812",
            title="IEC 60812 — Failure modes and effects analysis (FMEA)",
            year="2018",
            body="IEC",
            scope="FMEA process for the safety viewpoint.",
            url="https://webstore.iec.ch/publication/26359",
        ),
        StandardEntry(
            id="IEC-61511",
            title="IEC 61511 — Functional safety: safety instrumented systems for the process industry",
            year="2016",
            body="IEC",
            scope="SIS lifecycle for process industries; cross-referenced from machinery cells.",
            url="https://webstore.iec.ch/publication/24241",
        ),
        StandardEntry(
            id="MIL-HDBK-2549",
            title="MIL-HDBK-2549 — Configuration management guidance",
            year="1997",
            body="US DoD",
            scope="Configuration management baseline practices.",
            url="https://everyspec.com/MIL-HDBK/MIL-HDBK-2000-2999/MIL-HDBK-2549_15098/",
        ),
    ]
}


def get_standard(standard_id: str) -> StandardEntry | None:
    return REGISTRY.get(standard_id)


__all__ = ["REGISTRY", "StandardEntry", "get_standard"]
