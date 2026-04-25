"""Cross-element invariant tests."""

from __future__ import annotations

from packetforge_arch.dem.enums import (
    InterfaceType,
    PerformanceLevel,
    SIL,
)
from packetforge_arch.dem.models import (
    Interface,
    Requirement,
    SafetyFunction,
    TestCase,
)
from packetforge_arch.dem.store import DEMStore
from packetforge_arch.dem.validation import validate_dem


def test_unresolved_traces_to_is_error(tmp_path):
    store = DEMStore(tmp_path / "dem")
    store.write(Requirement(id="REQ-1", statement="Hello world", traces_to=["DOES-NOT-EXIST"]))
    rep = validate_dem(store)
    assert any(i.rule_id == "DEM-TRACE-001" for i in rep.errors)


def test_interface_endpoints_must_exist(tmp_path):
    store = DEMStore(tmp_path / "dem")
    store.write(
        Interface(
            id="IF-1",
            interface_type=InterfaceType.DATA,
            source_id="GHOST",
            target_id="GHOST",
        )
    )
    rep = validate_dem(store)
    assert any(i.rule_id == "DEM-IFACE-001" for i in rep.errors)


def test_safety_function_achieved_below_required_is_error(tmp_path):
    store = DEMStore(tmp_path / "dem")
    store.write(
        SafetyFunction(
            id="SF-1",
            required_sil=SIL.SIL_2,
            achieved_sil=SIL.SIL_1,
            required_pl=PerformanceLevel.PL_d,
            achieved_pl=PerformanceLevel.PL_c,
        )
    )
    rep = validate_dem(store)
    rule_ids = {i.rule_id for i in rep.errors}
    assert "DEM-SAFETY-SIL-001" in rule_ids
    assert "DEM-SAFETY-PL-001" in rule_ids


def test_requirement_without_test_case_is_warning(tmp_path):
    store = DEMStore(tmp_path / "dem")
    store.write(Requirement(id="REQ-1", statement="Some statement here", verifiable=True))
    rep = validate_dem(store)
    assert any(i.rule_id == "DEM-REQ-COVER-001" for i in rep.warnings)


def test_requirement_with_test_case_is_clean(tmp_path):
    store = DEMStore(tmp_path / "dem")
    store.write(Requirement(id="REQ-1", statement="Some statement here"))
    store.write(TestCase(id="TC-1", requirement_ids=["REQ-1"], expected_outcome="ok"))
    rep = validate_dem(store)
    assert not any(i.element_id == "REQ-1" and i.rule_id == "DEM-REQ-COVER-001"
                   for i in rep.warnings)
