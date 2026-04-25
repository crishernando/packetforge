"""Physical viewpoint — equipment hierarchy, signal/wiring, P&ID-style overview."""

from __future__ import annotations

from ..dem.models import StandardClause
from ..dem.store import DEMStore
from .base import ViewArtifact, Viewpoint


class PhysicalViewpoint(Viewpoint):
    ID = "physical"
    TITLE = "Physical"
    STAKEHOLDERS = ["Mechanical engineering", "Electrical engineering", "Field service"]
    CONCERNS = ["Where is each device?", "What I/O does it have?"]
    STANDARD_BASIS = [
        StandardClause(standard_id="RAMI-4.0", clause="Asset layer", intent="Asset placement"),
    ]
    MODEL_KINDS = ["Equipment hierarchy", "Signal list", "P&ID overview"]
    DEM_ELEMENTS_USED = ["PhysicalElement", "DeploymentNode", "Signal"]

    def render(self, dem: DEMStore) -> ViewArtifact:
        md = [self.header_md()]
        md.append("## Physical elements\n")
        md.append("| ID | Manufacturer | Model | Serial | Location |")
        md.append("| --- | --- | --- | --- | --- |")
        for p in dem.by_kind("PhysicalElement"):
            md.append(
                f"| `{p.id}` | {getattr(p, 'manufacturer', '')} | {getattr(p, 'model', '')} | "
                f"{getattr(p, 'serial', '')} | {getattr(p, 'location', '')} |"
            )

        md.append("\n## Deployment nodes\n")
        md.append("| ID | Address | OS | Role | Safety-rated |")
        md.append("| --- | --- | --- | --- | --- |")
        for n in dem.by_kind("DeploymentNode"):
            md.append(
                f"| `{n.id}` | {getattr(n, 'network_address', '')} | "
                f"{getattr(n, 'operating_system', '')} | {getattr(n, 'role', '')} | "
                f"{'yes' if getattr(n, 'safety_rated', False) else 'no'} |"
            )

        md.append("\n## Signal list\n")
        md.append("| ID | Type | Unit | Range | Deadband | UNS path |")
        md.append("| --- | --- | --- | --- | --- | --- |")
        for s in dem.by_kind("Signal"):
            r = ""
            if getattr(s, "range_min", None) is not None and getattr(s, "range_max", None) is not None:
                r = f"{s.range_min}–{s.range_max}"
            md.append(
                f"| `{s.id}` | {getattr(s, 'signal_type').value} | "
                f"{getattr(s, 'engineering_unit', '')} | {r} | "
                f"{getattr(s, 'deadband', '')} | `{getattr(s, 'uns_path', '')}` |"
            )

        return ViewArtifact(
            viewpoint_id=self.ID,
            title=self.TITLE,
            markdown="\n".join(md),
        )
