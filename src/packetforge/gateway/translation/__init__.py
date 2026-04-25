"""Translation between OpenAI surfaces and the internal endpoint shape."""

from packetforge.gateway.translation._common import (
    TranslatedRequest,
    error_envelope,
    extract_limits,
    messages_to_prompt_blocks,
    tools_to_internal,
)
from packetforge.gateway.translation.chat_completions import (
    internal_stream_to_openai_chunks,
    internal_to_openai,
    openai_to_internal,
)
from packetforge.gateway.translation.responses import (
    internal_stream_to_responses_events,
    internal_to_openai_responses,
    openai_responses_to_internal,
)

__all__ = [
    "TranslatedRequest",
    "error_envelope",
    "extract_limits",
    "internal_stream_to_openai_chunks",
    "internal_stream_to_responses_events",
    "internal_to_openai",
    "internal_to_openai_responses",
    "messages_to_prompt_blocks",
    "openai_responses_to_internal",
    "openai_to_internal",
    "tools_to_internal",
]
