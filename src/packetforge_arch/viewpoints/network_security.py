"""Network/security viewpoint — IEC 62443 zone & conduit, SL matrix."""

from __future__ import annotations

from ..dem.models import StandardClause
from ..dem.store import DEMStore
from .base import ViewArtifact, Viewpoint


class NetworkSecurityViewpoint(Viewpoint):
    ID = "network_security"
    TITLE = "Network / Security"
    STAKEHOLDERS = ["IT/OT security", "Controls engineering"]
    CONCERNS = [
        "How are zones segmented?",
        "Which conduits cross which boundaries?",
        "What SL-T applies?",
    ]
    STANDARD_BASIS = [
        StandardClause(standard_id="IEC-62443-3-2", clause="§4", intent="Zone & conduit definition"),
        StandardClause(standard_id="IEC-62443-3-3", clause="FR1..FR7", intent="Foundational requirements"),
    ]
    MODEL_KINDS = ["Zone diagram", "Conduit table", "SL matrix"]
    DEM_ELEMENTS_USED = [
        "NetworkZone",
        "NetworkBoundaryControl",
        "CommunicationProtocol",
        "DeploymentNode",
    ]

    def render(self, dem: DEMStore) -> ViewArtifact:
        from ..generators.zone_conduit import build_zone_conduit_diagram, build_sl_matrix

        md = [self.header_md()]
        md.append("## Zone & conduit diagram\n")
        zc = build_zone_conduit_diagram(dem)
        md.append(zc)

        md.append("\n## SL-T / SL-A matrix\n")
        md.append(build_sl_matrix(dem))

        md.append("\n## Communication protocols\n")
        md.append("| ID | Protocol | Cipher | Auth |")
        md.append("| --- | --- | --- | --- |")
        for cp in dem.by_kind("CommunicationProtocol"):
            md.append(
                f"| `{cp.id}` | {getattr(cp, 'protocol_type').value} | "
                f"{getattr(cp, 'cipher_suite', '')} | {getattr(cp, 'auth_mode', '')} |"
            )

        return ViewArtifact(
            viewpoint_id=self.ID,
            title=self.TITLE,
            markdown="\n".join(md),
            mermaid_blocks=[zc],
        )
