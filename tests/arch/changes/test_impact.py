"""Change-impact engine tests."""

from __future__ import annotations

from pathlib import Path

import yaml

from packetforge_arch.changes.ci_integration import emit_github_annotations, emit_issue_stub
from packetforge_arch.changes.impact import (
    ChangeRecord,
    ImpactZone,
    classify_changes,
    load_zone_rules,
)
from packetforge_arch.changes.propagation import propagate
from packetforge_arch.dem.enums import ChangeKind


def test_signal_added_is_zone_a():
    rep = classify_changes([
        ChangeRecord(element_id="SIG-1", element_kind="Signal",
                     change_kind=ChangeKind.ADDED, rationale="new tag"),
    ])
    assert rep.changes[0].zone == ImpactZone.A


def test_requirement_modified_is_zone_b():
    rep = classify_changes([
        ChangeRecord(element_id="REQ-1", element_kind="Requirement",
                     change_kind=ChangeKind.MODIFIED, rationale="text"),
    ])
    assert rep.changes[0].zone == ImpactZone.B


def test_safety_function_change_is_zone_d():
    rep = classify_changes([
        ChangeRecord(element_id="SF-1", element_kind="SafetyFunction",
                     change_kind=ChangeKind.MODIFIED, rationale="raised SIL"),
    ])
    assert rep.changes[0].zone == ImpactZone.D


def test_artifact_added_is_zone_c():
    rep = classify_changes([
        ChangeRecord(element_id="ART-1", element_kind="Artifact",
                     change_kind=ChangeKind.ADDED, rationale="new doc"),
    ])
    assert rep.changes[0].zone == ImpactZone.C


def test_zone_overrides_via_rules_yaml(tmp_path):
    rules_yaml = tmp_path / "rules.yaml"
    rules_yaml.write_text(
        yaml.safe_dump(
            {"rules": [
                {"element_type": "Signal", "change_kind": "ADDED", "zone": "B"},
            ]}
        ),
        encoding="utf-8",
    )
    rules = load_zone_rules(rules_yaml)
    rep = classify_changes(
        [ChangeRecord(element_id="SIG-1", element_kind="Signal",
                      change_kind=ChangeKind.ADDED, rationale="new")],
        rules=rules,
    )
    assert rep.changes[0].zone == ImpactZone.B


def test_propagation_artifacts_for_signal():
    rep = classify_changes([
        ChangeRecord(element_id="SIG-1", element_kind="Signal",
                     change_kind=ChangeKind.MODIFIED, rationale="x"),
    ])
    out = propagate(rep)
    assert "signal_list" in out.regenerate


def test_propagation_eco_for_safety_function():
    rep = classify_changes([
        ChangeRecord(element_id="SF-1", element_kind="SafetyFunction",
                     change_kind=ChangeKind.MODIFIED, rationale="x"),
    ])
    out = propagate(rep)
    assert "SF-1" in out.eco_required


def test_github_annotations_format():
    rep = classify_changes([
        ChangeRecord(element_id="SF-1", element_kind="SafetyFunction",
                     change_kind=ChangeKind.MODIFIED, rationale="x"),
    ])
    annot = emit_github_annotations(rep)
    assert "::warning" in annot


def test_issue_stub_for_zone_d():
    rep = classify_changes([
        ChangeRecord(element_id="SF-1", element_kind="SafetyFunction",
                     change_kind=ChangeKind.MODIFIED, rationale="x"),
    ])
    stub = emit_issue_stub(rep)
    assert "Engineering Change Order" in stub


def test_markdown_report_has_all_zones():
    rep = classify_changes([
        ChangeRecord(element_id="SIG-1", element_kind="Signal",
                     change_kind=ChangeKind.ADDED, rationale="x"),
    ])
    md = rep.to_markdown()
    for z in ("A", "B", "C", "D"):
        assert f"Zone {z}" in md
