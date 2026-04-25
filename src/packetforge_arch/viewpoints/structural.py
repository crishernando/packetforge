"""Structural viewpoint — block-definition (BDD), internal-block (IBD), interface map."""

from __future__ import annotations

from ..dem.models import StandardClause
from ..dem.store import DEMStore
from .base import ViewArtifact, Viewpoint


class StructuralViewpoint(Viewpoint):
    ID = "structural"
    TITLE = "Structural"
    STAKEHOLDERS = ["Systems engineering", "Mechanical engineering", "Electrical engineering"]
    CONCERNS = ["What are the building blocks?", "How are they connected?"]
    STANDARD_BASIS = [
        StandardClause(standard_id="INCOSE-SE-HBv4", clause="Ch. 4", intent="Architecture description"),
        StandardClause(standard_id="ISO-IEC-IEEE-42010-2022", clause="§5.6", intent="Structural views"),
    ]
    MODEL_KINDS = ["BDD", "IBD", "Interface table"]
    DEM_ELEMENTS_USED = ["LogicalSubsystem", "SystemElement", "Interface", "InterfaceControlDocument"]

    def render(self, dem: DEMStore) -> ViewArtifact:
        md = [self.header_md()]
        md.append("## Block definition diagram (BDD)\n")
        bdd = ["```mermaid", "graph TB"]
        for ls in dem.by_kind("LogicalSubsystem"):
            bdd.append(f"  {_s(ls.id)}[\"<<{getattr(ls, 'isa95_type').value}>><br/>{ls.id}\"]")
        for ls in dem.by_kind("LogicalSubsystem"):
            for child in getattr(ls, "children_ids", []):
                bdd.append(f"  {_s(ls.id)} --o {_s(child)}")
        bdd.append("```")
        md.append("\n".join(bdd))

        md.append("\n## Internal block diagram (IBD) — interfaces\n")
        ibd = ["```mermaid", "graph LR"]
        nodes: set[str] = set()
        for iface in dem.by_kind("Interface"):
            nodes.add(iface.source_id)
            nodes.add(iface.target_id)
        for n in nodes:
            ibd.append(f"  {_s(n)}[\"{n}\"]")
        for iface in dem.by_kind("Interface"):
            label = f"{getattr(iface, 'interface_type').value}: {iface.id}"
            ibd.append(f"  {_s(iface.source_id)} -- {label} --> {_s(iface.target_id)}")
        ibd.append("```")
        md.append("\n".join(ibd))

        md.append("\n## Interface table\n")
        md.append("| ID | Type | Source | Target | Protocol | ICD |")
        md.append("| --- | --- | --- | --- | --- | --- |")
        icds_by_iface = {
            getattr(i, "interface_id", ""): i.id
            for i in dem.by_kind("InterfaceControlDocument")
        }
        for i in dem.by_kind("Interface"):
            md.append(
                f"| `{i.id}` | {getattr(i, 'interface_type').value} | "
                f"`{i.source_id}` | `{i.target_id}` | "
                f"{getattr(i, 'protocol', '')} | `{icds_by_iface.get(i.id, '')}` |"
            )

        return ViewArtifact(
            viewpoint_id=self.ID,
            title=self.TITLE,
            markdown="\n".join(md),
            mermaid_blocks=["\n".join(bdd), "\n".join(ibd)],
        )


def _s(s: str) -> str:
    return s.replace("-", "_").replace(":", "_").replace(".", "_")
