from __future__ import annotations

import inspect
import logging
import os
from collections.abc import Awaitable, Callable, Sequence
from typing import TypeVar

from langchain_core.messages import BaseMessage, HumanMessage

from .model_retry import RetryCallback, retry_model_request

T = TypeVar("T")
InvokeStructured = Callable[[list[BaseMessage]], Awaitable[str]]
ValidateStructured = Callable[[str], T]
ValidationRetryCallback = Callable[[int, BaseException], Awaitable[None] | None]

DEFAULT_STRUCTURED_OUTPUT_MAX_ATTEMPTS = 2


class StructuredOutputError(ValueError):
    """Raised when every model response violates the declared output contract."""


async def request_structured_output(
    invoke: InvokeStructured,
    messages: Sequence[BaseMessage],
    validate: ValidateStructured[T],
    *,
    operation_name: str,
    logger: logging.Logger,
    on_transport_retry: RetryCallback | None = None,
    on_validation_retry: ValidationRetryCallback | None = None,
) -> T:
    """Regenerate a complete response after explicit schema-validation feedback."""
    max_attempts = _structured_output_max_attempts()
    request_messages = list(messages)
    last_error: BaseException | None = None

    for attempt in range(1, max_attempts + 1):
        raw = await retry_model_request(
            lambda: invoke(request_messages),
            operation_name=f"{operation_name}:attempt_{attempt}",
            logger=logger,
            on_retry=on_transport_retry,
        )
        try:
            return validate(raw)
        except ValueError as exc:
            last_error = exc
            if attempt >= max_attempts:
                break
            logger.warning(
                "[structured_output] %s failed validation, regenerating (attempt=%s): %s",
                operation_name,
                attempt,
                exc,
            )
            if on_validation_retry is not None:
                callback_result = on_validation_retry(attempt, exc)
                if inspect.isawaitable(callback_result):
                    await callback_result
            request_messages.append(HumanMessage(content=_validation_feedback(exc)))

    raise StructuredOutputError(
        f"{operation_name} did not satisfy its JSON output contract after {max_attempts} attempts: {last_error}"
    ) from last_error


def _validation_feedback(exc: BaseException) -> str:
    return (
        "上次响应未通过既定 JSON 输出契约校验。请根据以下校验错误重新生成完整对象；"
        "只输出新的完整 JSON 对象，不要解释，也不要复用错误响应。\n"
        f"校验错误：{exc}"
    )


def _structured_output_max_attempts() -> int:
    raw = os.getenv("REPORT_STRUCTURED_OUTPUT_MAX_ATTEMPTS")
    if raw is None or not raw.strip():
        return DEFAULT_STRUCTURED_OUTPUT_MAX_ATTEMPTS
    try:
        value = int(raw)
    except ValueError as exc:
        raise ValueError("REPORT_STRUCTURED_OUTPUT_MAX_ATTEMPTS must be an integer.") from exc
    if value < 1:
        raise ValueError("REPORT_STRUCTURED_OUTPUT_MAX_ATTEMPTS must be greater than or equal to 1.")
    return value
