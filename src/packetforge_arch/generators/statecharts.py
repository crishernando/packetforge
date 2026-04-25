"""Statechart generator: XState-shaped JSON + Mermaid stateDiagram."""

from __future__ import annotations

import json
from pathlib import Path

from ..dem.store import DEMStore


def _xstate(sm) -> dict:
    states: dict[str, dict] = {s: {"on": {}} for s in getattr(sm, "states", [])}
    for t in getattr(sm, "transitions", []):
        src = states.setdefault(t.source, {"on": {}})
        on = src.setdefault("on", {})
        entry = {"target": t.target}
        if t.guard:
            entry["cond"] = t.guard
        if t.action:
            entry["actions"] = [t.action]
        on.setdefault(t.event or "EVENT", []).append(entry)
    return {
        "id": sm.id,
        "initial": getattr(sm, "initial_state", "") or (sm.states[0] if sm.states else ""),
        "states": states,
    }


def _mermaid(sm) -> str:
    out = ["```mermaid", "stateDiagram-v2"]
    initial = getattr(sm, "initial_state", "")
    if initial:
        out.append(f"  [*] --> {initial}")
    for t in getattr(sm, "transitions", []):
        label = t.event + (f" [{t.guard}]" if t.guard else "")
        out.append(f"  {t.source} --> {t.target}: {label}".rstrip(": "))
    out.append("```")
    return "\n".join(out)


def generate_statecharts(dem: DEMStore, out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for sm in dem.by_kind("StateMachineModel"):
        json_target = out_dir / f"statechart-{sm.id}.json"
        json_target.write_text(json.dumps(_xstate(sm), indent=2) + "\n", encoding="utf-8")
        md_target = out_dir / f"statechart-{sm.id}.md"
        md_target.write_text(
            f"# State machine `{sm.id}`\n\n{sm.description}\n\n{_mermaid(sm)}\n",
            encoding="utf-8",
        )
        written.extend([json_target, md_target])
    return written


__all__ = ["generate_statecharts"]
