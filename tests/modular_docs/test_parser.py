from pathlib import Path

import pytest

from packetforge_modular_docs.models import (
    Assembly,
    Module,
    ModuleType,
    Snippet,
    detect_type_from_attribute,
    detect_type_from_filename,
    is_module_file,
    is_assembly_file,
    is_snippet_file,
    model_basename,
)
from packetforge_modular_docs.parser import parse_text


def write(tmp_path, name, body):
    p = tmp_path / name
    p.write_text(body, encoding="utf-8")
    return p


def test_prefix_detection_concept():
    assert detect_type_from_filename(Path("con-foo.adoc")) is ModuleType.CONCEPT
    assert detect_type_from_filename(Path("con_foo.adoc")) is ModuleType.CONCEPT


def test_prefix_detection_procedure():
    assert detect_type_from_filename(Path("proc-foo.adoc")) is ModuleType.PROCEDURE


def test_prefix_detection_reference():
    assert detect_type_from_filename(Path("ref-foo.adoc")) is ModuleType.REFERENCE


def test_prefix_detection_assembly():
    assert detect_type_from_filename(Path("assembly-foo.adoc")) is ModuleType.ASSEMBLY


def test_prefix_detection_snippet():
    assert detect_type_from_filename(Path("snip-foo.adoc")) is ModuleType.SNIPPET


def test_prefix_detection_unknown():
    assert detect_type_from_filename(Path("foo.adoc")) is None


def test_attribute_detection():
    assert detect_type_from_attribute({"_mod-docs-content-type": "CONCEPT"}) is ModuleType.CONCEPT
    assert detect_type_from_attribute({"_mod-docs-content-type": "PROCEDURE"}) is ModuleType.PROCEDURE
    assert detect_type_from_attribute({}) is None


def test_is_module_assembly_snippet():
    assert is_module_file(Path("con-x.adoc"))
    assert is_assembly_file(Path("assembly-x.adoc"))
    assert is_snippet_file(Path("snip-x.adoc"))


def test_model_basename_strips_prefix():
    assert model_basename(Path("con-foo.adoc")) == "foo"
    assert model_basename(Path("proc-bar-baz.adoc")) == "bar-baz"
    assert model_basename(Path("assembly-x.adoc")) == "x"


def test_parse_concept(tmp_path):
    body = '[id="foo_{context}"]\n= Foo concept\n\nIntroduction.\n'
    p = write(tmp_path, "con-foo.adoc", body)
    n = parse_text(p, body)
    assert isinstance(n, Module)
    assert n.type is ModuleType.CONCEPT
    assert n.module_id == "foo_{context}"
    assert n.title == "Foo concept"


def test_parse_procedure_headings(tmp_path):
    body = (
        ':_mod-docs-content-type: PROCEDURE\n'
        '[id="installing-x_{context}"]\n'
        '= Installing x\n\nIntro.\n\n== Prerequisites\n\n* a\n* b\n\n'
        '== Procedure\n. step\n\n== Verification\n. v\n'
    )
    p = write(tmp_path, "proc-installing-x.adoc", body)
    n = parse_text(p, body)
    assert isinstance(n, Module)
    assert n.type is ModuleType.PROCEDURE
    headings = [h for _, h in n.headings]
    assert "Prerequisites" in headings
    assert "Procedure" in headings


def test_parse_assembly_context(tmp_path):
    body = (
        '[id="foo_{context}"]\n= Foo\n\n:context: foo\n\n'
        'include::../modules/concepts/con-x.adoc[leveloffset=+1]\n'
    )
    p = write(tmp_path, "assembly-foo.adoc", body)
    n = parse_text(p, body)
    assert isinstance(n, Assembly)
    assert n.context == "foo"
    assert n.includes == ["../modules/concepts/con-x.adoc"]


def test_parse_snippet(tmp_path):
    body = "// snippet\nReusable text fragment.\n"
    p = write(tmp_path, "snip-x.adoc", body)
    n = parse_text(p, body)
    assert isinstance(n, Snippet)


def test_attribute_detection_via_content_type(tmp_path):
    body = ':_mod-docs-content-type: CONCEPT\n[id="x_{context}"]\n= X\n\nIntro.\n'
    p = write(tmp_path, "x.adoc", body)
    n = parse_text(p, body)
    assert isinstance(n, Module)
    assert n.type is ModuleType.CONCEPT
