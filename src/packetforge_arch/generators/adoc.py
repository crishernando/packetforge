"""Optional AsciiDoc renderer (basic)."""

from __future__ import annotations


def render_adoc(title: str, sections: list[tuple[str, str]]) -> str:
    """Render a minimal AsciiDoc document.

    ``sections`` is a list of (heading, body) pairs. Bodies are passed through
    verbatim — Markdown blocks render acceptably as AsciiDoc paragraphs.
    """
    lines = [f"= {title}", ":toc:", ""]
    for heading, body in sections:
        lines.append(f"== {heading}")
        lines.append("")
        lines.append(body.rstrip())
        lines.append("")
    return "\n".join(lines)


__all__ = ["render_adoc"]
