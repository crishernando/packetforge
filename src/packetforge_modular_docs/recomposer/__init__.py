"""Recomposer: graph + audit + reorder for modular docs."""
from packetforge_modular_docs.recomposer.graph import build_graph, render_dot, render_mermaid
from packetforge_modular_docs.recomposer.audit import audit
from packetforge_modular_docs.recomposer.reorder import suggest_groupings

__all__ = ["build_graph", "render_dot", "render_mermaid", "audit", "suggest_groupings"]
