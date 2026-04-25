"""Per-rule positive + negative fixtures."""
from pathlib import Path

import pytest

from packetforge_modular_docs.parser import parse_text
from packetforge_modular_docs.validator import (
    LintContext,
    rule_mod001,
    rule_mod002,
    rule_mod003,
    rule_mod004,
    rule_mod005,
    rule_mod006,
    rule_mod007,
    rule_mod008,
    rule_mod009,
    rule_mod010,
    rule_mod011,
    rule_mod012,
    rule_mod013,
    rule_mod014,
    rule_mod015,
    rule_mod016,
    rule_mod017,
    rule_mod018,
    rule_mod019_corpus,
    rule_mod020,
)


CTX = LintContext(root=Path("/tmp/x"))


def make(tmp_path, name, body):
    p = tmp_path / name
    p.write_text(body, encoding="utf-8")
    return parse_text(p, body)


# --- MOD001 ---


def test_mod001_pass(tmp_path):
    n = make(tmp_path, "con-x.adoc", '[id="x"]\n= X\n\nbody.\n')
    assert rule_mod001(n, CTX) == []


def test_mod001_fail(tmp_path):
    body = "= No prefix\n\nbody."
    p = tmp_path / "no-prefix.adoc"
    p.write_text(body)
    from packetforge_modular_docs.parser import parse_text
    n = parse_text(p, body)
    assert rule_mod001(n, CTX)  # has violation


def test_mod001_attr_pass(tmp_path):
    body = ':_mod-docs-content-type: CONCEPT\n[id="x"]\n= X\n\nbody.\n'
    p = tmp_path / "no-prefix.adoc"
    p.write_text(body)
    from packetforge_modular_docs.parser import parse_text
    n = parse_text(p, body)
    assert rule_mod001(n, CTX) == []


# --- MOD002 ---


def test_mod002_pass(tmp_path):
    n = make(tmp_path, "con-foo.adoc", '[id="foo_{context}"]\n= Foo\n\nbody.\n')
    assert rule_mod002(n, CTX) == []


def test_mod002_missing(tmp_path):
    n = make(tmp_path, "con-foo.adoc", "= Foo\n\nbody.\n")
    assert rule_mod002(n, CTX)


def test_mod002_wrong_stem(tmp_path):
    n = make(tmp_path, "con-foo.adoc", '[id="bar_{context}"]\n= Foo\n\nbody.\n')
    assert rule_mod002(n, CTX)


# --- MOD003 ---


def test_mod003_pass(tmp_path):
    n = make(tmp_path, "con-x.adoc", '[id="x"]\n= Title\n\nbody.\n')
    assert rule_mod003(n, CTX) == []


def test_mod003_no_h1(tmp_path):
    n = make(tmp_path, "con-x.adoc", '[id="x"]\n\nbody.\n')
    assert rule_mod003(n, CTX)


def test_mod003_two_h1(tmp_path):
    # Inject a second H1 directly via dataclass since the parser only records
    # the first H1 (real-world AsciiDoc has at most one anyway).
    n = make(tmp_path, "con-x.adoc", '[id="x"]\n= One\n\nbody.\n')
    n.headings.append((1, "Two"))
    assert rule_mod003(n, CTX)


# --- MOD004 ---


def test_mod004_sentence_case(tmp_path):
    n = make(tmp_path, "con-x.adoc", '[id="x"]\n= Sentence case title\n\nbody.\n')
    assert rule_mod004(n, CTX) == []


def test_mod004_title_case_fail(tmp_path):
    n = make(tmp_path, "con-x.adoc", '[id="x"]\n= Title Case Of Words\n\nbody.\n')
    assert rule_mod004(n, CTX)


def test_mod004_acronym_allowed(tmp_path):
    n = make(tmp_path, "con-x.adoc", '[id="x"]\n= Using the API endpoint\n\nbody.\n')
    assert rule_mod004(n, CTX) == []


# --- MOD005 ---


def test_mod005_gerund_pass(tmp_path):
    n = make(tmp_path, "proc-x.adoc",
             ':_mod-docs-content-type: PROCEDURE\n[id="x"]\n= Installing the gateway\n\nIntro.\n'
             '== Procedure\n. step\n')
    assert rule_mod005(n, CTX) == []


def test_mod005_non_gerund_fail(tmp_path):
    n = make(tmp_path, "proc-x.adoc",
             ':_mod-docs-content-type: PROCEDURE\n[id="x"]\n= Install the gateway\n\nIntro.\n'
             '== Procedure\n. step\n')
    assert rule_mod005(n, CTX)


