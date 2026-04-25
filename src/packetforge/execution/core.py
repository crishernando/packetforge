"""Bounded semantic transformation: run a TaskPacket against an adapter.

The :class:`PacketExecutor` is the deterministic engine that:

1. Renders the packet into a (system, user) prompt via :mod:`packetforge.packet.templates`.
2. Builds a :class:`~packetforge.provider.GenerateRequest`.
3. Calls the adapter's ``doGenerate``.
4. Validates the result with :func:`~packetforge.packet.validators.validate_output_against_packet`.
5. On schema or transient failure, retries up to ``packet.retry_policy.max_attempts``.
6. If ``packet.refinement_policy.enabled``, hands off to
   :class:`~packetforge.execution.refinement.RefinementLoop` after a successful
   parse-but-low-score case.
7. Returns an :class:`ExecutionResult` carrying every attempt for full
   provenance.

The executor is *bounded*: total LLM calls per packet ≤
``retry_policy.max_attempts + refinement_policy.max_iterations``.
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from typing import Any

from packetforge.execution.adapters.base import ExecutionAdapter
from packetforge.packet.evaluators import (
    AcceptanceEvaluator,
    EvaluationResult,
    SchemaEvaluator,
)
from packetforge.packet.models import TaskPacket
from packetforge.packet.templates import render_packet_prompt
from packetforge.packet.validators import (
    PacketValidationReport,
    validate_output_against_packet,
)
from packetforge.provider.errors import APICallError, ProviderError
from packetforge.provider.language_model import GenerateRequest, GenerateResult
from packetforge.provider.prompt import (
    Prompt,
    SystemMessage,
    TextPart,
    UserMessage,
)
from packetforge.provider.usage import Usage


@dataclass
class Attempt:
    """One generation attempt, win or lose."""

    index: int
    request_excerpt: str  # first 400 chars of the user message, for diag
    output: str
    finish_reason: str
    usage: Usage
    validation: PacketValidationReport
    evaluation: EvaluationResult | None = None
    error: str | None = None


@dataclass
class ExecutionResult:
    """Aggregate result after all attempts/refinements."""

    packet_id: str
    attempts: list[Attempt] = field(default_factory=list)
    final_output: Any | None = None
    final_raw: str | None = None
    accepted: bool = False
    total_usage: Usage = field(default_factory=Usage)

    @property
    def attempt_count(self) -> int:
        return len(self.attempts)

    def last(self) -> Attempt | None:
        return self.attempts[-1] if self.attempts else None


class PacketExecutor:
    """Run a packet against an adapter."""

    def __init__(
        self,
        adapter: ExecutionAdapter,
        *,
        evaluator: AcceptanceEvaluator | None = None,
        clock: callable = asyncio.sleep,  # injected for tests
    ) -> None:
        self.adapter = adapter
        self.evaluator = evaluator or SchemaEvaluator()
        self._sleep = clock

    async def run(
        self,
        packet: TaskPacket,
        *,
        extra_context: str | None = None,
        request_overrides: dict[str, Any] | None = None,
    ) -> ExecutionResult:
        """Execute ``packet`` end-to-end and return :class:`ExecutionResult`."""
        result = ExecutionResult(packet_id=packet.id)
        rendered = render_packet_prompt(packet, extra_context=extra_context)
        prompt = Prompt(
            messages=[
                SystemMessage(content=rendered.system),
                UserMessage(content=[TextPart(text=rendered.user)]),
            ]
        )

        max_attempts = packet.retry_policy.max_attempts
        backoff = packet.retry_policy.initial_backoff_seconds

        for i in range(max_attempts):
            req = self._build_request(packet, prompt, overrides=request_overrides)
            try:
                gen: GenerateResult = await self.adapter.doGenerate(req)
                attempt = self._record_attempt(i, prompt, gen, packet, result)
                result.total_usage = result.total_usage.merge(gen.usage)
                if attempt.validation.is_valid and attempt.evaluation and attempt.evaluation.passed:
                    result.final_output = attempt.validation.parsed
                    result.final_raw = gen.text
                    result.accepted = True
                    break
                # Decide whether to retry
                if (
                    not packet.retry_policy.retry_on_schema_failure
                    and not attempt.validation.is_valid
                ):
                    break
                if not packet.retry_policy.retry_on_acceptance_failure and (
                    attempt.validation.is_valid
                    and attempt.evaluation
                    and not attempt.evaluation.passed
                ):
                    # validators ok but acceptance criteria fail: stop unless allowed
                    result.final_output = attempt.validation.parsed
                    result.final_raw = gen.text
                    break
            except (APICallError, ProviderError) as e:
                result.attempts.append(
                    Attempt(
                        index=i,
                        request_excerpt=rendered.user[:400],
                        output="",
                        finish_reason="error",
                        usage=Usage(),
                        validation=PacketValidationReport(False, None, []),
                        error=str(e),
                    )
                )
                if not getattr(e, "is_retryable", False):
                    break
            # Backoff before next attempt
            if i + 1 < max_attempts:
                await self._sleep(backoff)
                backoff *= packet.retry_policy.backoff_multiplier

        # Optional refinement loop: only kicks in if not accepted but at least one parsed result
        if (
            not result.accepted
            and packet.refinement_policy.enabled
            and result.last() is not None
            and result.last().validation.parsed is not None  # type: ignore[union-attr]
        ):
            from packetforge.execution.refinement import RefinementLoop

            loop = RefinementLoop(adapter=self.adapter, evaluator=self.evaluator)
            refined = await loop.run(packet, base_prompt=prompt, prior=result)
            result = refined

        return result

    # ----- helpers ----------------------------------------------------------

    def _build_request(
        self,
        packet: TaskPacket,
        prompt: Prompt,
        *,
        overrides: dict[str, Any] | None = None,
    ) -> GenerateRequest:
        kwargs: dict[str, Any] = {
            "model": getattr(self.adapter, "model_id", "default"),
            "prompt": prompt,
            "max_output_tokens": packet.constraints.max_output_tokens,
        }
        if overrides:
            kwargs.update(overrides)
        return GenerateRequest(**kwargs)

    def _record_attempt(
        self,
        i: int,
        prompt: Prompt,
        gen: GenerateResult,
        packet: TaskPacket,
        result: ExecutionResult,
    ) -> Attempt:
        report = validate_output_against_packet(gen.text, packet)
        eval_res = self.evaluator.evaluate(gen.text, packet)
        attempt = Attempt(
            index=i,
            request_excerpt=str(prompt.messages[-1].content[0].text)[:400],  # type: ignore[union-attr]
            output=gen.text,
            finish_reason=str(gen.finish_reason.value),
            usage=gen.usage,
            validation=report,
            evaluation=eval_res,
        )
        result.attempts.append(attempt)
        return attempt
