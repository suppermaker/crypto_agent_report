from __future__ import annotations

import asyncio
import logging
import math
import os
from collections.abc import Awaitable, Callable
from typing import TypeVar

T = TypeVar("T")
RetryCallback = Callable[[int, BaseException, float], Awaitable[None] | None]

DEFAULT_RETRY_INITIAL_SECONDS = 5.0
DEFAULT_RETRY_MAX_SECONDS = 60.0
DEFAULT_RETRY_MULTIPLIER = 2.0
DEFAULT_RETRY_MAX_ATTEMPTS = 3
DEFAULT_MODEL_REQUEST_TIMEOUT_SECONDS = 300.0


async def retry_model_request(
    operation: Callable[[], Awaitable[T]],
    *,
    operation_name: str,
    logger: logging.Logger,
    on_retry: RetryCallback | None = None,
) -> T:
    """Retry transient model transport failures before surfacing an error."""
    max_attempts = _env_int("REPORT_MODEL_RETRY_MAX_ATTEMPTS", DEFAULT_RETRY_MAX_ATTEMPTS)
    initial_delay = _env_float("REPORT_MODEL_RETRY_INITIAL_SECONDS", DEFAULT_RETRY_INITIAL_SECONDS)
    max_delay = _env_float("REPORT_MODEL_RETRY_MAX_SECONDS", DEFAULT_RETRY_MAX_SECONDS)
    multiplier = _env_float("REPORT_MODEL_RETRY_MULTIPLIER", DEFAULT_RETRY_MULTIPLIER)
    request_timeout = _env_float("REPORT_MODEL_REQUEST_TIMEOUT_SECONDS", DEFAULT_MODEL_REQUEST_TIMEOUT_SECONDS)
    if request_timeout <= 0:
        raise ValueError("REPORT_MODEL_REQUEST_TIMEOUT_SECONDS must be greater than 0.")

    attempt = 0
    while True:
        attempt += 1
        try:
            return await asyncio.wait_for(operation(), timeout=request_timeout)
        except Exception as exc:
            if not is_retryable_model_exception(exc):
                raise
            if attempt >= max_attempts:
                raise
            delay = min(max_delay, initial_delay * (multiplier ** max(attempt - 1, 0)))
            logger.warning(
                "[model_retry] %s failed with %s, retrying after %.2f seconds (attempt=%s)",
                operation_name,
                exc.__class__.__name__,
                delay,
                attempt,
            )
            if on_retry is not None:
                result = on_retry(attempt, exc, delay)
                if asyncio.iscoroutine(result):
                    await result
            if delay > 0:
                await asyncio.sleep(delay)


def is_retryable_model_exception(exc: BaseException) -> bool:
    """Classify transient model transport errors by exception type."""
    if isinstance(exc, (TimeoutError, asyncio.TimeoutError)):
        return True
    name = exc.__class__.__name__
    return (
        "Timeout" in name
        or name
        in {
            "APIConnectionError",
            "RateLimitError",
            "InternalServerError",
            "ServiceUnavailableError",
            "ReadError",
            "ConnectError",
            "RemoteProtocolError",
        }
    )


def _env_float(env_name: str, default: float) -> float:
    raw_value = os.getenv(env_name)
    if raw_value is None or not raw_value.strip():
        return default
    try:
        value = float(raw_value)
    except ValueError as exc:
        raise ValueError(f"{env_name} must be a float.") from exc
    if not math.isfinite(value) or value < 0:
        raise ValueError(f"{env_name} must be greater than or equal to 0.")
    return value


def _env_int(env_name: str, default: int) -> int:
    raw_value = os.getenv(env_name)
    if raw_value is None or not raw_value.strip():
        return default
    try:
        value = int(raw_value)
    except ValueError as exc:
        raise ValueError(f"{env_name} must be an integer.") from exc
    if value < 1:
        raise ValueError(f"{env_name} must be greater than or equal to 1.")
    return value
