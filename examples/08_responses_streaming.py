"""Stream a /v1/responses call and print SSE events as they arrive.

Run alongside ``bash ci/scripts/run_mock.sh`` and ``bash ci/scripts/run_gateway.sh``::

    python examples/08_responses_streaming.py

You should see ``response.created``, several ``response.output_text.delta``
events, then ``response.completed``.
"""

from __future__ import annotations

import json
import sys

import httpx


def main() -> int:
    url = "http://localhost:8080/v1/responses"
    headers = {
        "Authorization": "Bearer sk-packetforge-dev",
        "Accept": "text/event-stream",
    }
    body = {
        "model": "gpt-5.4-mini",
        "input": "Stream the digits 1 through 5.",
        "stream": True,
    }
    with httpx.stream("POST", url, json=body, headers=headers, timeout=30.0) as resp:
        if resp.status_code != 200:
            print(f"!! HTTP {resp.status_code}: {resp.read().decode()}", file=sys.stderr)
            return 1
        current_event = "message"
        for line in resp.iter_lines():
            if not line:
                current_event = "message"
                continue
            if line.startswith("event:"):
                current_event = line.split(":", 1)[1].strip()
            elif line.startswith("data:"):
                payload = line.split(":", 1)[1].strip()
                try:
                    parsed = json.loads(payload)
                except json.JSONDecodeError:
                    parsed = payload
                print(f"[{current_event}] {parsed}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
