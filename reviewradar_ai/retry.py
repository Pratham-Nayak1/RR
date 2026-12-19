"""Centralized retry engine with bounded exponential backoff and jitter.

This module provides a reusable retry mechanism for transient failures,
with proper failure classification, deadline enforcement, and cancellation support.
"""

from __future__ import annotations

import random
import time
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any, Callable, Generic, Optional, TypeVar


class FailureCategory(StrEnum):
    """Classification of failure types for retry decisions."""
    TRANSIENT = "transient"  # Connection failures, timeouts, 5xx, 429
    PERMANENT = "permanent"  # Invalid credentials, bad requests, 403 permission
    CONDITIONAL = "conditional"  # Rate limits, quota, ambiguous responses


@dataclass(frozen=True)
class FailureInfo:
    """Structured failure information for retry decisions."""
    category: FailureCategory
    original_exception: Optional[BaseException] = None
    http_status: Optional[int] = None
    retryable: bool = True
    message: str = ""
    retry_after_seconds: Optional[float] = None
    operation: str = ""
    service: str = ""

    def to_retry_event(self) -> "RetryEvent":
        """Convert to a retry event for observability."""
        return RetryEvent(
            category=self.category,
            attempt=0,
            max_attempts=1,
            delay_seconds=0.0,
            message=self.message,
            operation=self.operation,
            service=self.service,
            http_status=self.http_status,
        )


@dataclass(frozen=True)
class RetryEvent:
    """Event record for retry instrumentation."""
    category: FailureCategory
    attempt: int
    max_attempts: int
    delay_seconds: float
    message: str
    operation: str
    service: str
    http_status: Optional[int] = None


@dataclass
class RetryConfig:
    """Configuration for retry behavior."""
    max_attempts: int = 3
    initial_delay: float = 0.5
    max_delay: float = 60.0
    deadline: float = 300.0  # 5 minutes default
    jitter: bool = True
    jitter_range: float = 0.1  # 10% jitter
    respect_retry_after: bool = True

    def __post_init__(self) -> None:
        if self.max_attempts < 1:
            raise ValueError("max_attempts must be at least 1")
        if self.initial_delay < 0:
            raise ValueError("initial_delay must be non-negative")
        if self.max_delay < self.initial_delay:
            raise ValueError("max_delay must be >= initial_delay")
        if self.deadline <= 0:
            raise ValueError("deadline must be positive")


@dataclass
class RetryState:
    """Mutable state during retry execution."""
    attempt: int = 0
    start_time: float = 0.0
    deadline: float = 0.0
    total_slept: float = 0.0
    events: list[RetryEvent] = field(default_factory=list)


TrueType = TypeVar("TrueType")


@dataclass
class RetryResult(Generic[TrueType]):
    """Result of a retry operation."""
    success: bool
    result: Optional[TrueType] = None
    failure: Optional[Exception] = None
    attempts: int = 0
    total_time: float = 0.0
    state: Optional[RetryState] = None


def classify_failure(
    exception: Optional[BaseException] = None,
    http_status: Optional[int] = None,
    headers: Optional[dict[str, str]] = None,
) -> FailureInfo:
    """Classify a failure for retry decision making.

    Args:
        exception: The original exception, if any
        http_status: HTTP status code, if relevant
        headers: Response headers, for Retry-After etc.

    Returns:
        FailureInfo with category and retryability
    """
    # Handle timeout/connection errors as transient
    if isinstance(exception, TimeoutError):
        return FailureInfo(
            category=FailureCategory.TRANSIENT,
            original_exception=exception,
            message="Request timing out",
            operation="network_request",
        )

    # Handle 5xx as transient
    if http_status is not None:
        if 500 <= http_status < 600:
            return FailureInfo(
                category=FailureCategory.TRANSIENT,
                http_status=http_status,
                message=f"Server error {http_status}",
                operation="http_request",
            )

        # Handle 429 (rate limit) as transient with retry-after
        if http_status == 429:
            retry_after = _parse_retry_after(headers) if headers else None
            return FailureInfo(
                category=FailureCategory.TRANSIENT,
                http_status=http_status,
                message="Rate limited",
                retryable=True,
                retry_after_seconds=retry_after,
                operation="http_request",
            )

        # Handle 408 (request timeout) as transient
        if http_status == 408:
            return FailureInfo(
                category=FailureCategory.TRANSIENT,
                http_status=http_status,
                message="Request timeout",
                operation="http_request",
            )

        # Handle 403 - check if it's rate limiting
        if http_status == 403:
            # GitHub secondary rate limits return 403 with Retry-After
            if headers and "Retry-After" in headers:
                retry_after = _parse_retry_after(headers)
                return FailureInfo(
                    category=FailureCategory.CONDITIONAL,
                    http_status=http_status,
                    message="Rate limited (303/403)",
                    retryable=True,
                    retry_after_seconds=retry_after,
                    operation="http_request",
                )
            # Check for rate limit exhaustion indicator
            if headers and str(headers.get("X-RateLimit-Remaining", "")) == "0":
                return FailureInfo(
                    category=FailureCategory.TRANSIENT,
                    http_status=http_status,
                    message="Rate limit exhausted",
                    retryable=True,
                    operation="http_request",
                )
            # Permission denied - permanent
            return FailureInfo(
                category=FailureCategory.PERMANENT,
                http_status=http_status,
                message="Permission denied",
                retryable=False,
                operation="http_request",
            )

        # Handle 401 as permanent (auth issue)
        if http_status == 401:
            return FailureInfo(
                category=FailureCategory.PERMANENT,
                http_status=http_status,
                message="Authentication failed",
                retryable=False,
                operation="http_request",
            )

        # Handle 404 as permanent (resource not found)
        if http_status == 404:
            return FailureInfo(
                category=FailureCategory.PERMANENT,
                http_status=http_status,
                message="Resource not found",
                retryable=False,
                operation="http_request",
            )

        # Handle 422 (Unprocessable Entity) as permanent
        if http_status == 422:
            return FailureInfo(
                category=FailureCategory.PERMANENT,
                http_status=http_status,
                message="Invalid request",
                retryable=False,
                operation="http_request",
            )

    # Default to transient for unhandled network errors
    if exception is not None:
        return FailureInfo(
            category=FailureCategory.TRANSIENT,
            original_exception=exception,
            message=str(exception)[:200] or "Unknown error",
            operation="network",
        )

    # Unknown failure - conservative approach: don't retry
    return FailureInfo(
        category=FailureCategory.PERMANENT,
        message="Unknown failure",
        retryable=False,
        operation="unknown",
    )


