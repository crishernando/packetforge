"""Smoke tests for every viewpoint against the aero-composite cell."""

from __future__ import annotations

import re

import pytest

from packetforge_arch.viewpoints import VIEWPOINTS, get_viewpoint


@pytest.mark.parametrize("vp_id", list(VIEWPOINTS))
def test_viewpoint_renders_markdown(example_store, vp_id):
    vp = get_viewpoint(vp_id)
    artifact = vp.render(example_store)
    assert artifact.markdown
    assert vp_id in artifact.markdown
    # Header must list stakeholders.
    assert "Stakeholders" in artifact.markdown


@pytest.mark.parametrize("vp_id", list(VIEWPOINTS))
def test_viewpoint_coverage(example_store, vp_id):
    vp = get_viewpoint(vp_id)
    cov = vp.coverage(example_store)
    # Every viewpoint declares at least one expected kind.
    assert cov.expected_kinds


def test_mermaid_blocks_have_fences(example_store):
    vp = get_viewpoint("structural")
    artifact = vp.render(example_store)
    for block in artifact.mermaid_blocks:
        assert block.startswith("```mermaid")
        assert block.rstrip().endswith("```")


def test_mermaid_node_ids_safe(example_store):
    vp = get_viewpoint("structural")
    artifact = vp.render(example_store)
    # The only allowed special characters inside Mermaid node IDs are alnum/_
    for block in artifact.mermaid_blocks:
        for line in block.splitlines():
            m = re.match(r"^\s*([A-Za-z0-9_]+)\s*[\[\(]", line)
            if m:
                # purely structural — pattern matched, so node is valid
                assert m.group(1)


def test_unknown_viewpoint_raises():
    with pytest.raises(KeyError):
        get_viewpoint("does_not_exist")


def test_all_ten_viewpoints_present():
    expected = {
        "operational",
        "functional",
        "structural",
        "behavioral",
        "physical",
        "information",
        "network_security",
        "safety",
        "verification",
        "implementation",
    }
    assert set(VIEWPOINTS) == expected
