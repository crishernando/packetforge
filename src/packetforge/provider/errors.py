"""Normalized error taxonomy.

Mirrors AI SDK V3's error classes (``APICallError``, ``InvalidResponseDataError``,
``NoContentGeneratedError``, ``TooManyRequestsError``,
``UnsupportedFunctionalityError``) so that callers and bridges can catch the
same error contract whatever backend is behind the gateway.

Backend-specific exceptions (``httpx.HTTPStatusError``, ``json.JSONDecodeError``,
custom internal errors) are translated into this hierarchy by the adapters and
the gateway translation layer.
"""

from __future__ import annotations

from typing import Any


class ProviderError(Exception):
    """Root of the packetforge provider error hierarchy."""

    code: str = "provider_error"

    def __init__(
        self,
        message: str,
        *,
        cause: BaseException | None = None,
        data: Any | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.cause = cause
        self.data = data

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serializable error envelope."""
        out: dict[str, Any] = {"type": self.code, "message": self.message}
        if self.data is not None:
            out["data"] = self.data
        return out


class APICallError(ProviderError):
    """Network/HTTP error raised by an adapter when calling a backend."""

    code = "api_call_error"

    def __init__(
        self,
        message: str,
        *,
        url: str | None = None,
        status_code: int | None = None,
        response_body: str | None = None,
        is_retryable: bool = False,
        cause: BaseException | None = None,
    ) -> None:
        super().__init__(message, cause=cause)
        self.url = url
        self.status_code = status_code
        self.response_body = response_body
        self.is_retryable = is_retryable

    def to_dict(self) -> dict[str, Any]:
        base = super().to_dict()
        base.update(
            {
                "url": self.url,
                "status_code": self.status_code,
                "is_retryable": self.is_retryable,
            }
        )
        return base


class TooManyRequestsError(APICallError):
    """HTTP 429, always retryable."""

    code = "too_many_requests"

    def __init__(
        self,
        message: str = "rate limit exceeded",
        *,
        retry_after_seconds: float | None = None,
        **kwargs: Any,
    ) -> None:
        kwargs.setdefault("status_code", 429)
        kwargs.setdefault("is_retryable", True)
        super().__init__(message, **kwargs)
        self.retry_after_seconds = retry_after_seconds


class InvalidResponseDataError(ProviderError):
    """The backend returned a response that doesn't match its declared shape."""

    code = "invalid_response_data"


class NoContentGeneratedError(ProviderError):
    """The backend returned successfully but produced no content."""

    code = "no_content_generated"


class EmptyResponseBodyError(APICallError):
    """The backend returned HTTP 200 with a zero-length body."""

    code = "empty_response_body"


class UnsupportedFunctionalityError(ProviderError):
    """The requested feature is not supported by this provider/model."""

    code = "unsupported_functionality"

    def __init__(self, functionality: str, message: str | None = None) -> None:
        super().__init__(message or f"unsupported functionality: {functionality}")
        self.functionality = functionality
