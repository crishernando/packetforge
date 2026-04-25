"""Compile a 3-section outline into TaskPackets via ``compile_packet``.

Shows the deterministic outline -> packet pipeline. The same outline always
produces the same packet ids and shapes.

Run::

    python examples/03_compile_outline.py
"""

from __future__ import annotations

from packetforge.packet import compile_packet
from packetforge.packet.compiler import SectionNode


def build_outline() -> SectionNode:
    return SectionNode(
        title="packetforge in 3 sections",
        description="A short technical brief.",
        children=[
            SectionNode(
                title="What is packetforge?",
                description="Explain TaskPackets and the OpenCode-compatible gateway.",
                bullets=[
                    "deterministic units of LLM work",
                    "OpenAI-compatible /v1/chat/completions and /v1/responses",
                    "AI-SDK-V3-equivalent provider surface",
                ],
                tags=["overview"],
                min_length=300,
                max_length=1500,
            ),
            SectionNode(
                title="Why it matters",
                description="Reproducibility + auditability for LLM-authored docs.",
                bullets=[
                    "fixed-seed adapters",
                    "explicit acceptance criteria",
                    "bounded refinement loop",
                ],
                tags=["motivation"],
            ),
            SectionNode(
                title="How to try it",
                description="Quickstart commands.",
                bullets=[
                    "pip install -e .[dev]",
                    "packetforge mock serve",
                    "packetforge gateway serve",
                ],
                tags=["quickstart"],
            ),
        ],
    )


def main() -> int:
    outline = build_outline()
    manifest = compile_packet(
        outline,
        doc_title="packetforge in 3 sections",
        evidence_sources=["README.md"],
        language="en",
        default_format="markdown",
    )

    print(f"# doc_title: {manifest.doc_title}")
    print(f"# packets:   {len(manifest.packets)}")
    print(f"# tree:      {manifest.tree}")
    print()
    for pkt in manifest.packets:
        print(f"## packet {pkt.id} -- {pkt.purpose[:80]}")
        print(pkt.to_yaml())
        print("---")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
