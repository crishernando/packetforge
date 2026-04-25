"""Direct OpenAI-compatible adapter using ``httpx``.

Connects to any endpoint that speaks OpenAI's ``/v1/chat/completions``
contract — including our own gateway. We use ``httpx`` rather than the
``openai`` SDK so:

* there is no SDK pin and no extra dependency surface
* timeouts/retries/transports are easy to inject for tests
* the adapter doubles as a *gateway client*, which we use in integration tests

Streaming is parsed from SSE ``data:`` events directly; we don't rely on
``openai``'s stream helpers.
"""

from __future__ import annotations

import json
from collections.abc import AsyncIterator
from typing import Any

import httpx

from packetforge.execution.adapters.base import ExecutionAdapter
from packetforge.provider.errors import (
    APICallError,
    EmptyResponseBodyError,
    InvalidResponseDataError,
    TooManyRequestsError,
)
from packetforge.provider.finish_reason import FinishReason, normalize_finish_reason
from packetforge.provider.language_model import (
    GenerateRequest,
    GenerateResult,
    StreamRequest,
)
from packetforge.provider.prompt import (
    AssistantMessage,
    SystemMessage,
    TextPart,
    ToolCallPart,
    ToolMessage,
    ToolResultPart,
    UserMessage,
)
from packetforge.provider.stream import (
    ErrorEvent,
    FinishEvent,
    StreamEvent,
    StreamStartEvent,
    TextDeltaEvent,
    ToolCallDeltaEvent,
)
from packetforge.provider.usage import Usage


