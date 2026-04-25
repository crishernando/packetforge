"""Pydantic v2 models covering the entire Domain Engineering Model.

Each element inherits from :class:`DEMElement`, which carries the
**common envelope**: ``id``, ``version``, ``description``, ``source_file``,
``provenance``, ``traces_to``, ``standards``, ``tags``.

The envelope is what makes traceability, change-impact, and SHACL validation
generic across element types.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from .enums import (
    ArtifactType,
    BoundaryControlType,
    CIType,
    CommunicationProtocolType,
    GateMilestone,
    GenerationMode,
    ISA88Level,
    ISA95Type,
    InterfaceType,
    PerformanceLevel,
    PurdueLevel,
    RAMI4Hierarchy,
    RAMI4LifeCycle,
    RAMI4Layer,
    RequirementType,
    SIL,
    SecurityLevel,
    SignalType,
    SoftwareComponentType,
    Verdict,
    ZoneType,
)


# ---------------------------------------------------------------------------
# Common helpers
# ---------------------------------------------------------------------------


class StandardClause(BaseModel):
    """Pointer to a clause within a standard (e.g. IEC 62264-1 §5.2)."""

    model_config = ConfigDict(extra="forbid")

    standard_id: str
    clause: str
    intent: str = ""


class Provenance(BaseModel):
    model_config = ConfigDict(extra="forbid")

    created_by: str = "unknown"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_modified_at: datetime = Field(default_factory=datetime.utcnow)
    parent_baseline: str | None = None


class RAMI4Coordinate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    layer: RAMI4Layer
    life_cycle: RAMI4LifeCycle = RAMI4LifeCycle.INSTANCE_USAGE
    hierarchy: RAMI4Hierarchy = RAMI4Hierarchy.STATION


class DEMElement(BaseModel):
    """Common envelope shared by every DEM element."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    kind: str
    id: str = Field(pattern=r"^[A-Z][A-Z0-9_\-:.]*$")
    version: str = "0.1.0"
    description: str = ""
    source_file: str | None = None
    provenance: Provenance = Field(default_factory=Provenance)
    traces_to: list[str] = Field(default_factory=list)
    standards: list[StandardClause] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Stakeholder & operational
# ---------------------------------------------------------------------------


class Stakeholder(DEMElement):
    kind: Literal["Stakeholder"] = "Stakeholder"
    role: str = ""
    organization: str = ""


class StakeholderConcern(DEMElement):
    kind: Literal["StakeholderConcern"] = "StakeholderConcern"
    stakeholder_id: str
    statement: str = ""
    priority: Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"] = "MEDIUM"


class OperationalConcept(DEMElement):
    kind: Literal["OperationalConcept"] = "OperationalConcept"
    mission: str = ""
    operational_environment: str = ""


class ProductDefinition(DEMElement):
    kind: Literal["ProductDefinition"] = "ProductDefinition"
    part_number: str = ""
    revision: str = ""
    bom: list[str] = Field(default_factory=list)


class ProductionCapability(DEMElement):
    kind: Literal["ProductionCapability"] = "ProductionCapability"
    capability_type: str = ""
    capacity: float | None = None
    capacity_unit: str = ""


class ProcessSegment(DEMElement):
    """ISA-95 ProcessSegment."""

    kind: Literal["ProcessSegment"] = "ProcessSegment"
    duration_seconds: float | None = None
    parameters: dict[str, Any] = Field(default_factory=dict)


class JobOrder(DEMElement):
    kind: Literal["JobOrder"] = "JobOrder"
    work_order_number: str = ""
    quantity: int = 1
    scheduled_start: datetime | None = None
    scheduled_end: datetime | None = None


# ---------------------------------------------------------------------------
# Functional / structural
# ---------------------------------------------------------------------------


class Requirement(DEMElement):
    kind: Literal["Requirement"] = "Requirement"
    requirement_type: RequirementType = RequirementType.FUNCTIONAL
    statement: str = ""
    rationale: str = ""
    priority: Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"] = "MEDIUM"
    verifiable: bool = True
    verification_method: str = ""


class SystemFunction(DEMElement):
    kind: Literal["SystemFunction"] = "SystemFunction"
    inputs: list[str] = Field(default_factory=list)
    outputs: list[str] = Field(default_factory=list)


class FunctionAllocation(DEMElement):
    kind: Literal["FunctionAllocation"] = "FunctionAllocation"
    function_id: str
    allocated_to: str
    rationale: str = ""


class ActivityModel(DEMElement):
    kind: Literal["ActivityModel"] = "ActivityModel"
    activities: list[str] = Field(default_factory=list)
    flow: list[tuple[str, str]] = Field(default_factory=list)


