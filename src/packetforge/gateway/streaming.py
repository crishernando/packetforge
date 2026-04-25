"""SSE encoder + internal-event parser.

We don't depend on ``sse-starlette`` so the project stays lean. Instead we
use a small ``StreamingResponse`` body iterator that yields properly framed
``data: ...\\n\\n`` lines with optional ``event:`` and ``id:`` fields.
"""

from __future__ import annotations

import json
from collections.abc import AsyncIterator


def sse_format(data: str | dict, *, event: str | None = None, id_: str | None = None) -> bytes:
    """Encode a single SSE message."""
    if not isinstance(data, str):
        data = json.dumps(data, separators=(",", ":"), default=str)
    lines: list[str] = []
    if id_:
        lines.append(f"id: {id_}")
    if event:
        lines.append(f"event: {event}")
    for ln in data.splitlines() or [""]:
        lines.append(f"data: {ln}")
    lines.append("")  # terminator
    lines.append("")
    return ("\n".join(lines)).encode("utf-8")


async def parse_sse_stream(
    line_iter: AsyncIterator[str],
) -> AsyncIterator[dict]:
    """Parse a peer SSE stream into ``{"event": str, "data": dict|str}`` dicts.

    Tolerant: blank lines flush an event; ``data:`` lines accumulate; any line
    that doesn't parse as JSON is yielded as a string.
    """
    cur_event: str | None = None
    cur_data: list[str] = []
    async for raw in line_iter:
        line = raw.rstrip("\r\n")
        if not line:
            if cur_data or cur_event:
                joined = "\n".join(cur_data)
                try:
                    payload: object = json.loads(joined) if joined else {}
                except json.JSONDecodeError:
                    payload = joined
                yield {"event": cur_event or "message", "data": payload}
            cur_event = None
            cur_data = []
            continue
        if line.startswith(":"):
            continue  # comment
        if line.startswith("event:"):
            cur_event = line[6:].strip()
        elif line.startswith("data:"):
            cur_data.append(line[5:].lstrip())
        else:
            # ignore id:/retry:
            pass

    # flush trailing
    if cur_data or cur_event:
        joined = "\n".join(cur_data)
        try:
            payload = json.loads(joined) if joined else {}
        except json.JSONDecodeError:
            payload = joined
        yield {"event": cur_event or "message", "data": payload}
