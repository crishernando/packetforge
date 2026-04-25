"""Base classes for ISO/IEC/IEEE 42010:2022 viewpoints."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any

from ..dem.models import StandardClause
from ..dem.store import DEMStore


@dataclass
class ViewArtifact:
    viewpoint_id: str
    title: str
    markdown: str = ""
    mermaid_blocks: list[str] = field(default_factory=list)
    tables: dict[str, list[dict[str, Any]]] = field(default_factory=dict)


@dataclass
class CoverageReport:
    viewpoint_id: str
    expected_kinds: list[str]
    found: dict[str, int]
    issues: list[str] = field(default_factory=list)

    @property
    def is_covered(self) -> bool:
        return not self.issues

    def to_dict(self) -> dict[str, Any]:
        return {
            "viewpoint_id": self.viewpoint_id,
            "expected_kinds": self.expected_kinds,
            "found": self.found,
            "issues": self.issues,
            "is_covered": self.is_covered,
        }


class Viewpoint(ABC):
    ID: str = ""
    TITLE: str = ""
    STAKEHOLDERS: list[str] = []
    CONCERNS: list[str] = []
    STANDARD_BASIS: list[StandardClause] = []
    MODEL_KINDS: list[str] = []
    DEM_ELEMENTS_USED: list[str] = []

    @abstractmethod
    def render(self, dem: DEMStore) -> ViewArtifact: ...

    def coverage(self, dem: DEMStore) -> CoverageReport:
        found = {k: len(dem.by_kind(k)) for k in self.DEM_ELEMENTS_USED}
        issues = [f"no {k} elements found" for k, v in found.items() if v == 0]
        return CoverageReport(
            viewpoint_id=self.ID,
            expected_kinds=list(self.DEM_ELEMENTS_USED),
            found=found,
            issues=issues,
        )

    def header_md(self) -> str:
        std = "; ".join(f"{c.standard_id} {c.clause}" for c in self.STANDARD_BASIS) or "n/a"
        return (
            f"# View: {self.TITLE}\n\n"
            f"- **Viewpoint ID:** `{self.ID}`\n"
            f"- **Stakeholders:** {', '.join(self.STAKEHOLDERS)}\n"
            f"- **Concerns:** {', '.join(self.CONCERNS)}\n"
            f"- **Standards:** {std}\n"
            f"- **Model kinds:** {', '.join(self.MODEL_KINDS)}\n"
            f"- **DEM elements used:** {', '.join(self.DEM_ELEMENTS_USED)}\n\n"
        )


__all__ = ["Viewpoint", "ViewArtifact", "CoverageReport", "StandardClause"]
