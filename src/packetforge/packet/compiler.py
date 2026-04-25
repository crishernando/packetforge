"""Algorithmic packet compilation.

A :class:`PacketCompiler` takes a *document outline* and produces one
:class:`TaskPacket` per leaf node, plus a manifest linking them into the
target document structure. Compilation is deterministic: the same outline
always produces the same packets with the same IDs.

Today the compiler supports one outline shape — a list of sections with
subsections — because that's what drives the MkDocs publisher. Extending to
code/ADR/trade decomposition units is a matter of adding a mapper.
"""

from __future__ import annotations

import hashlib
import re
from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import Any, Literal

from packetforge.packet.models import (
    AcceptanceCriteria,
    AcceptanceCriterion,
    ConstraintSet,
    EvidenceScope,
    OutputContract,
    RefinementPolicy,
    RetryPolicy,
    TaskPacket,
)

_SLUG_RE = re.compile(r"[^a-z0-9]+")


def _slugify(s: str) -> str:
    base = _SLUG_RE.sub("-", s.lower()).strip("-")
    return base or "untitled"


@dataclass
class SectionNode:
    """One outline node. Leaves produce a packet; branches recurse."""

    title: str
    description: str = ""
    bullets: list[str] = field(default_factory=list)
    children: list[SectionNode] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    min_length: int = 200
    max_length: int = 3000

    def is_leaf(self) -> bool:
        return not self.children


@dataclass
class CompileManifest:
    """Result of compilation: ordered packets plus parent→children edges."""

    packets: list[TaskPacket]
    tree: dict[str, list[str]]  # parent packet id -> child packet ids
    doc_title: str

    def by_id(self) -> dict[str, TaskPacket]:
        return {p.id: p for p in self.packets}


class PacketCompiler:
    """Deterministic outline → :class:`TaskPacket` compiler."""

    def __init__(
        self,
        *,
        doc_title: str,
        evidence_sources: Iterable[str] = (),
        language: str = "en",
        default_format: Literal["markdown", "json", "text", "yaml"] = "markdown",
        refinement_enabled: bool = False,
    ) -> None:
        self.doc_title = doc_title
        self.evidence_sources = list(evidence_sources)
        self.language = language
        self.default_format = default_format
        self.refinement_enabled = refinement_enabled

    def compile(self, root: SectionNode) -> CompileManifest:
        packets: list[TaskPacket] = []
        tree: dict[str, list[str]] = {}
        self._compile_node(
            root, parent_id=None, path_prefix=_slugify(self.doc_title), packets=packets, tree=tree
        )
        return CompileManifest(packets=packets, tree=tree, doc_title=self.doc_title)

    # ----- internals ------------------------------------------------------

    def _compile_node(
        self,
        node: SectionNode,
        *,
        parent_id: str | None,
        path_prefix: str,
        packets: list[TaskPacket],
        tree: dict[str, list[str]],
    ) -> str:
        node_slug = _slugify(node.title)
        # Deterministic ID: short hash of full path + short slug, kept under the
        # 64-char ``TaskPacket.id`` limit. Latent bug fix: previous version
        # concatenated the full path and overflowed for nested outlines.
        h = hashlib.sha1(f"{path_prefix}/{node.title}|{node.description}".encode()).hexdigest()[:8]
        short_slug = node_slug[:32]
        packet_id = f"pf-{short_slug}-{h}"

        if node.is_leaf():
            packets.append(self._build_leaf_packet(node, packet_id))
        else:
            packets.append(self._build_branch_packet(node, packet_id))
            child_ids: list[str] = []
            for child in node.children:
                child_id = self._compile_node(
                    child,
                    parent_id=packet_id,
                    path_prefix=f"{path_prefix}.{node_slug}",
                    packets=packets,
                    tree=tree,
                )
                child_ids.append(child_id)
            tree[packet_id] = child_ids

        if parent_id is not None:
            tree.setdefault(parent_id, []).append(packet_id)
        return packet_id

    def _build_leaf_packet(self, node: SectionNode, packet_id: str) -> TaskPacket:
        must: list[str] = [f"Cover: {b}" for b in node.bullets]
        if not must:
            must.append(f"Thoroughly address: {node.title}")
        schema: dict[str, Any] = {
            "type": "object",
            "required": ["body"],
            "properties": {
                "body": {
                    "type": "string",
                    "minLength": node.min_length,
                    "maxLength": node.max_length,
                }
            },
            "additionalProperties": False,
        }
        return TaskPacket(
            id=packet_id,
            purpose=f"Write the `{node.title}` section: {node.description or node.title}",
            decomposition_unit="section",
            evidence_scope=EvidenceScope(sources=self.evidence_sources),
            constraints=ConstraintSet(
                must=must,
                must_not=["Invent statistics", "Fabricate citations"],
                language=self.language,
                max_output_tokens=max(256, node.max_length // 3),
            ),
            output_contract=OutputContract(format=self.default_format, json_schema=schema),
            acceptance_criteria=AcceptanceCriteria(
                criteria=[
                    AcceptanceCriterion(
                        id="length-min",
                        description=f"body must have at least {node.min_length} chars",
                        kind="length",
                        min_length=node.min_length,
                    ),
                    AcceptanceCriterion(
                        id="length-max",
                        description=f"body must have at most {node.max_length} chars",
                        kind="length",
                        max_length=node.max_length,
                    ),
                ],
                pass_threshold=1.0,
            ),
            retry_policy=RetryPolicy(max_attempts=3),
            refinement_policy=RefinementPolicy(enabled=self.refinement_enabled, max_iterations=2),
            metadata={"tags": node.tags, "kind": "leaf"},
        )

    def _build_branch_packet(self, node: SectionNode, packet_id: str) -> TaskPacket:
        schema: dict[str, Any] = {
            "type": "object",
            "required": ["introduction"],
            "properties": {
                "introduction": {"type": "string", "minLength": 80, "maxLength": 1200},
                "section_order": {"type": "array", "items": {"type": "string"}},
            },
            "additionalProperties": False,
        }
        return TaskPacket(
            id=packet_id,
            purpose=f"Write an introduction for `{node.title}` and propose the section order.",
            decomposition_unit="section",
            evidence_scope=EvidenceScope(sources=self.evidence_sources),
            constraints=ConstraintSet(
                must=[f"Introduce: {c.title}" for c in node.children],
                language=self.language,
            ),
            output_contract=OutputContract(format="json", json_schema=schema),
            acceptance_criteria=AcceptanceCriteria(),
            retry_policy=RetryPolicy(max_attempts=2),
            refinement_policy=RefinementPolicy(enabled=False),
            metadata={"tags": node.tags, "kind": "branch"},
        )


def compile_packet(outline: SectionNode, *, doc_title: str, **kwargs: Any) -> CompileManifest:
    """Convenience: build a :class:`PacketCompiler` and compile ``outline``."""
    return PacketCompiler(doc_title=doc_title, **kwargs).compile(outline)
