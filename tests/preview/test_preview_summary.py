"""Tests for ci/scripts/lib/preview_summary.py."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ci" / "scripts" / "lib"))

import preview_summary  # noqa: E402


def test_build_comment_all_success():
    body = preview_summary.build_comment({
        "lint": "success", "unit": "success", "modular": "success",
        "opencode": "success", "install": "success", "docs": "success",
        "preview_url": "https://example.com/preview/pr-7/",
        "coverage": "87%", "mod_violations": "0",
    })
    assert preview_summary.STICKY_MARKER in body
    assert "✅" in body
    assert "Coverage: 87%" in body
    assert "MOD rule violations: 0" in body
    assert "https://example.com/preview/pr-7/" in body


def test_build_comment_with_failure():
    body = preview_summary.build_comment({
        "lint": "failure", "unit": "success", "modular": "success",
    })
    assert "❌" in body
    assert "✅" in body


def test_preview_pages_path_basic():
    assert preview_summary.preview_pages_path(7) == "/preview/pr-7/"


def test_preview_pages_path_custom_prefix():
    assert preview_summary.preview_pages_path(123, prefix="staging") == "/staging/pr-123/"


def test_preview_pages_path_rejects_zero():
    with pytest.raises(ValueError):
        preview_summary.preview_pages_path(0)


def test_preview_pages_path_rejects_negative():
    with pytest.raises(ValueError):
        preview_summary.preview_pages_path(-1)


def test_sticky_marker_constant():
    assert preview_summary.STICKY_MARKER.startswith("<!--")
    assert preview_summary.STICKY_MARKER.endswith("-->")


def test_icon_unknown_status():
    body = preview_summary.build_comment({"lint": "weird"})
    # unknown status maps to neutral icon
    assert "⚪" in body
