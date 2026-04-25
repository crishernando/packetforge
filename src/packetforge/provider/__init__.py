"""AI-SDK-V3-equivalent provider semantics, re-expressed in Python.

The `Vercel AI SDK V3 <https://sdk.vercel.ai>`_ ``ProviderV3`` /
``LanguageModelV3`` contract is JS-native. This subpackage mirrors that contract
faithfully in Python so that:

* A TypeScript provider shim can map 1:1 onto our gateway without surprises.
* Python callers (tests, the execution core, the gateway translation layer)
  speak the same vocabulary of prompt parts, stream events, finish reasons, and
  usage fields that AI SDK consumers expect.

See :doc:`/trades/05-gateway-shim-vs-custom-provider` for why we chose to
publish the contract surface rather than ship a JS package.
"""

from __future__ import annotations

from packetforge.provider.errors import (
    APICallError,
    EmptyResponseBodyError,
    InvalidResponseDataError,
    NoContentGeneratedError,
    ProviderError,
    TooManyRequestsError,
    UnsupportedFunctionalityError,
)
from packetforge.provider.finish_reason import FinishReason, normalize_finish_reason
from packetforge.provider.language_model import (
    GenerateRequest,
    GenerateResult,
    LanguageModelV3,
    StreamRequest,
)
from packetforge.provider.prompt import (
    AssistantMessage,
    FilePart,
    Prompt,
    ReasoningPart,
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
    ToolCallEvent,
)
from packetforge.provider.usage import Usage

__all__ = [
    "APICallError",
    "AssistantMessage",
    "EmptyResponseBodyError",
    "ErrorEvent",
    "FilePart",
    "FinishEvent",
    "FinishReason",
    "GenerateRequest",
    "GenerateResult",
    "InvalidResponseDataError",
    "LanguageModelV3",
    "NoContentGeneratedError",
    "Prompt",
    "ProviderError",
    "ReasoningPart",
    "StreamEvent",
    "StreamRequest",
    "StreamStartEvent",
    "SystemMessage",
    "TextDeltaEvent",
    "TextPart",
    "TooManyRequestsError",
    "ToolCallDeltaEvent",
    "ToolCallEvent",
    "ToolCallPart",
    "ToolMessage",
    "ToolResultPart",
    "UnsupportedFunctionalityError",
    "Usage",
    "UserMessage",
    "normalize_finish_reason",
]
