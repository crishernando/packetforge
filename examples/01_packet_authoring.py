"""Programmatically author a TaskPacket.

Shows:
- Building a fully-typed ``TaskPacket`` with id, purpose, decomposition unit,
  evidence scope, constraints, output contract (JSON Schema), and acceptance
  criteria.
- Validating the packet via Pydantic.
- Serialising it to YAML for the on-disk packet store.

Run::

    python examples/01_packet_authoring.py
"""

from __future__ import annotations

from packetforge.packet import (
    AcceptanceCriteria,
    ConstraintSet,
    EvidenceScope,
    OutputContract,
    TaskPacket,
)
from packetforge.packet.models import AcceptanceCriterion


def build_packet() -> TaskPacket:
    return TaskPacket(
        id="hello-greeting-001",
        purpose="Generate a one-paragraph greeting that mentions packetforge.",
        decomposition_unit="paragraph",
        evidence_scope=EvidenceScope(sources=[], allow_web=False, max_tokens=2000),
        constraints=ConstraintSet(
            must=["mention 'packetforge'", "single paragraph"],
            must_not=["multiple paragraphs", "code blocks"],
            style_notes=["friendly tone"],
            max_output_tokens=200,
        ),
        output_contract=OutputContract(
            format="json",
            json_schema={
                "type": "object",
                "additionalProperties": False,
                "required": ["greeting"],
                "properties": {
                    "greeting": {
                        "type": "string",
                        "minLength": 20,
                        "maxLength": 400,
                    }
                },
            },
            examples=[{"greeting": "Hi there — welcome to packetforge!"}],
        ),
        acceptance_criteria=AcceptanceCriteria(
            criteria=[
                AcceptanceCriterion(
                    id="mentions-packetforge",
                    description="The greeting must contain the substring 'packetforge'.",
                    kind="contains",
                    expected="packetforge",
                ),
                AcceptanceCriterion(
                    id="length-bounds",
                    description="Greeting length stays between 20 and 400 chars.",
                    kind="length",
                    min_length=20,
                    max_length=400,
                ),
            ],
            pass_threshold=1.0,
        ),
        metadata={"author": "examples/01", "version": "0.1.0"},
    )


def main() -> int:
    packet = build_packet()
    # Round-trip: serialize, parse, compare
    yaml_text = packet.to_yaml()
    parsed = TaskPacket.from_yaml(yaml_text)
    assert parsed == packet, "round-trip mismatch"

    print("# packet validated and round-tripped\n")
    print(yaml_text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
