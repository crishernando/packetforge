"""Markdown → adoc conversion tests."""
from pathlib import Path

from packetforge_modular_docs.converter.classifier import classify
from packetforge_modular_docs.converter.md_to_adoc import (
    convert_markdown_dir,
    convert_markdown_file,
    md_to_adoc_text,
)
from packetforge_modular_docs.models import ModuleType


def test_classifier_procedure():
    text = """# Install the foo

## Prerequisites
- python

## Procedure
1. Run install
2. Verify
"""
    t, _ = classify(text)
    assert t is ModuleType.PROCEDURE


def test_classifier_reference():
    text = """# Foo schema

| Field | Type |
| --- | --- |
| a | str |
| b | int |
| c | float |
"""
    t, _ = classify(text)
    assert t is ModuleType.REFERENCE


def test_classifier_concept():
    text = "# What is foo?\n\nThe foo architecture is a model that ..."
    t, _ = classify(text)
    assert t is ModuleType.CONCEPT


def test_md_to_adoc_text_headings():
    text = "# Title\n\n## Sub\n\nbody."
    out = md_to_adoc_text(text)
    assert "= Title" in out
    assert "== Sub" in out


def test_convert_dir(tmp_path):
    src = tmp_path / "in"
    src.mkdir()
    (src / "guide.md").write_text("# Run the gateway\n\n1. Step a\n2. Step b\n")
    out = tmp_path / "out"
    written = convert_markdown_dir(src, out)
    assert written
    p = written[0]
    assert p.exists()
    body = p.read_text()
    assert "_mod-docs-content-type" in body
