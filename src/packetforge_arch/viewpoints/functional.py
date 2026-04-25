"""Functional viewpoint — FFBD, N², ISA-88 procedure tree."""

from __future__ import annotations

from ..dem.models import StandardClause
from ..dem.store import DEMStore
from .base import ViewArtifact, Viewpoint


class FunctionalViewpoint(Viewpoint):
    ID = "functional"
    TITLE = "Functional"
    STAKEHOLDERS = ["Systems engineering", "Process engineering"]
    CONCERNS = [
        "What functions does the cell perform and how do they interact?",
        "How are functions allocated to subsystems?",
    ]
    STANDARD_BASIS = [
        StandardClause(standard_id="INCOSE-SE-HBv4", clause="Ch. 4", intent="Functional decomposition"),
        StandardClause(standard_id="IEC-61512-1", clause="§5", intent="ISA-88 procedural model"),
    ]
    MODEL_KINDS = ["FFBD", "N² matrix", "ISA-88 procedure tree", "Function allocation table"]
    DEM_ELEMENTS_USED = [
        "SystemFunction",
        "FunctionAllocation",
        "ActivityModel",
        "Interface",
        "ISA88ProcedureElement",
        "ISA88Recipe",
    ]

    def render(self, dem: DEMStore) -> ViewArtifact:
        md = [self.header_md()]

        md.append("## System functions\n")
        for f in dem.by_kind("SystemFunction"):
            md.append(f"- `{f.id}` — {f.description}")
        if not dem.by_kind("SystemFunction"):
            md.append("_(no SystemFunction elements)_")

        md.append("\n## Function allocation\n")
        md.append("| Function | Allocated to | Rationale |")
        md.append("| --- | --- | --- |")
        for fa in dem.by_kind("FunctionAllocation"):
            md.append(
                f"| `{getattr(fa, 'function_id', '')}` | `{getattr(fa, 'allocated_to', '')}` | "
                f"{getattr(fa, 'rationale', '')} |"
            )

        md.append("\n## ISA-88 procedure tree\n")
        proc_md = ["```mermaid", "graph TD"]
        for p in dem.by_kind("ISA88ProcedureElement"):
            proc_md.append(f"  {_s(p.id)}[\"{p.id}<br/>{getattr(p, 'level').value}\"]")
            parent = getattr(p, "parent_id", None)
            if parent:
                proc_md.append(f"  {_s(parent)} --> {_s(p.id)}")
        proc_md.append("```")
        if dem.by_kind("ISA88ProcedureElement"):
            md.append("\n".join(proc_md))

        md.append("\n## N² interaction matrix\n")
        from ..generators.n_squared import build_n_squared

        md.append(build_n_squared(dem))

        return ViewArtifact(
            viewpoint_id=self.ID,
            title=self.TITLE,
            markdown="\n".join(md),
            mermaid_blocks=["\n".join(proc_md)] if dem.by_kind("ISA88ProcedureElement") else [],
        )


def _s(s: str) -> str:
    return s.replace("-", "_").replace(":", "_").replace(".", "_")
