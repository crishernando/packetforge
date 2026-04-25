"""Gate readiness reports — Markdown + JSON."""

from __future__ import annotations

import json

from .runner import GateResult


def gate_report_md(result: GateResult) -> str:
    lines = [f"# Gate readiness report — {result.gate_id}"]
    status = "PASS" if result.passed else "FAIL"
    lines.append(f"\n**Status:** {status}\n")
    lines.append(f"**Waivers in DEM:** {result.waivers}\n")
    if result.extra_findings:
        lines.append("## Pre-flight findings\n")
        for f in result.extra_findings:
            lines.append(f"- `{f.get('code', '')}` — {f.get('message', '')}")
    if result.shacl is not None:
        lines.append("\n## SHACL shape results\n")
        lines.append("| Shape | Targets | Conforms | Failures |")
        lines.append("| --- | --- | --- | --- |")
        for s in result.shacl.shapes:
            lines.append(
                f"| `{s.shape_id}` | {s.target_count} | "
                f"{'yes' if s.conforms else 'no'} | {len(s.failures)} |"
            )
        for s in result.shacl.shapes:
            if not s.conforms:
                lines.append(f"\n### Failures for `{s.shape_id}`\n")
                for f in s.failures:
                    lines.append(f"- `{f.get('node', '')}` — {f.get('message', '')}")
    return "\n".join(lines) + "\n"


def gate_report_json(result: GateResult) -> str:
    return json.dumps(result.to_dict(), indent=2) + "\n"


__all__ = ["gate_report_md", "gate_report_json"]
