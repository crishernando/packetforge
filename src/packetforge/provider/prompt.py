"""Prompt model — roles and content parts.

Faithful mirror of AI SDK V3's ``LanguageModelV3Prompt``:

* Messages have one of four roles: ``system``, ``user``, ``assistant``, ``tool``.
* ``user`` and ``assistant`` messages hold a list of *content parts* that can
  mix text, files, tool calls (assistant-only) and tool results (tool-only).
* A :class:`Prompt` is an ordered list of messages; the first may be a system
  message, after which system messages are not permitted.

The Pydantic models use a discriminated union on ``type`` for parts and
``role`` for messages, so that JSON round-trips preserve exact shape.
"""

from __future__ import annotations

from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

# ---------------------------------------------------------------------------
# Content parts
# ---------------------------------------------------------------------------


class TextPart(BaseModel):
    """A plain-text span within a message."""

    model_config = ConfigDict(extra="forbid")
    type: Literal["text"] = "text"
    text: str


class FilePart(BaseModel):
    """A file attachment (image, PDF, audio, …).

    ``data`` may be a URL (``http(s)://``, ``data:``) or a raw base64 string;
    adapters decide how to inline or reference it.
    """

    model_config = ConfigDict(extra="forbid")
    type: Literal["file"] = "file"
    media_type: str = Field(..., description="IANA media type, e.g. image/png")
    data: str = Field(..., description="URL or base64-encoded payload")
    filename: str | None = None


class ReasoningPart(BaseModel):
    """An assistant-side reasoning/thinking block (AI SDK V3 supports this)."""

    model_config = ConfigDict(extra="forbid")
    type: Literal["reasoning"] = "reasoning"
    text: str


class ToolCallPart(BaseModel):
    """An assistant-issued tool invocation."""

    model_config = ConfigDict(extra="forbid")
    type: Literal["tool-call"] = "tool-call"
    tool_call_id: str
    tool_name: str
    args: dict[str, Any] = Field(default_factory=dict)


class ToolResultPart(BaseModel):
    """The tool's reply, referenced back by ``tool_call_id``."""

    model_config = ConfigDict(extra="forbid")
    type: Literal["tool-result"] = "tool-result"
    tool_call_id: str
    tool_name: str
    result: Any = None
    is_error: bool = False


UserContentPart = Annotated[TextPart | FilePart, Field(discriminator="type")]
AssistantContentPart = Annotated[
    TextPart | FilePart | ReasoningPart | ToolCallPart,
    Field(discriminator="type"),
]
ToolContentPart = Annotated[ToolResultPart, Field(discriminator="type")]


# ---------------------------------------------------------------------------
# Messages
# ---------------------------------------------------------------------------


class SystemMessage(BaseModel):
    model_config = ConfigDict(extra="forbid")
    role: Literal["system"] = "system"
    content: str


class UserMessage(BaseModel):
    model_config = ConfigDict(extra="forbid")
    role: Literal["user"] = "user"
    content: list[UserContentPart]

    @model_validator(mode="after")
    def _non_empty(self) -> UserMessage:
        if not self.content:
            raise ValueError("UserMessage.content must be non-empty")
        return self


class AssistantMessage(BaseModel):
    model_config = ConfigDict(extra="forbid")
    role: Literal["assistant"] = "assistant"
    content: list[AssistantContentPart]


class ToolMessage(BaseModel):
    model_config = ConfigDict(extra="forbid")
    role: Literal["tool"] = "tool"
    content: list[ToolContentPart]


Message = Annotated[
    SystemMessage | UserMessage | AssistantMessage | ToolMessage,
    Field(discriminator="role"),
]


class Prompt(BaseModel):
    """Ordered list of messages forming a single generation request."""

    model_config = ConfigDict(extra="forbid")
    messages: list[Message]

    @model_validator(mode="after")
    def _validate_order(self) -> Prompt:
        if not self.messages:
            raise ValueError("Prompt.messages must be non-empty")
        # system messages may only appear at the head, consecutively
        seen_non_system = False
        for m in self.messages:
            if m.role == "system":
                if seen_non_system:
                    raise ValueError("system messages must precede all others")
            else:
                seen_non_system = True
        return self

    # -- Convenience constructors --------------------------------------------------

    @classmethod
    def from_openai_messages(cls, messages: list[dict[str, Any]]) -> Prompt:
        """Parse an OpenAI ``chat.completions`` ``messages`` array into a Prompt.

        Text-only content and string content are both accepted; tool calls and
        tool results are preserved.
        """
        parsed: list[Message] = []
        for raw in messages:
            role = raw.get("role")
            content = raw.get("content")
            if role == "system":
                parsed.append(SystemMessage(content=str(content or "")))
            elif role == "user":
                parts = _coerce_content_parts(content, allow_files=True)
                parsed.append(UserMessage(content=parts))  # type: ignore[arg-type]
            elif role == "assistant":
                parts = _coerce_content_parts(content, allow_files=False)
                tool_calls = raw.get("tool_calls") or []
                for tc in tool_calls:
                    fn = tc.get("function", {})
                    import json as _json

                    args_raw = fn.get("arguments", "{}")
                    try:
                        args = _json.loads(args_raw) if isinstance(args_raw, str) else args_raw
                    except _json.JSONDecodeError:
                        args = {"_raw": args_raw}
                    parts.append(
                        ToolCallPart(
                            tool_call_id=tc.get("id", ""),
                            tool_name=fn.get("name", ""),
                            args=args or {},
                        )
                    )
                parsed.append(AssistantMessage(content=parts))  # type: ignore[arg-type]
            elif role == "tool":
                tool_call_id = raw.get("tool_call_id", "")
                parsed.append(
                    ToolMessage(
                        content=[
                            ToolResultPart(
                                tool_call_id=tool_call_id,
                                tool_name=raw.get("name", ""),
                                result=content,
                            )
                        ]
                    )
                )
            else:
                raise ValueError(f"unknown OpenAI role: {role!r}")
        return cls(messages=parsed)


def _coerce_content_parts(content: Any, *, allow_files: bool) -> list[Any]:
    """Turn an OpenAI-style content field into a list of parts."""
    if content is None:
        return [TextPart(text="")]
    if isinstance(content, str):
        return [TextPart(text=content)]
    if isinstance(content, list):
        out: list[Any] = []
        for item in content:
            if isinstance(item, dict):
                kind = item.get("type")
                if kind in ("text", None):
                    out.append(TextPart(text=item.get("text", "")))
                elif kind == "image_url" and allow_files:
                    url = item.get("image_url", {}).get("url", "")
                    out.append(FilePart(media_type="image/*", data=url))
                elif kind == "input_audio" and allow_files:
                    audio = item.get("input_audio", {})
                    out.append(
                        FilePart(
                            media_type=f"audio/{audio.get('format', 'wav')}",
                            data=audio.get("data", ""),
                        )
                    )
                else:
                    out.append(TextPart(text=str(item)))
            else:
                out.append(TextPart(text=str(item)))
        if not out:
            out.append(TextPart(text=""))
        return out
    return [TextPart(text=str(content))]
