"""Information viewpoint — ISA-95 information model, UNS, AAS submodel."""

from __future__ import annotations

from ..dem.models import StandardClause
from ..dem.store import DEMStore
from .base import ViewArtifact, Viewpoint


class InformationViewpoint(Viewpoint):
    ID = "information"
    TITLE = "Information"
    STAKEHOLDERS = ["MES integration", "Data engineering", "IT/OT"]
    CONCERNS = [
        "What information flows between layers?",
        "Are AAS submodels and UNS topics defined?",
    ]
    STANDARD_BASIS = [
        StandardClause(standard_id="IEC-62264-2", clause="§5", intent="Object attributes"),
        StandardClause(standard_id="IEC-63278", clause="§7", intent="AAS submodels"),
    ]
    MODEL_KINDS = ["UNS tag register", "AAS submodel index", "Object diagram"]
    DEM_ELEMENTS_USED = ["Signal", "SoftwareComponent", "Artifact", "PhysicalElement"]

    def render(self, dem: DEMStore) -> ViewArtifact:
        md = [self.header_md()]
        md.append("## UNS tag register\n")
        md.append("| Tag | Type | Element | Description |")
        md.append("| --- | --- | --- | --- |")
        for s in dem.by_kind("Signal"):
            tag = getattr(s, "uns_path", "") or "(no UNS path)"
            md.append(
                f"| `{tag}` | {getattr(s, 'signal_type').value} | `{s.id}` | "
                f"{s.description} |"
            )

        md.append("\n## AAS submodel candidates\n")
        for p in dem.by_kind("PhysicalElement"):
            md.append(f"- `{p.id}` — submodel: `Nameplate`, `TechnicalData`, `Identification`")

        md.append("\n## Software components (information producers/consumers)\n")
        md.append("| ID | Type | Language | Repository |")
        md.append("| --- | --- | --- | --- |")
        for c in dem.by_kind("SoftwareComponent"):
            md.append(
                f"| `{c.id}` | {getattr(c, 'component_type').value} | "
                f"{getattr(c, 'language', '')} | {getattr(c, 'repository', '')} |"
            )

        return ViewArtifact(viewpoint_id=self.ID, title=self.TITLE, markdown="\n".join(md))
