"""Injected provider boundary and the optional OpenRouter transport."""

from __future__ import annotations

from collections.abc import Callable
import json
import os
import time
from typing import Any, Protocol

import requests

from .contracts import ReviewRequest
from .retry import FailureCategory, FailureInfo, RetryConfig, with_retry


class ProviderError(Exception):
    """Safe provider failure without response or credential contents."""


class ProviderTimeout(ProviderError):
    """Deterministic timeout state for provider tests."""


class ProviderRateLimited(ProviderError):
    """The provider rejected the request because of rate limits."""


class ReviewProvider(Protocol):
    def complete(self, request: ReviewRequest) -> str | dict[str, Any]: ...


class OpenRouterProvider:
    """Small, secret-free HTTP adapter for OpenRouter's chat-completions API."""

    def __init__(
        self,
        api_key: str,
        model: str,
        *,
        timeout: float = 45.0,
        max_response_chars: int = 100_000,
        retries: int = 1,
        session: requests.Session | None = None,
        sleep: Callable[[float], None] | None = None,
    ) -> None:
        if not api_key.strip() or not model.strip():
            raise ValueError("OpenRouter API key and model are required")
        self.api_key = api_key
        self.model = model
        self.timeout = timeout
        self.max_response_chars = max_response_chars
        self.retries = max(0, retries)
        self.session = session or requests.Session()
        self.sleep = sleep or time.time

        # Configure retry engine for OpenRouter
        self._retry_config = RetryConfig(
            max_attempts=self.retries + 1,
            initial_delay=0.5,
            max_delay=30.0,
            deadline=120.0,
            jitter=True,
            jitter_range=0.2,
            respect_retry_after=True,
        )

    @classmethod
    def from_env(cls) -> "OpenRouterProvider":
        api_key = os.getenv("OPENROUTER_API_KEY")
        if not api_key:
            raise ProviderError("OPENROUTER_API_KEY is not configured")
        return cls(api_key, os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini"))

    def complete(self, request: ReviewRequest) -> dict[str, Any]:
        payload = {
            "model": self.model,
            "temperature": 0,
            "max_tokens": 8_000,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": request.system_instruction},
                {"role": "user", "content": json.dumps(_request_payload(request), ensure_ascii=False)},
            ],
        }

        # Store the last exception for classification
        last_exception: BaseException | None = None
        last_response: requests.Response | None = None

        def _make_request() -> dict[str, Any]:
            nonlocal last_exception, last_response
            try:
                response = self.session.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
                    json=payload,
                    timeout=self.timeout,
                )
                last_response = response

                # Check for malformed responses
                if len(response.text) > self.max_response_chars:
                    raise ProviderError("OpenRouter response exceeded the configured limit")

                if response.status_code == 429:
                    raise ProviderRateLimited("OpenRouter rate limit reached")
                if response.status_code >= 400:
                    raise ProviderError("OpenRouter rejected the request")

                try:
                    content = response.json()["choices"][0]["message"]["content"]
                except (ValueError, KeyError, IndexError, TypeError) as exc:
                    raise ProviderError("OpenRouter returned a malformed response") from exc

                if not isinstance(content, str) or len(content) > self.max_response_chars:
                    raise ProviderError("OpenRouter returned an invalid response body")

                return json.loads(content)
            except BaseException as e:
                last_exception = e
                raise

        def _classify_failure() -> FailureInfo:
            exc = last_exception
            response = last_response

            # Handle timeout specifically
            if isinstance(exc, requests.Timeout):
                return FailureInfo(
                    category=FailureCategory.TRANSIENT,
                    original_exception=exc,
                    message="OpenRouter request timed out",
                    retryable=True,
                    operation="openrouter_request",
                    service="openrouter",
                )

            # Handle provider-specific exceptions
            if isinstance(exc, ProviderRateLimited):
                return FailureInfo(
                    category=FailureCategory.TRANSIENT,
                    original_exception=exc,
                    http_status=429,
                    message="Rate limited",
                    retryable=True,
                    operation="openrouter_request",
                    service="openrouter",
                )

            # Check HTTP status if available (before ProviderError)
            if response is not None:
                status = response.status_code
                if 500 <= status < 600:
                    return FailureInfo(
                        category=FailureCategory.TRANSIENT,
                        http_status=status,
                        message=f"Server error {status}",
                        retryable=True,
                        operation="openrouter_request",
                        service="openrouter",
                    )
                if status == 429:
                    return FailureInfo(
                        category=FailureCategory.TRANSIENT,
                        http_status=status,
                        message="Rate limited",
                        retryable=True,
                        operation="openrouter_request",
                        service="openrouter",
                    )
                if 400 <= status < 500:
                    return FailureInfo(
                        category=FailureCategory.PERMANENT,
                        http_status=status,
                        message=f"HTTP error {status}",
                        retryable=False,
                        operation="openrouter_request",
                        service="openrouter",
                    )

            # Handle ProviderError (generic provider errors)
            if isinstance(exc, ProviderError):
                return FailureInfo(
                    category=FailureCategory.PERMANENT,
                    original_exception=exc,
                    message=str(exc),
                    retryable=False,
                    operation="openrouter_request",
                    service="openrouter",
                )

            # Handle network errors - do NOT retry (match original behavior)
            if isinstance(exc, requests.RequestException):
                return FailureInfo(
                    category=FailureCategory.PERMANENT,
                    original_exception=exc,
                    message="Network error",
                    retryable=False,
                    operation="openrouter_request",
                    service="openrouter",
                )

            return FailureInfo(
                category=FailureCategory.TRANSIENT,
                original_exception=exc,
                message=str(exc)[:200] or "Request failed",
                retryable=True,
                operation="openrouter_request",
                service="openrouter",
            )

        # Use retry engine
        result = with_retry(
            _make_request,
            config=self._retry_config,
            clock=time.time,
            sleep=self.sleep,
            failure_classifier=_classify_failure,
        )

        if not result.success:
            # Re-raise the original exception if possible
            if result.failure:
                # Wrap requests.Timeout in ProviderTimeout
                if isinstance(result.failure, requests.Timeout):
                    raise ProviderTimeout("OpenRouter request timed out") from result.failure
                # Wrap other requests exceptions in ProviderError
                if isinstance(result.failure, requests.RequestException):
                    raise ProviderError("OpenRouter request failed") from result.failure
                raise result.failure
            raise ProviderError("OpenRouter request failed after retries")

        return result.result


def _request_payload(request: ReviewRequest) -> dict[str, Any]:
    return {
        "reviewer": request.reviewer.value,
        "snapshot_id": request.snapshot.identity.snapshot_id,
        "repository": f"{request.snapshot.identity.repository_owner}/{request.snapshot.identity.repository_name}",
        "pull_request": request.snapshot.identity.pull_request_number,
        "head_sha": request.snapshot.identity.requested_head_sha,
        "context": [
            {"kind": item.kind, "path": item.path, "content": item.content, "start_line": item.start_line, "end_line": item.end_line}
            for item in request.context.items
        ],
        "static_evidence": list(request.context.static_evidence),
    }


class FakeProvider:
    """Test-only provider. It never accesses a network or filesystem."""

    def __init__(self, response: str | dict[str, Any] | Exception | Callable[[ReviewRequest], str | dict[str, Any]]):
        self.response = response
        self.calls: list[ReviewRequest] = []

    def complete(self, request: ReviewRequest) -> str | dict[str, Any]:
        self.calls.append(request)
        if isinstance(self.response, Exception):
            raise self.response
        if callable(self.response):
            return self.response(request)
        return self.response
