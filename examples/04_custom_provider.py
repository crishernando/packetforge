"""Implement a custom ExecutionAdapter and run a packet through it.

Demonstrates the AI-SDK-V3-equivalent surface in Python:

- Inheriting from ``ExecutionAdapter`` (the ``LanguageModelV3`` ABC).
- Building a ``GenerateResult`` with text + ``FinishReason`` + ``Usage``.
- Producing a stream of ``StreamEvent``s for ``doStream``.

The adapter is deterministic: it returns a hardcoded JSON greeting that
satisfies the example packet's contract.

Run::

    python examples/04_custom_provider.py
"""

from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncIterator

from packetforge.execution import PacketExecutor
from packetforge.execution.adapters.base import ExecutionAdapter
from packetforge.packet import TaskPacket
from packetforge.provider.finish_reason import FinishReason
from packetforge.provider.language_model import (
    GenerateRequest,
    GenerateResult,
    StreamRequest,
)
from packetforge.provider.stream import (
    FinishEvent,
    StreamEvent,
    StreamStartEvent,
    TextDeltaEvent,
)
from packetforge.provider.usage import Usage


class HelloAdapter(ExecutionAdapter):
    """Custom adapter — returns a hardcoded JSON greeting deterministically."""

    provider = "hello"

    def __init__(self, *, model_id: str = "hello-1") -> None:
        self.model_id = model_id
        self._reply = json.dumps({"greeting": "Hello from a custom packetforge adapter!"})

    async def doGenerate(self, request: GenerateRequest) -> GenerateResult:
        # Inspect the AI-SDK-V3-equivalent prompt parts.
        last_user_text = ""
        for msg in request.prompt.messages:
            if msg.role == "user":
                for part in msg.content:
                    if getattr(part, "type", None) == "text":
                        last_user_text = part.text
        print(f"[HelloAdapter] received user text ({len(last_user_text)} chars)")

        return GenerateResult(
            text=self._reply,
            finish_reason=FinishReason.STOP,
            usage=Usage(input_tokens=10, output_tokens=12),
            warnings=[],
        )

    async def doStream(self, request: StreamRequest) -> AsyncIterator[StreamEvent]:
        async def _gen() -> AsyncIterator[StreamEvent]:
            yield StreamStartEvent(warnings=[])
            for i in range(0, len(self._reply), 8):
                yield TextDeltaEvent(id="msg-1", delta=self._reply[i : i + 8])
            yield FinishEvent(
                finish_reason=FinishReason.STOP,
                usage=Usage(input_tokens=10, output_tokens=12),
            )

        return _gen()


PACKET_YAML = """
id: hello-custom-001
purpose: Greeting via a custom adapter.
decomposition_unit: paragraph
output_contract:
  format: json
  json_schema:
    type: object
    additionalProperties: false
    required: [greeting]
    properties:
      greeting: {type: string, minLength: 5, maxLength: 200}
acceptance_criteria:
  criteria:
    - id: has-hello
      description: greeting contains 'Hello'
      kind: contains
      expected: Hello
  pass_threshold: 1.0
retry_policy:
  max_attempts: 1
"""


async def main_async() -> int:
    packet = TaskPacket.from_yaml(PACKET_YAML)
    adapter = HelloAdapter()
    executor = PacketExecutor(adapter=adapter)
    result = await executor.run(packet)

    print()
    print(f"# accepted:      {result.accepted}")
    print(f"# attempts:      {result.attempt_count}")
    last_attempt = result.last()
    print(f"# finish_reason: {last_attempt.finish_reason if last_attempt else 'n/a'}")
    print(
        f"# usage:         {result.total_usage.input_tokens} in / "
        f"{result.total_usage.output_tokens} out"
    )
    print(f"# output:        {result.final_output}")

    # Demonstrate the AI-SDK-V3-equivalent finish reasons enum
    print()
    print("# canonical FinishReasons:")
    for fr in FinishReason:
        print(f"  - {fr.value}")

    return 0 if result.accepted else 1


def main() -> int:
    return asyncio.run(main_async())


if __name__ == "__main__":
    raise SystemExit(main())
