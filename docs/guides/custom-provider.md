# Implementing a custom provider

A custom adapter is a class that implements
`packetforge.execution.adapters.base.ExecutionAdapter` — the Python equivalent
of the AI-SDK-V3 `LanguageModelV3` contract.

## Minimum viable adapter

```python
from packetforge.execution.adapters.base import ExecutionAdapter
from packetforge.provider.prompt import Prompt
from packetforge.provider.finish_reason import FinishReason
from packetforge.provider.usage import Usage


class HelloAdapter(ExecutionAdapter):
    """Always returns the same hardcoded reply — a useful test double."""

    name = "hello"

    def generate(self, prompt: Prompt, **kwargs):
        text = f"hello, you said: {prompt.parts[-1].text[:80]}"
        return {
            "text": text,
            "finish_reason": FinishReason.STOP,
            "usage": Usage(prompt_tokens=10, completion_tokens=5, total_tokens=15),
        }
```

Register and use it:

```python
from packetforge.execution.core import ExecutionCore
core = ExecutionCore(adapter=HelloAdapter())
core.run(packet)
```

## AI-SDK-V3-equivalent contract

The Python provider surface mirrors the TypeScript shape:

| Python (`packetforge.provider`)        | TypeScript (`@ai-sdk/provider` v3)        |
|----------------------------------------|-------------------------------------------|
| `Prompt`, `PromptPart`                 | `LanguageModelV3Prompt`, `…Part`          |
| `FinishReason` (enum)                  | `LanguageModelV3FinishReason`             |
| `Usage`                                | `LanguageModelV3Usage`                    |
| `StreamChunk` (union)                  | `LanguageModelV3StreamPart`               |
| `ProviderError`                        | `APICallError` / `InvalidPromptError`     |

## Streaming

For streaming, implement `stream(prompt, **kwargs)` returning an iterator of
`StreamChunk`s:

```python
from packetforge.provider.stream import StreamChunk

def stream(self, prompt, **kwargs):
    yield StreamChunk(type="text-delta", text="hello, ")
    yield StreamChunk(type="text-delta", text="world")
    yield StreamChunk(type="finish", finish_reason=FinishReason.STOP, usage=Usage(...))
```

The execution core stitches these chunks back into a single response and
forwards them as SSE frames if the gateway is in front.

## Where to register

For a third-party adapter, expose it via an entry point:

```toml
[project.entry-points."packetforge.adapters"]
hello = "myproject.adapter:HelloAdapter"
```

Or just import and instantiate it explicitly — entry-point discovery is
optional.

See `examples/04_custom_provider.py` for a runnable end-to-end example.