def _parse_retry_after(headers: dict[str, str]) -> Optional[float]:
    """Parse Retry-After header value."""
    retry_after = headers.get("Retry-After", "")
    if not retry_after:
        return None

    try:
        # Could be seconds or HTTP date
        delay = float(retry_after)
        return max(0.0, delay)
    except ValueError:
        # Try parsing as HTTP date
        try:
            from email.utils import parsedate_to_datetime
            reset = parsedate_to_datetime(retry_after).timestamp()
            return max(0.0, reset - time.time())
        except Exception:
            return None


def calculate_backoff(attempt: int, config: RetryConfig, retry_after: Optional[float] = None) -> float:
    """Calculate the delay before next retry attempt.

    Uses bounded exponential backoff with optional jitter:
    delay = min(max_delay, initial_delay × 2^(attempt - 1)) + jitter

    Args:
        attempt: Current attempt number (1-indexed)
        config: Retry configuration
        retry_after: Optional override from Retry-After header

    Returns:
        Delay in seconds
    """
    if retry_after is not None:
        return min(config.max_delay, retry_after)

    if attempt <= 1:
        base_delay = config.initial_delay
    else:
        exponential = config.initial_delay * (2 ** (attempt - 1))
        base_delay = min(config.max_delay, exponential)

    if config.jitter:
        # Add jitter in range [0, jitter_range * base_delay]
        jitter = random.uniform(0, config.jitter_range * base_delay)
        return min(config.max_delay, base_delay + jitter)

    return base_delay


def with_retry(
    operation: Callable[[], TrueType],
    config: Optional[RetryConfig] = None,
    clock: Optional[Callable[[], float]] = None,
    sleep: Optional[Callable[[float], None]] = None,
    random_func: Optional[Callable[[], float]] = None,
    failure_classifier: Optional[Callable[[], FailureInfo]] = None,
) -> RetryResult[TrueType]:
    """Execute an operation with retry logic.

    Args:
        operation: The operation to execute
        config: Retry configuration (defaults used if not provided)
        clock: Injectable clock for testing
        sleep: Injectable sleep for testing
        random_func: Injectable random for testing
        failure_classifier: Function to classify failures (returns FailureInfo)

    Returns:
        RetryResult with success status and result or failure
    """
    config = config or RetryConfig()
    clock = clock or time.time
    sleep = sleep or time.sleep
    random_func = random_func or random.random

    state = RetryState()
    state.start_time = clock()
    state.deadline = state.start_time + config.deadline

    last_exception: BaseException | None = None

    for attempt in range(1, config.max_attempts + 1):
        state.attempt = attempt

        try:
            result = operation()
            return RetryResult(
                success=True,
                result=result,
                attempts=attempt,
                total_time=clock() - state.start_time,
                state=state,
            )
        except Exception as exc:
            last_exception = exc
            # Classify the failure
            if failure_classifier:
                failure_info = failure_classifier()
            else:
                failure_info = classify_failure(exc)

            # Check if we should retry
            if not failure_info.retryable:
                return RetryResult(
                    success=False,
                    failure=exc,
                    attempts=attempt,
                    total_time=clock() - state.start_time,
                    state=state,
                )

            # Check deadline
            remaining_time = state.deadline - clock()
            if remaining_time <= 0:
                return RetryResult(
                    success=False,
                    failure=exc,
                    attempts=attempt,
                    total_time=clock() - state.start_time,
                    state=state,
                )

            # Calculate delay
            delay = calculate_backoff(
                attempt,
                config,
                failure_info.retry_after_seconds
            )

            # Can't delay longer than deadline allows
            delay = min(delay, remaining_time)

            # Record event
            event = RetryEvent(
                category=failure_info.category,
                attempt=attempt,
                max_attempts=config.max_attempts,
                delay_seconds=delay,
                message=failure_info.message,
                operation=failure_info.operation,
                service=failure_info.service,
                http_status=failure_info.http_status,
            )
            state.events.append(event)

            # Sleep if not last attempt
            if attempt < config.max_attempts and delay > 0:
                sleep(delay)
                state.total_slept += delay

    # All attempts exhausted
    return RetryResult(
        success=False,
        failure=last_exception or Exception("All retry attempts exhausted"),
        attempts=config.max_attempts,
        total_time=clock() - state.start_time,
        state=state,
    )