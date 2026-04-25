"""Generator output smoke tests."""

from __future__ import annotations

import json
from pathlib import Path

from packetforge_arch.generators.aas import generate_aas_submodels
from packetforge_arch.generators.add import generate_add
from packetforge_arch.generators.adoc import render_adoc
from packetforge_arch.generators.hazard_log import generate_hazard_log
from packetforge_arch.generators.icd import generate_icds
from packetforge_arch.generators.markdown import update_fenced_section
from packetforge_arch.generators.n_squared import build_n_squared, generate_n_squared
from packetforge_arch.generators.rtm import build_rtm, generate_rtm
from packetforge_arch.generators.signal_list import generate_signal_list
from packetforge_arch.generators.srs import generate_srs
from packetforge_arch.generators.statecharts import generate_statecharts
from packetforge_arch.generators.zone_conduit import (
    build_sl_matrix,
    build_zone_conduit_diagram,
    generate_zone_conduit,
)


def test_add_creates_file_with_dem_fences(example_store, tmp_path):
    out = generate_add(example_store, tmp_path, phase=2)
    assert out.exists()
    content = out.read_text(encoding="utf-8")
    assert "<!-- DEM:BEGIN viewpoint-index -->" in content
    assert "<!-- DEM:END viewpoint-index -->" in content


def test_add_regenerate_preserves_human_text(example_store, tmp_path):
    out = generate_add(example_store, tmp_path, phase=2)
    text = out.read_text(encoding="utf-8")
    text = text.replace("# Architecture Definition Document",
                        "# Architecture Definition Document\n\nHand-edited intro.")
    out.write_text(text, encoding="utf-8")
    generate_add(example_store, tmp_path, phase=3)
    after = out.read_text(encoding="utf-8")
    assert "Hand-edited intro." in after
    assert "Phase 3 viewpoint index" in after


def test_srs_generated(example_store, tmp_path):
    out = generate_srs(example_store, tmp_path)
    assert out.exists()
    text = out.read_text(encoding="utf-8")
    assert "REQ-FUN-001" in text


def test_rtm_includes_pass_verdicts(example_store, tmp_path):
    out = generate_rtm(example_store, tmp_path)
    body = out.read_text(encoding="utf-8")
    assert "PASS" in body


def test_n_squared_table(example_store):
    table = build_n_squared(example_store)
    # at least one row showing an interface origin
    assert "PHY-ROBOT-01" in table or "DN-PLC-CONTROL" in table


def test_signal_list_md_and_json(example_store, tmp_path):
    md, js = generate_signal_list(example_store, tmp_path)
    assert md.exists()
    payload = json.loads(js.read_text(encoding="utf-8"))
    assert any(s["id"] == "SIG-ESTOP" for s in payload)


def test_aas_one_per_physical_element(example_store, tmp_path):
    files = generate_aas_submodels(example_store, tmp_path)
    assert len(files) == 5
    for f in files:
        data = json.loads(f.read_text(encoding="utf-8"))
        assert data["modelType"] == "Submodel"
        assert data["id"].startswith("urn:packetforge:aas:")


def test_hazard_log_has_safety_functions(example_store, tmp_path):
    md, js = generate_hazard_log(example_store, tmp_path)
    assert "SF-ESTOP" in md.read_text(encoding="utf-8")
    payload = json.loads(js.read_text(encoding="utf-8"))
    assert payload["safety_functions"]


def test_zone_conduit_has_mermaid(example_store, tmp_path):
    md, js = generate_zone_conduit(example_store, tmp_path)
    text = md.read_text(encoding="utf-8")
    assert "```mermaid" in text
    payload = json.loads(js.read_text(encoding="utf-8"))
    assert payload["zones"]


def test_sl_matrix_renders(example_store):
    matrix = build_sl_matrix(example_store)
    assert "FR1" in matrix


def test_zone_diagram_includes_subgraph(example_store):
    out = build_zone_conduit_diagram(example_store)
    assert "subgraph" in out


def test_statecharts_emits_xstate_and_md(example_store, tmp_path):
    files = generate_statecharts(example_store, tmp_path)
    json_files = [f for f in files if f.suffix == ".json"]
    md_files = [f for f in files if f.suffix == ".md"]
    assert len(json_files) == 2 and len(md_files) == 2
    payload = json.loads(json_files[0].read_text(encoding="utf-8"))
    assert "states" in payload


def test_icd_one_per_interface(example_store, tmp_path):
    files = generate_icds(example_store, tmp_path)
    assert len(files) == 15


def test_n_squared_file_written(example_store, tmp_path):
    f = generate_n_squared(example_store, tmp_path)
    assert f.exists()


def test_adoc_renders_sections():
    out = render_adoc("X", [("Intro", "Hello"), ("Design", "World")])
    assert out.startswith("= X")
    assert "== Intro" in out
    assert "Hello" in out


def test_update_fenced_section_appends_when_missing():
    base = "# Hello\n\nLorem ipsum.\n"
    out = update_fenced_section(base, "x", "Body content here")
    assert "<!-- DEM:BEGIN x -->" in out
    assert "Body content here" in out


def test_update_fenced_section_replaces_existing():
    base = (
        "# Hello\n\n<!-- DEM:BEGIN x -->\nold body\n<!-- DEM:END x -->\nFooter.\n"
    )
    out = update_fenced_section(base, "x", "new body")
    assert "new body" in out
    assert "old body" not in out
    assert "Footer." in out
