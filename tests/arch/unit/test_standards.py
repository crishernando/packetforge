"""Tests for the standards registry & compliance map."""

from __future__ import annotations

from packetforge_arch.dem.models import Requirement, StandardClause
from packetforge_arch.dem.store import DEMStore
from packetforge_arch.standards import REGISTRY, get_standard
from packetforge_arch.standards.checks import run_compliance_checks
from packetforge_arch.standards.compliance import build_compliance_map


def test_registry_contains_required_ids():
    must_have = [
        "INCOSE-SE-HBv4",
        "IEC-29148",
        "ISO-IEC-IEEE-42010-2022",
        "IEC-62264-1",
        "IEC-62264-2",
        "IEC-62264-3",
        "IEC-62264-4",
        "IEC-61512-1",
        "RAMI-4.0",
        "IEC-PAS-63088",
        "IEC-63278",
        "IDTA-AAS",
        "IEC-62443-3-2",
        "IEC-62443-3-3",
        "IEC-62443-2-4",
        "IEC-61508-2",
        "IEC-62061",
        "ISO-13849-1",
        "ANSI-B11",
        "ISA-18.2",
        "ISA-101",
        "AS9100D",
        "IEEE-829",
        "IEC-61131-3",
        "IEC-62890",
        "IEC-60812",
        "IEC-61511",
        "MIL-HDBK-2549",
    ]
    for sid in must_have:
        assert sid in REGISTRY, f"missing {sid}"


def test_get_standard_returns_entry():
    entry = get_standard("IEC-29148")
    assert entry is not None
    assert "Requirements" in entry.title


def test_compliance_map_groups_by_standard(tmp_path):
    store = DEMStore(tmp_path / "dem")
    store.write(
        Requirement(
            id="REQ-1",
            statement="The system shall foo.",
            standards=[StandardClause(standard_id="IEC-29148", clause="§9.5", intent="x")],
        )
    )
    cmap = build_compliance_map(store)
    assert "IEC-29148" in cmap.by_standard
    md = cmap.to_markdown()
    assert "REQ-1" in md


def test_compliance_checks_warn_on_missing_standards(tmp_path):
    store = DEMStore(tmp_path / "dem")
    store.write(Requirement(id="REQ-1", statement="The system shall foo."))
    findings = run_compliance_checks(store)
    assert any("declares no standards" in f.message for f in findings)
