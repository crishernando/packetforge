"""Behavioral viewpoint — statecharts, sequences, ISA-88 phase state machines."""

from __future__ import annotations

from ..dem.models import StandardClause
from ..dem.store import DEMStore
from .base import ViewArtifact, Viewpoint


class BehavioralViewpoint(Viewpoint):
    ID = "behavioral"
    TITLE = "Behavioral"
    STAKEHOLDERS = ["Controls engineering", "Operations"]
    CONCERNS = [
        "What states does the cell move through?",
        "What are the operational scenarios?",
    ]
    STANDARD_BASIS = [
        StandardClause(standard_id="IEC-61512-1", clause="§5.4", intent="Phase state model"),
    ]
    MODEL_KINDS = ["Statechart", "Sequence diagram", "Phase state machine"]
    DEM_ELEMENTS_USED = [
        "StateMachineModel",
        "OperationalScenario",
        "InteractionModel",
        "ISA88ProcedureElement",
    ]

    def render(self, dem: DEMStore) -> ViewArtifact:
        md = [self.header_md()]
        md.append("## State machines\n")
        mermaid_blocks: list[str] = []
        for sm in dem.by_kind("StateMachineModel"):
            block = ["```mermaid", "stateDiagram-v2"]
            initial = getattr(sm, "initial_state", "")
            if initial:
                block.append(f"  [*] --> {initial}")
            for t in getattr(sm, "transitions", []):
                src = getattr(t, "source", "")
                tgt = getattr(t, "target", "")
                ev = getattr(t, "event", "")
                guard = getattr(t, "guard", "")
                lbl = ev + (f" [{guard}]" if guard else "")
                block.append(f"  {src} --> {tgt}: {lbl}".rstrip(": "))
            block.append("```")
            mermaid_blocks.append("\n".join(block))
            md.append(f"### `{sm.id}` — {sm.description}\n")
            md.append("\n".join(block))

        md.append("\n## Operational scenarios\n")
        for sc in dem.by_kind("OperationalScenario"):
            md.append(f"### `{sc.id}` — {sc.description}\n")
            md.append("**Actors:** " + ", ".join(getattr(sc, "actors", [])))
            md.append("\n**Steps:**")
            for i, step in enumerate(getattr(sc, "steps", []), 1):
                md.append(f"{i}. {step}")

        md.append("\n## Sequence diagrams\n")
        for im in dem.by_kind("InteractionModel"):
            seq = ["```mermaid", "sequenceDiagram"]
            for p in getattr(im, "participants", []):
                seq.append(f"  participant {_s(p)} as {p}")
            for sender, receiver, msg in getattr(im, "messages", []):
                seq.append(f"  {_s(sender)} ->> {_s(receiver)}: {msg}")
            seq.append("```")
            mermaid_blocks.append("\n".join(seq))
            md.append(f"### `{im.id}` — {im.description}\n")
            md.append("\n".join(seq))

        return ViewArtifact(
            viewpoint_id=self.ID,
            title=self.TITLE,
            markdown="\n".join(md),
            mermaid_blocks=mermaid_blocks,
        )


def _s(s: str) -> str:
    return s.replace("-", "_").replace(":", "_").replace(".", "_")
