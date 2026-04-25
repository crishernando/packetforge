"""Gate validator tests using the aero-composite cell as fixture."""

from __future__ import annotations

from pathlib import Path

import pytest

from packetforge_arch.dem.enums import GateMilestone, Verdict
from packetforge_arch.dem.models import (
    AcceptanceCriteria,
    Requirement,
    TestCase,
    VerificationEvent,
)
from packetforge_arch.dem.store import DEMStore
from packetforge_arch.gates import GATES, get_gate
from packetforge_arch.gates.reports import gate_report_json, gate_report_md
from packetforge_arch.gates.runner import run_gate


def test_pdr_passes_on_example(example_store):
    res = run_gate("PDR", example_store)
    assert res.passed, res.shacl


def test_cdr_passes_on_example(example_store):
    res = run_gate("CDR", example_store)
    assert res.passed, res.shacl


def test_fat_passes_when_events_exist(example_store):
    res = run_gate("FAT", example_store)
    assert res.passed, res.shacl


def test_sat_passes_when_only_pass_or_waived(example_store):
    res = run_gate("SAT", example_store)
    assert res.passed, res.shacl


def test_pdr_fails_without_acceptance_criteria(tmp_path):
    store = DEMStore(tmp_path / "dem")
    store.write(Requirement(id="REQ-1", statement="The system shall foo and bar."))
    res = run_gate("PDR", store)
    assert not res.passed
    assert res.extra_findings


def test_cdr_fails_when_safety_function_levels_missing(tmp_path):
    from packetforge_arch.dem.enums import SIL
    from packetforge_arch.dem.models import SafetyFunction

    store = DEMStore(tmp_path / "dem")
    store.write(
        AcceptanceCriteria(id="AC-PDR", milestone=GateMilestone.PDR)
    )
    store.write(SafetyFunction(id="SF-1", required_sil=SIL.SIL_2))  # achieved=NONE
    res = run_gate("CDR", store)
    # SHACL-style shape failure expected.
    assert any(s.failures for s in res.shacl.shapes)


def test_fat_fails_when_no_verification_events(tmp_path):
    store = DEMStore(tmp_path / "dem")
    store.write(AcceptanceCriteria(id="AC-FAT", milestone=GateMilestone.FAT))
    store.write(
        TestCase(id="TC-1", requirement_ids=["REQ-1"], expected_outcome="ok")
    )
    res = run_gate("FAT", store)
    assert not res.passed


def test_sat_fails_with_failing_event(tmp_path):
    store = DEMStore(tmp_path / "dem")
    store.write(AcceptanceCriteria(id="AC-SAT", milestone=GateMilestone.SAT))
    store.write(TestCase(id="TC-1", requirement_ids=["REQ-1"], expected_outcome="ok"))
    store.write(
        VerificationEvent(id="VE-1", test_case_id="TC-1", verdict=Verdict.FAIL)
    )
    res = run_gate("SAT", store)
    assert not res.passed


def test_unknown_gate_raises():
    with pytest.raises(KeyError):
        get_gate("DOES_NOT_EXIST")


def test_gate_report_md_contains_status(example_store):
    res = run_gate("CDR", example_store)
    md = gate_report_md(res)
    assert "PASS" in md or "FAIL" in md


def test_gate_report_json_roundtrip(example_store):
    res = run_gate("CDR", example_store)
    js = gate_report_json(res)
    assert "gate_id" in js


def test_gate_definitions_have_shape_files():
    for g in GATES.values():
        for s in g.shapes:
            assert Path(s).exists(), s