# --- MOD006 ---


def test_mod006_noun_pass(tmp_path):
    n = make(tmp_path, "con-x.adoc", '[id="x"]\n= Architecture overview\n\nbody.\n')
    assert rule_mod006(n, CTX) == []


def test_mod006_verb_fail(tmp_path):
    n = make(tmp_path, "con-x.adoc", '[id="x"]\n= Run the gateway\n\nbody.\n')
    assert rule_mod006(n, CTX)


# --- MOD007 ---


def test_mod007_allowed_pass(tmp_path):
    body = (':_mod-docs-content-type: PROCEDURE\n[id="x"]\n= Installing x\n\nIntro.\n\n'
            '== Prerequisites\n* a\n\n== Procedure\n. step\n\n== Verification\n. v\n')
    n = make(tmp_path, "proc-x.adoc", body)
    assert rule_mod007(n, CTX) == []


def test_mod007_bad_heading(tmp_path):
    body = (':_mod-docs-content-type: PROCEDURE\n[id="x"]\n= Installing x\n\nIntro.\n\n'
            '== Procedure\n. step\n\n== Sidebar\nstuff\n')
    n = make(tmp_path, "proc-x.adoc", body)
    assert rule_mod007(n, CTX)


# --- MOD008 ---


def test_mod008_numbered_pass(tmp_path):
    body = (':_mod-docs-content-type: PROCEDURE\n[id="x"]\n= Installing x\n\nIntro.\n\n'
            '== Procedure\n. step\n')
    n = make(tmp_path, "proc-x.adoc", body)
    assert rule_mod008(n, CTX) == []


def test_mod008_no_steps_fail(tmp_path):
    body = (':_mod-docs-content-type: PROCEDURE\n[id="x"]\n= Installing x\n\nIntro.\n\n'
            '== Procedure\nNarrative without a list.\n')
    n = make(tmp_path, "proc-x.adoc", body)
    assert rule_mod008(n, CTX)


# --- MOD009 ---


def test_mod009_pass(tmp_path):
    body = (':_mod-docs-content-type: PROCEDURE\n[id="x"]\n= Installing x\n\nIntro.\n\n'
            '== Prerequisites\n* foo\n* bar\n\n== Procedure\n. step\n')
    n = make(tmp_path, "proc-x.adoc", body)
    assert rule_mod009(n, CTX) == []


def test_mod009_mixed_imperative(tmp_path):
    body = (':_mod-docs-content-type: PROCEDURE\n[id="x"]\n= Installing x\n\nIntro.\n\n'
            '== Prerequisites\n* Install python\n* python is on PATH\n\n== Procedure\n. step\n')
    n = make(tmp_path, "proc-x.adoc", body)
    assert rule_mod009(n, CTX)


# --- MOD010 ---


def test_mod010_no_nesting(tmp_path):
    body = '[id="x"]\n= X\n\nbody.\ninclude::../snippets/snip-y.adoc[]\n'
    n = make(tmp_path, "con-x.adoc", body)
    assert rule_mod010(n, CTX) == []


def test_mod010_module_in_module(tmp_path):
    body = '[id="x"]\n= X\n\nbody.\ninclude::con-other.adoc[]\n'
    n = make(tmp_path, "con-x.adoc", body)
    assert rule_mod010(n, CTX)


# --- MOD011 ---


def test_mod011_pass(tmp_path):
    n = make(tmp_path, "snip-x.adoc", "// snippet\nbody.\n")
    assert rule_mod011(n, CTX) == []


def test_mod011_h1_in_snippet(tmp_path):
    n = make(tmp_path, "snip-x.adoc", "= Title\nbody.\n")
    assert rule_mod011(n, CTX)


# --- MOD012 ---


def test_mod012_context_before_include(tmp_path):
    body = '[id="a"]\n= A\n\n:context: x\ninclude::../modules/concepts/con-y.adoc[]\n'
    n = make(tmp_path, "assembly-a.adoc", body)
    assert rule_mod012(n, CTX) == []


def test_mod012_context_after_include(tmp_path):
    body = '[id="a"]\n= A\n\ninclude::../modules/concepts/con-y.adoc[]\n:context: x\n'
    n = make(tmp_path, "assembly-a.adoc", body)
    assert rule_mod012(n, CTX)


# --- MOD013 ---


def test_mod013_xref(tmp_path):
    n = make(tmp_path, "con-x.adoc", '[id="x"]\n= X\n\nSee xref:y[Y].\n')
    assert rule_mod013(n, CTX) == []


