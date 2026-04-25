"""Tiny canned-response engine.

Responses are chosen by *trigger phrase* substrings inside the user-most
prompt block. This is enough to drive deterministic end-to-end tests for
all 7 regression behaviors.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any


@dataclass
class CannedReply:
    """A scripted internal-endpoint reply."""

    completion: str = ""
    tool_invocations: list[dict[str, Any]] = field(default_factory=list)
    stop_signal: str = "complete"
    token_counts: dict[str, int] = field(
        default_factory=lambda: {"prompt": 12, "completion": 24, "reasoning": 0}
    )
    chunk_size: int = 8

    def to_internal_json(self) -> dict[str, Any]:
        return {
            "completion": self.completion,
            "tool_invocations": list(self.tool_invocations),
            "stop_signal": self.stop_signal,
            "token_counts": dict(self.token_counts),
        }


@dataclass
class _Rule:
    triggers: tuple[str, ...]
    builder: Callable[[dict[str, Any]], CannedReply]


def _get_user_text(payload: dict[str, Any]) -> str:
    blocks = payload.get("prompt_blocks") or []
    last_user = ""
    for b in blocks:
        if b.get("role") == "user":
            last_user = b.get("text", "")
    return last_user


class CannedResponder:
    """Pick a :class:`CannedReply` based on the request payload."""

    def __init__(self) -> None:
        self._rules: list[_Rule] = []
        self._fallback: Callable[[dict[str, Any]], CannedReply] = self._default_fallback

    def register(self, *triggers: str, builder: Callable[[dict[str, Any]], CannedReply]) -> None:
        self._rules.append(_Rule(triggers=triggers, builder=builder))

    def respond(self, payload: dict[str, Any]) -> CannedReply:
        text = _get_user_text(payload).lower()
        for rule in self._rules:
            if any(t in text for t in rule.triggers):
                return rule.builder(payload)
        return self._fallback(payload)

    @staticmethod
    def _default_fallback(payload: dict[str, Any]) -> CannedReply:
        text = _get_user_text(payload) or "(no input)"
        echo = f"echo: {text[:200]}"
        return CannedReply(completion=echo)


def default_responder() -> CannedResponder:
    """Built-in responder covering the seven regression behaviors."""
    r = CannedResponder()

    # 1) "explain diff" — produce a markdown summary
    def _explain_diff(payload: dict[str, Any]) -> CannedReply:
        return CannedReply(
            completion=(
                "## Diff Summary\n\n"
                "- Added function `foo()` in `src/module.py`\n"
                "- Removed dead branch in `src/utils.py`\n"
                "- No public-API changes.\n"
            ),
            stop_signal="complete",
        )

    r.register("explain diff", "summarize diff", builder=_explain_diff)

    # 2) "propose patch" — return a unified diff
    def _propose_patch(payload: dict[str, Any]) -> CannedReply:
        return CannedReply(
            completion=(
                "```diff\n"
                "--- a/src/module.py\n"
                "+++ b/src/module.py\n"
                "@@ -1,3 +1,4 @@\n"
                " def foo():\n"
                "+    return 42\n"
                "     pass\n"
                "```\n"
            )
        )

    r.register("propose patch", "write a patch", builder=_propose_patch)

    # 3) "tool call" — invoke a tool
    def _tool_call(payload: dict[str, Any]) -> CannedReply:
        return CannedReply(
            completion="",
            tool_invocations=[
                {
                    "id": "call_search_001",
                    "name": "search",
                    "arguments_json": json.dumps({"q": "packetforge"}),
                }
            ],
            stop_signal="tool_use",
        )

    r.register("call the tool", "use the tool", "tool call", builder=_tool_call)

    # 4) "recover" — second-turn after tool result, produce final answer
    def _recover(payload: dict[str, Any]) -> CannedReply:
        return CannedReply(
            completion="Here is what the tool returned, summarized. Recovered from tool call.",
            stop_signal="complete",
        )

    r.register("recover", "after the tool", builder=_recover)

    # 5) "summarize"
    def _summarize(payload: dict[str, Any]) -> CannedReply:
        text = _get_user_text(payload)
        first = text.strip().splitlines()[0] if text.strip() else "(empty)"
        return CannedReply(
            completion=f"Summary: {first[:120]}",
            stop_signal="complete",
        )

    r.register("summarize", "summary of", builder=_summarize)

    # 6) "structured json" — return a JSON object
    def _structured(payload: dict[str, Any]) -> CannedReply:
        return CannedReply(
            completion=json.dumps(
                {"name": "packetforge", "version": "0.1.0", "ok": True},
                separators=(",", ":"),
            ),
            stop_signal="complete",
        )

    r.register("structured json", "as json", "respond with json", builder=_structured)

    # 7) "stop after tool" — emit one tool call then stop, no further text
    def _stop_after_tool(payload: dict[str, Any]) -> CannedReply:
        return CannedReply(
            completion="",
            tool_invocations=[
                {
                    "id": "call_lookup_001",
                    "name": "lookup",
                    "arguments_json": json.dumps({"key": "x"}),
                }
            ],
            stop_signal="tool_use",
        )

    r.register("stop after tool", builder=_stop_after_tool)

    return r
