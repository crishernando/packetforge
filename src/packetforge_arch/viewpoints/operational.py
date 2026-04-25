"""Operational viewpoint — ISA-95 functional hierarchy + production flow."""

from __future__ import annotations

from ..dem.models import StandardClause
from ..dem.store import DEMStore
from .base import ViewArtifact, Viewpoint


class OperationalViewpoint(Viewpoint):
    ID = "operational"
    TITLE = "Operational"
    STAKEHOLDERS = ["Operations", "Production engineering", "Plant management"]
    CONCERNS = [
        "How does this cell fit within the ISA-95 plant hierarchy?",
        "What is the end-to-end production flow and capacity?",
    ]
    STANDARD_BASIS = [
        StandardClause(standard_id="IEC-62264-1", clause="§5", intent="Functional hierarchy"),
        StandardClause(standard_id="IEC-62264-3", clause="§6", intent="Activity models"),
    ]
    MODEL_KINDS = ["ISA-95 hierarchy diagram", "Operational flow diagram", "Capacity table"]
    DEM_ELEMENTS_USED = [
        "OperationalConcept",
        "ProductDefinition",
        "ProductionCapability",
        "ProcessSegment",
        "JobOrder",
        "LogicalSubsystem",
    ]

    def render(self, dem: DEMStore) -> ViewArtifact:
        md = [self.header_md()]
        md.append("## ISA-95 hierarchy\n")
        mermaid = ["```mermaid", "graph TD"]
        roots = [s for s in dem.by_kind("LogicalSubsystem") if not getattr(s, "parent_id", None)]
        for s in dem.by_kind("LogicalSubsystem"):
            label = f"{s.id}<br/>{getattr(s, 'isa95_type').value}"
            mermaid.append(f"  {_safe(s.id)}[\"{label}\"]")
            for child in getattr(s, "children_ids", []):
                mermaid.append(f"  {_safe(s.id)} --> {_safe(child)}")
        mermaid.append("```")
        md.append("\n".join(mermaid))

        md.append("\n## Production capabilities\n")
        md.append("| ID | Type | Capacity |")
        md.append("| --- | --- | --- |")
        for c in dem.by_kind("ProductionCapability"):
            cap = (
                f"{getattr(c, 'capacity', '')} {getattr(c, 'capacity_unit', '')}"
                if getattr(c, "capacity", None) is not None
                else "n/a"
            )
            md.append(f"| `{c.id}` | {getattr(c, 'capability_type', '')} | {cap} |")
        if not dem.by_kind("ProductionCapability"):
            md.append("| _(none)_ | | |")

        md.append("\n## Process segments\n")
        for ps in dem.by_kind("ProcessSegment"):
            d = (getattr(ps, "duration_seconds", None) or 0)
            md.append(f"- `{ps.id}` — {ps.description} (~{d}s)")
        return ViewArtifact(
            viewpoint_id=self.ID,
            title=self.TITLE,
            markdown="\n".join(md),
            mermaid_blocks=["\n".join(mermaid)],
            tables={
                "capabilities": [
                    {"id": c.id, "type": getattr(c, "capability_type", ""),
                     "capacity": getattr(c, "capacity", None)}
                    for c in dem.by_kind("ProductionCapability")
                ]
            },
        )


def _safe(s: str) -> str:
    return s.replace("-", "_").replace(":", "_").replace(".", "_")
