"""Safety viewpoint — hazard log, safety architecture, SIL/PL allocation."""

from __future__ import annotations

from ..dem.models import StandardClause
from ..dem.store import DEMStore
from .base import ViewArtifact, Viewpoint


class SafetyViewpoint(Viewpoint):
    ID = "safety"
    TITLE = "Safety"
    STAKEHOLDERS = ["Safety engineering", "Operations", "Compliance"]
    CONCERNS = [
        "What hazards are present?",
        "Are required SIL/PL achieved?",
        "Is the FMEA documented?",
    ]
    STANDARD_BASIS = [
        StandardClause(standard_id="IEC-61508-2", clause="§7", intent="Hardware safety integrity"),
        StandardClause(standard_id="IEC-62061", clause="§5", intent="Machinery functional safety"),
        StandardClause(standard_id="ISO-13849-1", clause="§4", intent="Performance Level"),
        StandardClause(standard_id="IEC-60812", clause="§5", intent="FMEA"),
    ]
    MODEL_KINDS = ["Hazard log", "SIL/PL allocation table", "FMEA worksheet"]
    DEM_ELEMENTS_USED = ["Hazard", "RiskControl", "SafetyFunction"]

    def render(self, dem: DEMStore) -> ViewArtifact:
        md = [self.header_md()]
        md.append("## Hazard log\n")
        md.append("| ID | Severity | Frequency | Exposure | Avoidance | Initial | Residual |")
        md.append("| --- | --- | --- | --- | --- | --- | --- |")
        for h in dem.by_kind("Hazard"):
            md.append(
                f"| `{h.id}` | {getattr(h, 'severity', '')} | "
                f"{getattr(h, 'frequency', '')} | {getattr(h, 'exposure', '')} | "
                f"{getattr(h, 'avoidance', '')} | {getattr(h, 'initial_risk', '')} | "
                f"{getattr(h, 'residual_risk', '')} |"
            )

        md.append("\n## Risk controls\n")
        md.append("| ID | Hazard | Type | Description |")
        md.append("| --- | --- | --- | --- |")
        for rc in dem.by_kind("RiskControl"):
            md.append(
                f"| `{rc.id}` | `{getattr(rc, 'hazard_id', '')}` | "
                f"{getattr(rc, 'control_type', '')} | {getattr(rc, 'description', '')} |"
            )

        md.append("\n## Safety functions — SIL/PL allocation\n")
        md.append("| ID | Required SIL | Achieved SIL | Required PL | Achieved PL | Response (ms) |")
        md.append("| --- | --- | --- | --- | --- | --- |")
        for sf in dem.by_kind("SafetyFunction"):
            md.append(
                f"| `{sf.id}` | {getattr(sf, 'required_sil').value} | "
                f"{getattr(sf, 'achieved_sil').value} | "
                f"{getattr(sf, 'required_pl').value} | "
                f"{getattr(sf, 'achieved_pl').value} | "
                f"{getattr(sf, 'response_time_ms', '')} |"
            )

        return ViewArtifact(viewpoint_id=self.ID, title=self.TITLE, markdown="\n".join(md))
