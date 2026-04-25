"""Run a TaskPacket through the execution core with a deterministic MockAdapter.

Loads ``examples/packets/hello.yaml`` and executes it. The mock adapter is
scripted to return a JSON greeting that satisfies the packet's
``output_contract`` and ``acceptance_criteria``.

Run::

    python examples/02_run_packet.py
"""

from __future__ import annotations

import asyncio
import json
from pathlib import Path

from packetforge.execution import MockAdapter, PacketExecutor
from packetforge.execution.adapters.mock import CannedResponse
from packetforge.packet import TaskPacket
from packetforge.provider.finish_reason import FinishReason

HERE = Path(__file__).resolve().parent
PACKET_PATH = HERE / "packets" / "hello.yaml"


async def main_async() -> int:
    packet = TaskPacket.from_yaml(PACKET_PATH.read_text())

    canned = CannedResponse(
        text=json.dumps(
            {"greeting": "Hi there — welcome to packetforge, the deterministic packet engine!"}
        ),
        finish_reason=FinishReason.STOP,
    )
    adapter = MockAdapter(responses=[canned], model_id="mock-greet")
    executor = PacketExecutor(adapter=adapter)

    result = await executor.run(packet)

    print(f"# packet:   {result.packet_id}")
    print(f"# attempts: {result.attempt_count}")
    print(f"# accepted: {result.accepted}")
    print(
        f"# usage:    prompt={result.total_usage.input_tokens} "
        f"completion={result.total_usage.output_tokens}"
    )
    print()
    print("# validated output:")
    print(json.dumps(result.final_output, indent=2))
    return 0 if result.accepted else 1


def main() -> int:
    return asyncio.run(main_async())


if __name__ == "__main__":
    raise SystemExit(main())
