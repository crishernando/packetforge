"""CLI-friendly linter wrappers around `validator.lint_path`."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Literal

from packetforge_modular_docs.validator import LintReport, lint_path


def render_text(report: LintReport) -> str:
    if report.passed:
        return f"OK — {report.files} files, 0 violations.\n"
    out = [f"FAIL — {report.files} files, {len(report.violations)} violations:"]
    for v in report.violations:
        loc = f":{v.line}" if v.line else ""
        out.append(f"  {v.rule:<7} {v.path}{loc}: {v.message}")
    return "\n".join(out) + "\n"


def render_json(report: LintReport) -> str:
    return json.dumps(report.to_dict(), indent=2, default=str) + "\n"


def render_junit(report: LintReport) -> str:
    """Emit a minimal JUnit XML so CI surfaces it."""
    cases = []
    for v in report.violations:
        cases.append(
            f'<testcase classname="{v.rule}" name="{v.path}">'
            f'<failure message="{_xml_escape(v.message)}">{_xml_escape(v.message)}</failure>'
            f"</testcase>"
        )
    if not cases:
        cases.append('<testcase classname="MOD" name="all" />')
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<testsuite name="modular-docs" tests="{max(1, len(report.violations))}" '
        f'failures="{len(report.violations)}">\n'
        + "\n".join(cases)
        + "\n</testsuite>\n"
    )


def _xml_escape(s: str) -> str:
    return (
        s.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def run(path: Path, fmt: Literal["text", "json", "junit"] = "text") -> tuple[int, str]:
    report = lint_path(Path(path))
    if fmt == "json":
        out = render_json(report)
    elif fmt == "junit":
        out = render_junit(report)
    else:
        out = render_text(report)
    code = 0 if report.passed else 1
    return code, out


__all__ = ["run", "render_text", "render_json", "render_junit"]
