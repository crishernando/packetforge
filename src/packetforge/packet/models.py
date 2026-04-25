"""TaskPacket Pydantic models (v2, strict mode).

A TaskPacket is the unit of deterministic LLM work. It is *data*: it can be
written as YAML/JSON, round-tripped through validation, and re-executed with
the same adapter to produce the same or compatible result.

All models use ``extra="forbid"`` — unknown keys are errors, not silently
dropped.
"""

from __future__ import annotations

import re
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

_ID_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{1,63}$")


# ---------------------------------------------------------------------------
# Sub-models
# ---------------------------------------------------------------------------


class EvidenceScope(BaseModel):
    """Describes what context the packet may pull in.

    Nothing here performs retrieval — that's the job of the execution core.
    The packet only *declares* what is in-scope.
    """

    model_config = ConfigDict(extra="forbid")

    sources: list[str] = Field(
        default_factory=list,
        description="URIs, file globs, or named corpora the packet may consult.",
    )
    exclude: list[str] = Field(default_factory=list)
    max_tokens: int = Field(default=4000, ge=0, le=1_000_000)
    allow_web: bool = False


class ConstraintSet(BaseModel):
    """Hard constraints and soft style notes for the output."""

    model_config = ConfigDict(extra="forbid")

    must: list[str] = Field(default_factory=list, description="Must-have constraints.")
    must_not: list[str] = Field(default_factory=list)
    style_notes: list[str] = Field(default_factory=list)
    max_output_tokens: int | None = Field(default=None, ge=1)
    language: str = Field(default="en", min_length=2, max_length=8)


class OutputContract(BaseModel):
    """Machine-checkable description of a valid output.

    ``schema`` is a JSON Schema (draft-2020-12 compatible). The validator
    enforces it after every generation attempt. If ``format`` is ``"markdown"``
    or ``"text"``, ``schema`` should describe an object that wraps the rendered
    text so structural checks still apply.
    """

    model_config = ConfigDict(extra="forbid")

    format: Literal["json", "markdown", "text", "yaml"] = "json"
    json_schema: dict[str, Any] = Field(
        default_factory=lambda: {"type": "object"},
        description="JSON Schema for the output (draft-2020-12).",
    )
    examples: list[dict[str, Any]] = Field(default_factory=list)

    @field_validator("json_schema")
    @classmethod
    def _schema_is_object(cls, v: dict[str, Any]) -> dict[str, Any]:
        if not isinstance(v, dict):  # pragma: no cover — pydantic guards
            raise ValueError("json_schema must be a dict")
        return v


class AcceptanceCriterion(BaseModel):
    """A single testable acceptance check."""

    model_config = ConfigDict(extra="forbid")

    id: str = Field(..., pattern=r"^[a-z][a-z0-9_-]{0,63}$")
    description: str
    kind: Literal["schema", "regex", "length", "contains", "not_contains", "custom"]
    pattern: str | None = None
    min_length: int | None = Field(default=None, ge=0)
    max_length: int | None = Field(default=None, ge=0)
    expected: Any | None = None

    @model_validator(mode="after")
    def _kind_requires_fields(self) -> AcceptanceCriterion:
        if self.kind == "regex" and not self.pattern:
            raise ValueError("regex criterion requires a pattern")
        if self.kind in ("contains", "not_contains") and self.expected is None:
            raise ValueError(f"{self.kind} criterion requires 'expected'")
        if self.kind == "length" and self.min_length is None and self.max_length is None:
            raise ValueError("length criterion requires min_length or max_length")
        return self


class AcceptanceCriteria(BaseModel):
    """Ordered list of acceptance criteria plus a pass threshold."""

    model_config = ConfigDict(extra="forbid")

    criteria: list[AcceptanceCriterion] = Field(default_factory=list)
    pass_threshold: float = Field(
        default=1.0, ge=0.0, le=1.0, description="Fraction of criteria that must pass."
    )


class RetryPolicy(BaseModel):
    """How many times to retry a transient or schema-violating failure."""

    model_config = ConfigDict(extra="forbid")

    max_attempts: int = Field(default=3, ge=1, le=20)
    initial_backoff_seconds: float = Field(default=0.5, ge=0.0)
    backoff_multiplier: float = Field(default=2.0, ge=1.0)
    retry_on_schema_failure: bool = True
    retry_on_acceptance_failure: bool = False


class RefinementPolicy(BaseModel):
    """Optional bounded refinement (generate → grade → enrich → retry)."""

    model_config = ConfigDict(extra="forbid")

    enabled: bool = False
    max_iterations: int = Field(default=2, ge=0, le=10)
    grader_model: str | None = None
    min_score: float = Field(default=0.8, ge=0.0, le=1.0)
    enrichment_strategy: Literal["critique", "diff", "rubric"] = "critique"


# ---------------------------------------------------------------------------
# TaskPacket
# ---------------------------------------------------------------------------


class TaskPacket(BaseModel):
    """One deterministic unit of LLM-produced work."""

    model_config = ConfigDict(extra="forbid")

    id: str = Field(..., description="Stable identifier, lowercase/alnum/.-_")
    purpose: str = Field(..., min_length=1, description="Plain-English goal statement.")
    decomposition_unit: Literal[
        "section",
        "paragraph",
        "bullet",
        "function",
        "adr",
        "trade_study",
        "test_case",
        "custom",
    ] = "section"
    evidence_scope: EvidenceScope = Field(default_factory=EvidenceScope)
    constraints: ConstraintSet = Field(default_factory=ConstraintSet)
    output_contract: OutputContract = Field(default_factory=OutputContract)
    acceptance_criteria: AcceptanceCriteria = Field(default_factory=AcceptanceCriteria)
    retry_policy: RetryPolicy = Field(default_factory=RetryPolicy)
    refinement_policy: RefinementPolicy = Field(default_factory=RefinementPolicy)

    # Optional free-form annotations (version tag, author, tags)
    metadata: dict[str, Any] = Field(default_factory=dict)

    @field_validator("id")
    @classmethod
    def _id_pattern(cls, v: str) -> str:
        if not _ID_RE.match(v):
            raise ValueError(f"TaskPacket.id must match {_ID_RE.pattern!r}, got {v!r}")
        return v

    # -- Serialization helpers -----------------------------------------------

    def to_yaml(self) -> str:
        """Render the packet as YAML (model_dump + pyyaml)."""
        import yaml  # local import keeps top-of-module clean

        return yaml.safe_dump(self.model_dump(mode="json"), sort_keys=False)

    @classmethod
    def from_yaml(cls, text: str) -> TaskPacket:
        """Parse a YAML string into a strictly-validated packet."""
        import yaml

        data = yaml.safe_load(text)
        if not isinstance(data, dict):
            raise ValueError("TaskPacket YAML must decode to a mapping")
        return cls.model_validate(data)

    @classmethod
    def from_file(cls, path: str) -> TaskPacket:
        from pathlib import Path

        text = Path(path).read_text(encoding="utf-8")
        return (
            cls.from_yaml(text)
            if path.endswith((".yaml", ".yml"))
            else cls.model_validate_json(text)
        )