def test_mod013_anchor(tmp_path):
    n = make(tmp_path, "con-x.adoc", '[id="x"]\n= X\n\nSee <<y>>.\n')
    assert rule_mod013(n, CTX)


# --- MOD014 ---


def test_mod014_no_discrete(tmp_path):
    n = make(tmp_path, "con-x.adoc", '[id="x"]\n= X\n\nbody.\n')
    assert rule_mod014(n, CTX) == []


def test_mod014_with_discrete(tmp_path):
    n = make(tmp_path, "con-x.adoc", '[id="x"]\n= X\n\n[discrete]\n== Sub\n\nbody.\n')
    assert rule_mod014(n, CTX)


# --- MOD015 ---


def test_mod015_no_limitations(tmp_path):
    n = make(tmp_path, "con-x.adoc", '[id="x"]\n= X\n\nbody.\n')
    assert rule_mod015(n, CTX) == []


def test_mod015_with_limitations(tmp_path):
    n = make(tmp_path, "con-x.adoc", '[id="x"]\n= X\n\nbody.\n\n== Limitations\nfoo.\n')
    assert rule_mod015(n, CTX)


# --- MOD016 ---


def test_mod016_no_nested_assembly(tmp_path):
    body = '[id="a"]\n= A\n\n:context: x\ninclude::../modules/concepts/con-y.adoc[]\n'
    n = make(tmp_path, "assembly-a.adoc", body)
    assert rule_mod016(n, CTX) == []


def test_mod016_nested_without_parent_context(tmp_path):
    body = '[id="a"]\n= A\n\n:context: x\ninclude::assembly-b.adoc[]\n'
    n = make(tmp_path, "assembly-a.adoc", body)
    assert rule_mod016(n, CTX)


def test_mod016_nested_with_parent_context(tmp_path):
    body = ('[id="a"]\n= A\n\n:context: x\n'
            'ifdef::context[:parent-context: {context}]\n'
            'include::assembly-b.adoc[]\n'
            'ifdef::parent-context[:context: {parent-context}]\n')
    n = make(tmp_path, "assembly-a.adoc", body)
    assert rule_mod016(n, CTX) == []


# --- MOD017 ---


def test_mod017_note_ok(tmp_path):
    n = make(tmp_path, "con-x.adoc", '[id="x"]\n= X\n\nbody.\nNOTE: Hello.\n')
    assert rule_mod017(n, CTX) == []


def test_mod017_tip_disallowed(tmp_path):
    n = make(tmp_path, "con-x.adoc", '[id="x"]\n= X\n\nbody.\nTIP: Hello.\n')
    assert rule_mod017(n, CTX)


# --- MOD018 ---


def test_mod018_pass(tmp_path):
    n = make(tmp_path, "con-x.adoc", '[id="x"]\n= X\n\nClear introduction.\n')
    assert rule_mod018(n, CTX) == []


def test_mod018_forward_ref(tmp_path):
    n = make(tmp_path, "con-x.adoc", '[id="x"]\n= X\n\nAs described above this is X.\n')
    assert rule_mod018(n, CTX)


# --- MOD019 ---


def test_mod019_no_dups(tmp_path):
    a = make(tmp_path, "con-x.adoc", '[id="x_{context}"]\n= X\n\nbody.\n')
    b = make(tmp_path, "con-y.adoc", '[id="y_{context}"]\n= Y\n\nbody.\n')
    assert rule_mod019_corpus([a, b], CTX) == []


def test_mod019_duplicate(tmp_path):
    a = make(tmp_path, "con-x.adoc", '[id="dup"]\n= X\n\nbody.\n')
    b = make(tmp_path, "con-y.adoc", '[id="dup"]\n= Y\n\nbody.\n')
    assert rule_mod019_corpus([a, b], CTX)


# --- MOD020 ---


def test_mod020_module_in_modules_dir(tmp_path):
    d = tmp_path / "modules" / "concepts"
    d.mkdir(parents=True)
    n = make(d, "con-x.adoc", '[id="x"]\n= X\n\nbody.\n')
    ctx = LintContext(root=tmp_path)
    assert rule_mod020(n, ctx) == []


def test_mod020_module_outside_modules_dir(tmp_path):
    n = make(tmp_path, "con-x.adoc", '[id="x"]\n= X\n\nbody.\n')
    ctx = LintContext(root=tmp_path)
    assert rule_mod020(n, ctx)