class LogicalSubsystem(DEMElement):
    kind: Literal["LogicalSubsystem"] = "LogicalSubsystem"
    isa95_type: ISA95Type = ISA95Type.WORK_UNIT
    parent_id: str | None = None
    children_ids: list[str] = Field(default_factory=list)


class Interface(DEMElement):
    kind: Literal["Interface"] = "Interface"
    interface_type: InterfaceType = InterfaceType.DATA
    source_id: str
    target_id: str
    protocol: str = ""
    payload: str = ""


class InterfaceControlDocument(DEMElement):
    kind: Literal["InterfaceControlDocument"] = "InterfaceControlDocument"
    interface_id: str
    sections: list[str] = Field(default_factory=list)


class SystemElement(DEMElement):
    kind: Literal["SystemElement"] = "SystemElement"
    element_class: str = ""


# ---------------------------------------------------------------------------
# Behavioral
# ---------------------------------------------------------------------------


class StateTransition(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source: str
    target: str
    event: str = ""
    guard: str = ""
    action: str = ""


class StateMachineModel(DEMElement):
    kind: Literal["StateMachineModel"] = "StateMachineModel"
    states: list[str] = Field(default_factory=list)
    initial_state: str = ""
    transitions: list[StateTransition] = Field(default_factory=list)


class OperationalScenario(DEMElement):
    kind: Literal["OperationalScenario"] = "OperationalScenario"
    actors: list[str] = Field(default_factory=list)
    steps: list[str] = Field(default_factory=list)


class InteractionModel(DEMElement):
    kind: Literal["InteractionModel"] = "InteractionModel"
    participants: list[str] = Field(default_factory=list)
    messages: list[tuple[str, str, str]] = Field(default_factory=list)


class ISA88ProcedureElement(DEMElement):
    kind: Literal["ISA88ProcedureElement"] = "ISA88ProcedureElement"
    level: ISA88Level = ISA88Level.PHASE
    parent_id: str | None = None


class ISA88Recipe(DEMElement):
    kind: Literal["ISA88Recipe"] = "ISA88Recipe"
    procedure_root_id: str = ""
    formula: dict[str, Any] = Field(default_factory=dict)


# ---------------------------------------------------------------------------
# Physical
# ---------------------------------------------------------------------------


class PhysicalElement(DEMElement):
    kind: Literal["PhysicalElement"] = "PhysicalElement"
    manufacturer: str = ""
    model: str = ""
    serial: str = ""
    location: str = ""
    rami4: RAMI4Coordinate | None = None


class DeploymentNode(DEMElement):
    kind: Literal["DeploymentNode"] = "DeploymentNode"
    network_address: str = ""
    operating_system: str = ""
    role: str = ""
    safety_rated: bool = False


class Signal(DEMElement):
    kind: Literal["Signal"] = "Signal"
    signal_type: SignalType = SignalType.DI
    engineering_unit: str = ""
    range_min: float | None = None
    range_max: float | None = None
    deadband: float | None = None
    uns_path: str = ""


# ---------------------------------------------------------------------------
# Information
# ---------------------------------------------------------------------------


class SoftwareComponent(DEMElement):
    kind: Literal["SoftwareComponent"] = "SoftwareComponent"
    component_type: SoftwareComponentType = SoftwareComponentType.PLC_PROGRAM
    language: str = ""
    repository: str = ""


class Artifact(DEMElement):
    kind: Literal["Artifact"] = "Artifact"
    artifact_type: ArtifactType = ArtifactType.REPORT
    storage_uri: str = ""


# ---------------------------------------------------------------------------
# Network / security
# ---------------------------------------------------------------------------


class NetworkZone(DEMElement):
    kind: Literal["NetworkZone"] = "NetworkZone"
    purdue_level: PurdueLevel = PurdueLevel.L2_SUPERVISE
    security_level: SecurityLevel = SecurityLevel.SL1
    zone_type: ZoneType = ZoneType.CONTROL


class NetworkBoundaryControl(DEMElement):
    kind: Literal["NetworkBoundaryControl"] = "NetworkBoundaryControl"
    control_type: BoundaryControlType = BoundaryControlType.FIREWALL
    from_zone: str
    to_zone: str
    rules: list[str] = Field(default_factory=list)


class CommunicationProtocol(DEMElement):
    kind: Literal["CommunicationProtocol"] = "CommunicationProtocol"
    protocol_type: CommunicationProtocolType = CommunicationProtocolType.OPCUA
    cipher_suite: str = ""
    auth_mode: str = ""


# ---------------------------------------------------------------------------
# Safety
# ---------------------------------------------------------------------------


class Hazard(DEMElement):
    kind: Literal["Hazard"] = "Hazard"
    severity: Literal["S1", "S2"] = "S1"
    frequency: Literal["F1", "F2"] = "F1"
    exposure: Literal["E1", "E2"] = "E1"
    avoidance: Literal["A1", "A2"] = "A1"
    initial_risk: str = ""
    residual_risk: str = ""


class RiskControl(DEMElement):
    kind: Literal["RiskControl"] = "RiskControl"
    hazard_id: str
    control_type: Literal["DESIGN", "GUARD", "PPE", "ADMIN"] = "DESIGN"
    description: str = ""


class SafetyFunction(DEMElement):
    kind: Literal["SafetyFunction"] = "SafetyFunction"
    required_sil: SIL = SIL.SIL_NONE
    required_pl: PerformanceLevel = PerformanceLevel.PL_NONE
    achieved_sil: SIL = SIL.SIL_NONE
    achieved_pl: PerformanceLevel = PerformanceLevel.PL_NONE
    sistema_link: str = ""
    response_time_ms: float | None = None


# ---------------------------------------------------------------------------
# Verification
# ---------------------------------------------------------------------------


class VerificationMethod(DEMElement):
    kind: Literal["VerificationMethod"] = "VerificationMethod"
    method: Literal["TEST", "ANALYSIS", "INSPECTION", "DEMONSTRATION"] = "TEST"


class TestStep(BaseModel):
    model_config = ConfigDict(extra="forbid")

    step_number: int
    action: str
    expected_result: str = ""


class TestProcedure(DEMElement):
    kind: Literal["TestProcedure"] = "TestProcedure"
    steps: list[TestStep] = Field(default_factory=list)


class TestCase(DEMElement):
    kind: Literal["TestCase"] = "TestCase"
    requirement_ids: list[str] = Field(default_factory=list)
    procedure_id: str | None = None
    expected_outcome: str = ""

    # Tell pytest this class is not a test container.
    __test__ = False


class AcceptanceCriteria(DEMElement):
    kind: Literal["AcceptanceCriteria"] = "AcceptanceCriteria"
    milestone: GateMilestone = GateMilestone.PDR
    gate_requirements: list[str] = Field(default_factory=list)
    witness_required: bool = False
    open_waivers_allowed: bool = True


class VerificationEvent(DEMElement):
    kind: Literal["VerificationEvent"] = "VerificationEvent"
    test_case_id: str
    verdict: Verdict = Verdict.PARTIAL
    executed_at: datetime | None = None
    witness: str = ""
    evidence: str = ""


class ExecutionTrace(DEMElement):
    kind: Literal["ExecutionTrace"] = "ExecutionTrace"
    requirement_id: str
    test_case_id: str
    verification_event_id: str | None = None


# ---------------------------------------------------------------------------
# Implementation
# ---------------------------------------------------------------------------


class ConfigurationItem(DEMElement):
    kind: Literal["ConfigurationItem"] = "ConfigurationItem"
    ci_type: CIType = CIType.SOFTWARE
    baseline: str = ""
    revision: str = ""


# ---------------------------------------------------------------------------
# Discriminated registry
# ---------------------------------------------------------------------------


ELEMENT_TYPES: dict[str, type[DEMElement]] = {
    cls.model_fields["kind"].default: cls  # type: ignore[union-attr]
    for cls in [
        Stakeholder,
        StakeholderConcern,
        OperationalConcept,
        ProductDefinition,
        ProductionCapability,
        ProcessSegment,
        JobOrder,
        Requirement,
        SystemFunction,
        FunctionAllocation,
        ActivityModel,
        LogicalSubsystem,
        Interface,
        InterfaceControlDocument,
        SystemElement,
        StateMachineModel,
        OperationalScenario,
        InteractionModel,
        ISA88ProcedureElement,
        ISA88Recipe,
        PhysicalElement,
        DeploymentNode,
        Signal,
        SoftwareComponent,
        Artifact,
        NetworkZone,
        NetworkBoundaryControl,
        CommunicationProtocol,
        Hazard,
        RiskControl,
        SafetyFunction,
        VerificationMethod,
        TestProcedure,
        TestCase,
        AcceptanceCriteria,
        VerificationEvent,
        ExecutionTrace,
        ConfigurationItem,
    ]
}


def parse_element(data: dict[str, Any]) -> DEMElement:
    """Parse a dict (typically from YAML) into the right DEMElement subclass."""
    kind = data.get("kind")
    if kind is None:
        raise ValueError("element missing 'kind' discriminator")
    cls = ELEMENT_TYPES.get(kind)
    if cls is None:
        raise ValueError(f"unknown element kind: {kind!r}")
    return cls.model_validate(data)


__all__ = [
    "DEMElement",
    "Provenance",
    "RAMI4Coordinate",
    "StandardClause",
    "ELEMENT_TYPES",
    "parse_element",
    "GenerationMode",
    *[c.__name__ for c in ELEMENT_TYPES.values()],
]
