"""Unit tests for DEM Pydantic models — round-trip + invariants."""

from __future__ import annotations

import pytest
import yaml

from packetforge_arch.dem.enums import (
    InterfaceType,
    PerformanceLevel,
    PurdueLevel,
    RequirementType,
    SIL,
    SecurityLevel,
)
from packetforge_arch.dem.models import (
    Hazard,
    Interface,
    InterfaceControlDocument,
    NetworkBoundaryControl,
    NetworkZone,
    Requirement,
    SafetyFunction,
    Signal,
    StandardClause,
    StateMachineModel,
    StateTransition,
    Stakeholder,
    TestCase,
    parse_element,
)


def test_requirement_roundtrip_yaml():
    r = Requirement(
        id="REQ-001",
        statement="The system shall do X.",
        requirement_type=RequirementType.FUNCTIONAL,
        standards=[StandardClause(standard_id="IEC-29148", clause="§9.5", intent="x")],
    )
    text = yaml.safe_dump(r.model_dump(mode="json"))
    parsed = parse_element(yaml.safe_load(text))
    assert parsed.id == r.id
    assert isinstance(parsed, Requirement)
    assert parsed.requirement_type == RequirementType.FUNCTIONAL


def test_invalid_id_rejected():
    with pytest.raises(Exception):
        Requirement(id="lower-case-bad", statement="x" * 10)


def test_interface_requires_endpoints():
    with pytest.raises(Exception):
        Interface(id="IF-1", interface_type=InterfaceType.DATA)  # type: ignore[call-arg]


def test_safety_function_levels():
    sf = SafetyFunction(
        id="SF-1",
        required_sil=SIL.SIL_2,
        achieved_sil=SIL.SIL_2,
        required_pl=PerformanceLevel.PL_d,
        achieved_pl=PerformanceLevel.PL_d,
    )
    assert sf.achieved_sil.value == "SIL2"


def test_network_zone_security_level():
    z = NetworkZone(
        id="NZ-1",
        purdue_level=PurdueLevel.L2_SUPERVISE,
        security_level=SecurityLevel.SL2,
    )
    assert z.security_level == SecurityLevel.SL2


def test_state_machine_transitions():
    sm = StateMachineModel(
        id="SM-1",
        states=["A", "B"],
        initial_state="A",
        transitions=[StateTransition(source="A", target="B", event="GO")],
    )
    assert sm.transitions[0].event == "GO"


def test_parse_element_unknown_kind():
    with pytest.raises(ValueError):
        parse_element({"kind": "Bogus", "id": "X"})


def test_parse_element_missing_kind():
    with pytest.raises(ValueError):
        parse_element({"id": "X"})


def test_hazard_defaults():
    h = Hazard(id="HAZ-1", description="x")
    assert h.severity in {"S1", "S2"}


def test_signal_uns_path_optional():
    s = Signal(id="SIG-1", description="x")
    assert s.uns_path == ""


def test_test_case_links_requirements():
    tc = TestCase(id="TC-1", requirement_ids=["REQ-1"], expected_outcome="ok")
    assert "REQ-1" in tc.requirement_ids


def test_stakeholder_roundtrip():
    s = Stakeholder(id="STK-1", role="r", organization="o")
    parsed = parse_element(s.model_dump(mode="json"))
    assert parsed == s


def test_icd_links_interface():
    icd = InterfaceControlDocument(id="ICD-1", interface_id="IF-1")
    assert icd.interface_id == "IF-1"


def test_boundary_control_endpoints():
    bc = NetworkBoundaryControl(id="NBC-1", from_zone="A", to_zone="B")
    assert bc.from_zone == "A"
    assert bc.to_zone == "B"
