"""ISO/IEC/IEEE 42010:2022 viewpoints."""

from .base import CoverageReport, ViewArtifact, Viewpoint
from .behavioral import BehavioralViewpoint
from .functional import FunctionalViewpoint
from .implementation import ImplementationViewpoint
from .information import InformationViewpoint
from .network_security import NetworkSecurityViewpoint
from .operational import OperationalViewpoint
from .physical import PhysicalViewpoint
from .safety import SafetyViewpoint
from .structural import StructuralViewpoint
from .verification import VerificationViewpoint

VIEWPOINTS: dict[str, type[Viewpoint]] = {
    OperationalViewpoint.ID: OperationalViewpoint,
    FunctionalViewpoint.ID: FunctionalViewpoint,
    StructuralViewpoint.ID: StructuralViewpoint,
    BehavioralViewpoint.ID: BehavioralViewpoint,
    PhysicalViewpoint.ID: PhysicalViewpoint,
    InformationViewpoint.ID: InformationViewpoint,
    NetworkSecurityViewpoint.ID: NetworkSecurityViewpoint,
    SafetyViewpoint.ID: SafetyViewpoint,
    VerificationViewpoint.ID: VerificationViewpoint,
    ImplementationViewpoint.ID: ImplementationViewpoint,
}


def get_viewpoint(vp_id: str) -> Viewpoint:
    cls = VIEWPOINTS.get(vp_id)
    if cls is None:
        raise KeyError(f"unknown viewpoint id: {vp_id!r} (known: {sorted(VIEWPOINTS)})")
    return cls()


__all__ = [
    "VIEWPOINTS",
    "Viewpoint",
    "ViewArtifact",
    "CoverageReport",
    "get_viewpoint",
    "OperationalViewpoint",
    "FunctionalViewpoint",
    "StructuralViewpoint",
    "BehavioralViewpoint",
    "PhysicalViewpoint",
    "InformationViewpoint",
    "NetworkSecurityViewpoint",
    "SafetyViewpoint",
    "VerificationViewpoint",
    "ImplementationViewpoint",
]
