"""Verification viewpoint — RTM, V-model trace, FAT/SAT plan."""

from __future__ import annotations

from ..dem.models import StandardClause
from ..dem.store import DEMStore
from .base import ViewArtifact, Viewpoint


class VerificationViewpoint(Viewpoint):
    ID = "verification"
    TITLE = "Verification"
    STAKEHOLDERS = ["Quality assurance", "Test engineering", "Customer acceptance"]
    CONCERNS = [
        "Are all requirements covered by tests?",
        "Has each test produced a verdict?",
    ]
    STANDARD_BASIS = [
        StandardClause(standard_id="IEEE-829", clause="all", intent="Test documentation"),
        StandardClause(standard_id="INCOSE-SE-HBv4", clause="Ch. 5", intent="V&V"),
    ]
    MODEL_KINDS = ["Requirements Traceability Matrix", "FAT plan", "SAT plan"]
    DEM_ELEMENTS_USED = [
        "TestCase",
        "TestProcedure",
        "VerificationMethod",
        "VerificationEvent",
        "AcceptanceCriteria",
    ]

    def render(self, dem: DEMStore) -> ViewArtifact:
        from ..generators.rtm import build_rtm

        md = [self.header_md()]
        md.append("## Requirements Traceability Matrix\n")
        md.append(build_rtm(dem))

        md.append("\n## Acceptance criteria by milestone\n")
        md.append("| ID | Milestone | Witness | Open waivers? |")
        md.append("| --- | --- | --- | --- |")
        for ac in dem.by_kind("AcceptanceCriteria"):
            md.append(
                f"| `{ac.id}` | {getattr(ac, 'milestone').value} | "
                f"{'yes' if getattr(ac, 'witness_required', False) else 'no'} | "
                f"{'yes' if getattr(ac, 'open_waivers_allowed', True) else 'no'} |"
            )

        md.append("\n## Verification events\n")
        md.append("| ID | Test case | Verdict | Witness | Executed at |")
        md.append("| --- | --- | --- | --- | --- |")
        for ve in dem.by_kind("VerificationEvent"):
            md.append(
                f"| `{ve.id}` | `{getattr(ve, 'test_case_id', '')}` | "
                f"{getattr(ve, 'verdict').value} | {getattr(ve, 'witness', '')} | "
                f"{getattr(ve, 'executed_at', '') or ''} |"
            )

        return ViewArtifact(viewpoint_id=self.ID, title=self.TITLE, markdown="\n".join(md))
