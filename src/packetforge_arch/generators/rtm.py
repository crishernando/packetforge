"""Requirements Traceability Matrix (RTM) generator."""

from __future__ import annotations

from pathlib import Path

from ..dem.store import DEMStore
from .markdown import write_artifact


def build_rtm(dem: DEMStore) -> str:
    cases_by_req: dict[str, list[str]] = {}
    for tc in dem.by_kind("TestCase"):
        for rid in getattr(tc, "requirement_ids", []):
            cases_by_req.setdefault(rid, []).append(tc.id)

    events_by_case: dict[str, list[str]] = {}
    for ve in dem.by_kind("VerificationEvent"):
        events_by_case.setdefault(ve.test_case_id, []).append(
            f"{ve.id}({getattr(ve, 'verdict').value})"
        )

    lines = ["| Requirement | Type | Test cases | Verification events | Verdict |",
             "| --- | --- | --- | --- | --- |"]
    for req in dem.by_kind("Requirement"):
        cases = cases_by_req.get(req.id, [])
        events = sum((events_by_case.get(c, []) for c in cases), [])
        verdicts = [e.split("(")[1].rstrip(")") for e in events]
        if not verdicts:
            roll = "OPEN"
        elif "FAIL" in verdicts:
            roll = "FAIL"
        elif all(v in ("PASS", "WAIVED") for v in verdicts):
            roll = "PASS"
        else:
            roll = "PARTIAL"
        lines.append(
            f"| `{req.id}` | {getattr(req, 'requirement_type').value} | "
            f"{', '.join(f'`{c}`' for c in cases) or '—'} | "
            f"{', '.join(events) or '—'} | {roll} |"
        )
    if not dem.by_kind("Requirement"):
        lines.append("| _(no requirements)_ | | | | |")
    return "\n".join(lines)


def generate_rtm(dem: DEMStore, out_dir: Path) -> Path:
    body = "# Requirements Traceability Matrix\n\n" + build_rtm(dem) + "\n"
    return write_artifact(out_dir, "rtm.md", body)


__all__ = ["build_rtm", "generate_rtm"]