class OpenAICompatAdapter(ExecutionAdapter):
    """Talks to any OpenAI-compatible ``/v1/chat/completions`` endpoint."""

    provider = "openai-compat"

    def __init__(
        self,
        base_url: str,
        *,
        model_id: str = "gpt-5.4-mini",
        api_key: str | None = None,
        timeout: float = 30.0,
        client: httpx.AsyncClient | None = None,
        extra_headers: dict[str, str] | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.model_id = model_id
        self.api_key = api_key
        self._owns_client = client is None
        self._client = client or httpx.AsyncClient(timeout=timeout)
        self._extra_headers = extra_headers or {}

    async def aclose(self) -> None:
        if self._owns_client:
            await self._client.aclose()

    # ---- helpers ----------------------------------------------------------

    def _headers(self) -> dict[str, str]:
        h = {"content-type": "application/json", **self._extra_headers}
        if self.api_key:
            h["authorization"] = f"Bearer {self.api_key}"
        return h

    def _build_payload(self, request: GenerateRequest, *, stream: bool) -> dict[str, Any]:
        msgs: list[dict[str, Any]] = []
        for m in request.prompt.messages:
            if isinstance(m, SystemMessage):
                msgs.append({"role": "system", "content": m.content})
            elif isinstance(m, UserMessage):
                content_parts: list[dict[str, Any]] = []
                for p in m.content:
                    if isinstance(p, TextPart):
                        content_parts.append({"type": "text", "text": p.text})
                    else:
                        content_parts.append(
                            {
                                "type": "image_url",
                                "image_url": {"url": p.data},
                            }
                        )
                # Collapse single text-part to plain string for max compatibility
                if len(content_parts) == 1 and content_parts[0]["type"] == "text":
                    msgs.append({"role": "user", "content": content_parts[0]["text"]})
                else:
                    msgs.append({"role": "user", "content": content_parts})
            elif isinstance(m, AssistantMessage):
                text_buf = []
                tool_calls = []
                for p in m.content:
                    if isinstance(p, TextPart):
                        text_buf.append(p.text)
                    elif isinstance(p, ToolCallPart):
                        tool_calls.append(
                            {
                                "id": p.tool_call_id,
                                "type": "function",
                                "function": {
                                    "name": p.tool_name,
                                    "arguments": json.dumps(p.args),
                                },
                            }
                        )
                entry: dict[str, Any] = {
                    "role": "assistant",
                    "content": "".join(text_buf) or None,
                }
                if tool_calls:
                    entry["tool_calls"] = tool_calls
                msgs.append(entry)
            elif isinstance(m, ToolMessage):
                for p in m.content:
                    assert isinstance(p, ToolResultPart)
                    msgs.append(
                        {
                            "role": "tool",
                            "tool_call_id": p.tool_call_id,
                            "name": p.tool_name,
                            "content": json.dumps(p.result)
                            if not isinstance(p.result, str)
                            else p.result,
                        }
                    )
        payload: dict[str, Any] = {
            "model": request.model or self.model_id,
            "messages": msgs,
            "stream": stream,
        }
        if request.tools:
            payload["tools"] = [
                {
                    "type": "function",
                    "function": {
                        "name": t.name,
                        "description": t.description,
                        "parameters": t.parameters,
                    },
                }
                for t in request.tools
            ]
            payload["tool_choice"] = request.tool_choice
        if request.temperature is not None:
            payload["temperature"] = request.temperature
        if request.top_p is not None:
            payload["top_p"] = request.top_p
        if request.max_output_tokens is not None:
            payload["max_tokens"] = request.max_output_tokens
        if request.stop_sequences:
            payload["stop"] = request.stop_sequences
        if request.seed is not None:
            payload["seed"] = request.seed
        if request.response_format is not None:
            payload["response_format"] = request.response_format
        return payload

    @staticmethod
    def _parse_completion(data: dict[str, Any]) -> GenerateResult:
        if "choices" not in data or not data["choices"]:
            raise InvalidResponseDataError("response has no choices", data=data)
        choice = data["choices"][0]
        msg = choice.get("message", {}) or {}
        text = msg.get("content") or ""
        tool_calls = []
        for tc in msg.get("tool_calls") or []:
            fn = tc.get("function") or {}
            args_raw = fn.get("arguments", "{}")
            try:
                args = json.loads(args_raw) if isinstance(args_raw, str) else args_raw
            except json.JSONDecodeError:
                args = {"_raw": args_raw}
            tool_calls.append(
                ToolCallPart(
                    tool_call_id=tc.get("id", ""),
                    tool_name=fn.get("name", ""),
                    args=args or {},
                )
            )
        finish = normalize_finish_reason(choice.get("finish_reason"))
        usage_dict = data.get("usage") or {}
        usage = Usage(
            input_tokens=int(usage_dict.get("prompt_tokens", 0)),
            output_tokens=int(usage_dict.get("completion_tokens", 0)),
            total_tokens=int(usage_dict.get("total_tokens", 0)) or None,
        )
        return GenerateResult(
            text=text,
            tool_calls=tool_calls,
            finish_reason=finish,
            usage=usage,
            raw_response=data,
        )

    # ---- API --------------------------------------------------------------

    async def doGenerate(self, request: GenerateRequest) -> GenerateResult:  # noqa: N802
        url = f"{self.base_url}/chat/completions"
        payload = self._build_payload(request, stream=False)
        try:
            resp = await self._client.post(url, json=payload, headers=self._headers())
        except httpx.RequestError as e:  # network-level
            raise APICallError(
                f"network error contacting {url}", url=url, cause=e, is_retryable=True
            ) from e
        if resp.status_code == 429:
            ra = resp.headers.get("retry-after")
            retry_after = float(ra) if ra and ra.replace(".", "", 1).isdigit() else None
            raise TooManyRequestsError(
                "upstream rate-limited",
                url=url,
                retry_after_seconds=retry_after,
                response_body=resp.text,
            )
        if resp.status_code >= 400:
            raise APICallError(
                f"HTTP {resp.status_code}",
                url=url,
                status_code=resp.status_code,
                response_body=resp.text,
                is_retryable=resp.status_code >= 500,
            )
        body = resp.text
        if not body:
            raise EmptyResponseBodyError("empty response body", url=url)
        try:
            data = resp.json()
        except json.JSONDecodeError as e:
            raise InvalidResponseDataError("non-JSON response", data=body) from e
        return self._parse_completion(data)

    async def _aiter_stream(self, request: StreamRequest) -> AsyncIterator[StreamEvent]:
        url = f"{self.base_url}/chat/completions"
        payload = self._build_payload(request, stream=True)
        usage = Usage()
        finish_reason: FinishReason = FinishReason.UNKNOWN

        yield StreamStartEvent()
        try:
            async with self._client.stream(
                "POST", url, json=payload, headers=self._headers()
            ) as resp:
                if resp.status_code >= 400:
                    body = (await resp.aread()).decode("utf-8", errors="replace")
                    yield ErrorEvent(
                        error_type="APICallError",
                        message=f"HTTP {resp.status_code}: {body[:300]}",
                    )
                    return
                async for raw_line in resp.aiter_lines():
                    if not raw_line:
                        continue
                    line = raw_line.strip()
                    if not line.startswith("data:"):
                        continue
                    data = line[5:].strip()
                    if data == "[DONE]":
                        break
                    try:
                        chunk = json.loads(data)
                    except json.JSONDecodeError:
                        continue
                    choices = chunk.get("choices") or []
                    if not choices:
                        # Some servers send usage-only chunks at the end
                        u = chunk.get("usage") or {}
                        if u:
                            usage = Usage(
                                input_tokens=int(u.get("prompt_tokens", 0)),
                                output_tokens=int(u.get("completion_tokens", 0)),
                                total_tokens=int(u.get("total_tokens", 0)) or None,
                            )
                        continue
                    ch = choices[0]
                    delta = ch.get("delta") or {}
                    if delta.get("content"):
                        yield TextDeltaEvent(id="t0", delta=delta["content"])
                    for tc in delta.get("tool_calls") or []:
                        fn = tc.get("function") or {}
                        yield ToolCallDeltaEvent(
                            tool_call_id=tc.get("id", "") or f"call_{tc.get('index', 0)}",
                            tool_name=fn.get("name", ""),
                            args_delta=fn.get("arguments", "") or "",
                        )
                    fr = ch.get("finish_reason")
                    if fr:
                        finish_reason = normalize_finish_reason(fr)
        except httpx.RequestError as e:
            yield ErrorEvent(error_type="APICallError", message=f"network error: {e}")
            return
        yield FinishEvent(finish_reason=finish_reason or FinishReason.STOP, usage=usage)

    def doStream(self, request: StreamRequest) -> AsyncIterator[StreamEvent]:  # noqa: N802
        return self._aiter_stream(request)
