"""Bounded refinement loop — generate → grade → enrich → retry.

LangGraph would be the canonical home for this kind of state machine, but
because LangGraph is not always available offline (and brings a heavy
dependency tree), packetforge ships an *in-house* state graph that follows
the same shape and could be swapped for ``langgraph.graph.StateGraph`` line
for line. The trade-off is documented in
:doc:`/trades/04-langgraph-vs-custom-loop` and :doc:`/adrs/ADR-0004-langgraph`.

Nodes
-----

* ``generate`` — run the adapter to produce a candidate.
* ``grade``    — run the evaluator. If passed, terminate.
* ``enrich``   — append a critique-shaped user turn to the prompt that points
                 the model at the failure.
* ``retry``    — loop back to ``generate`` until ``max_iterations`` exhausted
                 or ``min_score`` reached.

All edges are deterministic given (state, evaluator).
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from packetforge.execution.adapters.base import ExecutionAdapter
from packetforge.packet.evaluators import AcceptanceEvaluator, SchemaEvaluator
from packetforge.packet.models import TaskPacket
from packetforge.packet.validators import validate_output_against_packet
from packetforge.provider.language_model import GenerateRequest, GenerateResult
from packetforge.provider.prompt import Prompt, TextPart, UserMessage

# A minimal generic StateGraph so we don't depend on langgraph.
NodeFn = Callable[[dict[str, Any]], "tuple[str, dict[str, Any]]"]


@dataclass
class StateGraph:
    """Tiny edge-router. Each node returns ``(next_node, new_state)``."""

    nodes: dict[str, NodeFn] = field(default_factory=dict)
    start: str = "start"
    terminal: set[str] = field(default_factory=lambda: {"END"})

    def add_node(self, name: str, fn: NodeFn) -> None:
        self.nodes[name] = fn

    async def run_async(self, state: dict[str, Any]) -> dict[str, Any]:
        """Run the graph; nodes may be sync or async."""
        import inspect

        cur = self.start
        steps = 0
        max_steps = state.get("__max_steps", 100)
        while cur not in self.terminal:
            if cur not in self.nodes:
                raise RuntimeError(f"unknown node {cur!r}")
            fn = self.nodes[cur]
            ret = fn(state)
            if inspect.isawaitable(ret):
                ret = await ret
            cur, state = ret
            steps += 1
            if steps > max_steps:
                raise RuntimeError("StateGraph exceeded max steps")
        return state


class RefinementLoop:
    """Generate-grade-enrich-retry, bounded by ``refinement_policy.max_iterations``."""

    def __init__(
        self,
        adapter: ExecutionAdapter,
        evaluator: AcceptanceEvaluator | None = None,
    ) -> None:
        self.adapter = adapter
        self.evaluator = evaluator or SchemaEvaluator()

    async def run(
        self,
        packet: TaskPacket,
        *,
        base_prompt: Prompt,
        prior: Any,
    ) -> Any:
        """Refine an already-attempted packet.

        ``prior`` is the in-flight :class:`~packetforge.execution.core.ExecutionResult`
        from the executor; we mutate-and-return a copy with refinement attempts
        appended.
        """
        # local import to avoid cycle
        from packetforge.execution.core import Attempt, ExecutionResult

        state: dict[str, Any] = {
            "packet": packet,
            "prompt": base_prompt,
            "iteration": 0,
            "max_iterations": packet.refinement_policy.max_iterations,
            "min_score": packet.refinement_policy.min_score,
            "result": prior,
            "last_output": prior.last().output if prior.last() else "",
            "last_feedback": (
                prior.last().evaluation.feedback if prior.last() and prior.last().evaluation else ""
            ),
            "__max_steps": 4 * (packet.refinement_policy.max_iterations + 2),
        }

        graph = StateGraph(start="generate")

        async def generate(s: dict[str, Any]) -> tuple[str, dict[str, Any]]:
            req = GenerateRequest(
                model=getattr(self.adapter, "model_id", packet.id),
                prompt=s["prompt"],
                max_output_tokens=packet.constraints.max_output_tokens,
            )
            gen: GenerateResult = await self.adapter.doGenerate(req)
            s["last_output"] = gen.text
            s["last_finish"] = gen.finish_reason
            s["last_usage"] = gen.usage
            return "grade", s

        def grade(s: dict[str, Any]) -> tuple[str, dict[str, Any]]:
            packet_ = s["packet"]
            output = s["last_output"]
            report = validate_output_against_packet(output, packet_)
            eval_res = self.evaluator.evaluate(output, packet_)
            res: ExecutionResult = s["result"]
            res.attempts.append(
                Attempt(
                    index=len(res.attempts),
                    request_excerpt="(refinement)",
                    output=output,
                    finish_reason=str(s["last_finish"].value),
                    usage=s["last_usage"],
                    validation=report,
                    evaluation=eval_res,
                )
            )
            res.total_usage = res.total_usage.merge(s["last_usage"])
            s["last_feedback"] = eval_res.feedback
            if eval_res.passed and eval_res.score >= s["min_score"]:
                res.final_output = report.parsed
                res.final_raw = output
                res.accepted = True
                return "END", s
            return "enrich", s

        def enrich(s: dict[str, Any]) -> tuple[str, dict[str, Any]]:
            critique = (
                "The previous attempt did not satisfy the contract.\n\n"
                f"Feedback:\n{s['last_feedback']}\n\n"
                "Produce a corrected output. Same schema, same constraints. Only return the output."
            )
            current: Prompt = s["prompt"]
            new_prompt = Prompt(
                messages=[
                    *current.messages,
                    UserMessage(content=[TextPart(text=critique)]),
                ]
            )
            s["prompt"] = new_prompt
            return "retry", s

        def retry(s: dict[str, Any]) -> tuple[str, dict[str, Any]]:
            s["iteration"] += 1
            if s["iteration"] >= s["max_iterations"]:
                return "END", s
            return "generate", s

        graph.add_node("generate", generate)
        graph.add_node("grade", grade)
        graph.add_node("enrich", enrich)
        graph.add_node("retry", retry)

        await graph.run_async(state)
        return state["result"]
