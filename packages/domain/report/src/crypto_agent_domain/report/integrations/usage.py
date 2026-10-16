from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from time import perf_counter
from typing import Any

from crypto_agent_domain.report.token_budget import estimate_tokens


class ModelBudgetExceeded(RuntimeError):
    pass


@dataclass
class ModelUsageBudget:
    max_calls: int | None = None
    max_total_tokens: int | None = None
    calls: int = 0
    total_tokens: int = 0
    events: list[dict[str, Any]] = field(default_factory=list)
    _lock: asyncio.Lock = field(default_factory=asyncio.Lock, repr=False)

    async def reserve_call(self, *, estimated_input_tokens: int) -> None:
        async with self._lock:
            next_calls = self.calls + 1
            if self.max_calls is not None and next_calls > self.max_calls:
                raise ModelBudgetExceeded(f"report model call budget exceeded: {next_calls} > {self.max_calls}")
            projected_tokens = self.total_tokens + estimated_input_tokens
            if self.max_total_tokens is not None and projected_tokens > self.max_total_tokens:
                raise ModelBudgetExceeded(
                    f"report token budget would be exceeded before request: "
                    f"{projected_tokens} > {self.max_total_tokens}"
                )
            self.calls = next_calls

    async def record(
        self,
        *,
        operation: str,
        model: str,
        elapsed_seconds: float,
        response: Any = None,
        error: BaseException | None = None,
        estimated_input_tokens: int,
    ) -> None:
        usage = _usage_metadata(response)
        input_tokens = usage.get("input_tokens")
        output_tokens = usage.get("output_tokens")
        total_tokens = usage.get("total_tokens")
        estimated_output_tokens = estimate_tokens(str(getattr(response, "content", ""))) if response is not None else 0
        accounted_total = (
            int(total_tokens)
            if total_tokens is not None
            else estimated_input_tokens + estimated_output_tokens
        )
        async with self._lock:
            next_tokens = self.total_tokens + accounted_total
            event = {
                "operation": operation,
                "model": model,
                "status": "failed" if error is not None else "succeeded",
                "elapsed_seconds": elapsed_seconds,
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "total_tokens": total_tokens,
                "estimated_input_tokens": estimated_input_tokens,
                "estimated_output_tokens": estimated_output_tokens,
                "usage_source": "provider" if total_tokens is not None else "estimated",
                "error_class": type(error).__name__ if error is not None else None,
            }
            self.events.append(event)
            self.total_tokens = next_tokens
            if self.max_total_tokens is not None and next_tokens > self.max_total_tokens:
                raise ModelBudgetExceeded(
                    f"report token budget exceeded: {next_tokens} > {self.max_total_tokens}"
                )


def _usage_metadata(response: Any) -> dict[str, Any]:
    if response is None:
        return {}
    direct = getattr(response, "usage_metadata", None)
    if isinstance(direct, dict):
        return direct
    metadata = getattr(response, "response_metadata", None)
    if not isinstance(metadata, dict):
        return {}
    usage = metadata.get("token_usage") or metadata.get("usage")
    if not isinstance(usage, dict):
        return {}
    return {
        "input_tokens": usage.get("input_tokens", usage.get("prompt_tokens")),
        "output_tokens": usage.get("output_tokens", usage.get("completion_tokens")),
        "total_tokens": usage.get("total_tokens"),
    }


def model_name(model: Any) -> str:
    for attribute in ("model_name", "model"):
        value = getattr(model, attribute, None)
        if value:
            return str(value)
    return type(model).__name__


def started_at() -> float:
    return perf_counter()


def elapsed_since(start: float) -> float:
    return perf_counter() - start
