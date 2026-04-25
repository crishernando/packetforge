"""Publishing accepted packet outputs into MkDocs-managed artifacts."""

from __future__ import annotations

from packetforge.publishing.mkdocs_writer import MkDocsWriter, write_outputs

__all__ = ["MkDocsWriter", "write_outputs"]
