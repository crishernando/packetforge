"""TaskPacket models, compiler, and evaluators (real API)."""

from __future__ import annotations

import json

import pytest

from packetforge.packet.compiler import (
    CompileManifest,
    PacketCompiler,
    SectionNode,
    compile_packet,
)
from packetforge.packet.evaluators import (
    CompositeEvaluator,
    HeuristicEvaluator,
    SchemaEvaluator,
)
from packetforge.packet.models import (
    AcceptanceCriteria,
    AcceptanceCriterion,
    ConstraintSet,
    OutputContract,
    TaskPacket,
)


def _make_packet(**overrides) -> TaskPacket:
    base = dict(
        id="demo.v1",
        purpose="Echo a friendly greeting back to the user.",
        constraints=ConstraintSet(must=["greet the user"], must_not=["be rude"]),
        output_contract=OutputContract(
            format="json",
            json_schema={
                "type": "object",
                "required": ["body"],
                "properties": {"body": {"type": "string", "minLength": 1}},
                "additionalProperties": False,
            },
        ),
        acceptance_criteria=AcceptanceCriteria(
            criteria=[
                AcceptanceCriterion(
                    id="mentions-hello",
                    description="output mentions hello",
                    kind="contains",
                    expected="hello",
                )
            ],
            pass_threshold=1.0,
        ),
    )
    base.update(overrides)
    return TaskPacket(**base)


# --------------------------------------------------------------------------- #
# Models
# --------------------------------------------------------------------------- #


def test_packet_strict_extra_forbidden():
    with pytest.raises(Exception):
        TaskPacket(id="x.v1", purpose="hi", unknown_field="boom")


def test_packet_id_pattern_enforced():
    with pytest.raises(Exception):
        TaskPacket(id="BAD ID", purpose="hi")


def test_packet_yaml_roundtrip():
    p = _make_packet()
    text = p.to_yaml()
    p2 = TaskPacket.from_yaml(text)
    assert p2.id == p.id
    assert p2.purpose == p.purpose
    assert p2.constraints.must == p.constraints.must


# --------------------------------------------------------------------------- #
# Evaluators
# --------------------------------------------------------------------------- #


def test_schema_evaluator_passes_for_valid_json():
    p = _make_packet()
    out = json.dumps({"body": "hello user, greeting you politely"})
    result = SchemaEvaluator().evaluate(out, p)
    assert result.passed is True
    assert result.score == 1.0


def test_schema_evaluator_fails_for_invalid_json():
    p = _make_packet()
    result = SchemaEvaluator().evaluate("not json at all", p)
    assert result.passed is False
    assert result.score == 0.0
    assert "errors" in result.details


def test_heuristic_evaluator_rewards_must_phrases():
    p = _make_packet()
    good = "I will greet the user warmly."
    bad = "Nothing here."
    g = HeuristicEvaluator().evaluate(good, p)
    b = HeuristicEvaluator().evaluate(bad, p)
    assert g.score > b.score


def test_composite_evaluator_aggregates_with_weights():
    p = _make_packet()
    comp = CompositeEvaluator([(SchemaEvaluator(), 0.7), (HeuristicEvaluator(), 0.3)])
    out = json.dumps({"body": "hello — greet the user politely"})
    r = comp.evaluate(out, p)
    assert 0.0 <= r.score <= 1.0
    assert "schema" in r.details and "heuristic" in r.details


def test_composite_rejects_empty_children():
    with pytest.raises(ValueError):
        CompositeEvaluator([])


# --------------------------------------------------------------------------- #
# Compiler
# --------------------------------------------------------------------------- #


def test_compile_packet_simple_outline():
    outline = SectionNode(
        title="Intro",
        description="Set the stage.",
        bullets=["Why this matters"],
    )
    manifest = compile_packet(outline, doc_title="My Doc")
    assert isinstance(manifest, CompileManifest)
    assert len(manifest.packets) == 1
    pkt = manifest.packets[0]
    assert pkt.purpose.startswith("Write the `Intro`")
    assert any("Why this matters" in m for m in pkt.constraints.must)


def test_compile_packet_deterministic_ids():
    outline = SectionNode(
        title="Root",
        children=[
            SectionNode(title="A", description="alpha"),
            SectionNode(title="B", description="beta"),
        ],
    )
    m1 = compile_packet(outline, doc_title="Doc")
    m2 = compile_packet(outline, doc_title="Doc")
    ids1 = [p.id for p in m1.packets]
    ids2 = [p.id for p in m2.packets]
    assert ids1 == ids2
    # Tree references each child
    assert any(len(v) == 2 for v in m1.tree.values())


def test_packet_compiler_class_api():
    c = PacketCompiler(doc_title="Doc", evidence_sources=["specs/foo.md"])
    outline = SectionNode(title="Only", description="solo")
    m = c.compile(outline)
    assert m.packets[0].evidence_scope.sources == ["specs/foo.md"]
