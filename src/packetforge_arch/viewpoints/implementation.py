"""Implementation viewpoint — software components, CIs, change records."""

from __future__ import annotations

from ..dem.models import StandardClause
from ..dem.store import DEMStore
from .base import ViewArtifact, Viewpoint


class ImplementationViewpoint(Viewpoint):
    ID = "implementation"
    TITLE = "Implementation"
    STAKEHOLDERS = ["Software engineering", "Configuration management", "DevOps"]
    CONCERNS = [
        "What software components implement the design?",
        "What configuration items are baselined?",
    ]
    STANDARD_BASIS = [
        StandardClause(standard_id="IEC-61131-3", clause="all", intent="Programming languages"),
        StandardClause(standard_id="MIL-HDBK-2549", clause="all", intent="Configuration management"),
    ]
    MODEL_KINDS = ["Software component diagram", "CI list", "Build/deploy notes"]
    DEM_ELEMENTS_USED = ["SoftwareComponent", "ConfigurationItem", "Artifact"]

    def render(self, dem: DEMStore) -> ViewArtifact:
        md = [self.header_md()]
        md.append("## Software components\n")
        md.append("| ID | Type | Language | Repository |")
        md.append("| --- | --- | --- | --- |")
        for c in dem.by_kind("SoftwareComponent"):
            md.append(
                f"| `{c.id}` | {getattr(c, 'component_type').value} | "
                f"{getattr(c, 'language', '')} | {getattr(c, 'repository', '')} |"
            )

        md.append("\n## Configuration items\n")
        md.append("| ID | CI type | Baseline | Revision |")
        md.append("| --- | --- | --- | --- |")
        for ci in dem.by_kind("ConfigurationItem"):
            md.append(
                f"| `{ci.id}` | {getattr(ci, 'ci_type').value} | "
                f"{getattr(ci, 'baseline', '')} | {getattr(ci, 'revision', '')} |"
            )

        md.append("\n## Artifacts\n")
        for a in dem.by_kind("Artifact"):
            md.append(
                f"- `{a.id}` ({getattr(a, 'artifact_type').value}): "
                f"{getattr(a, 'storage_uri', '')}"
            )

        return ViewArtifact(viewpoint_id=self.ID, title=self.TITLE, markdown="\n".join(md))
