from __future__ import annotations

import asyncio
import logging

import pytest

from crypto_agent_domain.report.integrations.model_retry import retry_model_request


def test_model_retry_uses_finite_default_budget(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("REPORT_MODEL_RETRY_MAX_ATTEMPTS", raising=False)
    monkeypatch.setenv("REPORT_MODEL_RETRY_INITIAL_SECONDS", "0")
    attempts = 0

    async def run() -> None:
        nonlocal attempts

        async def fail() -> None:
            nonlocal attempts
            attempts += 1
            raise TimeoutError("timed out")

        with pytest.raises(TimeoutError):
            await retry_model_request(fail, operation_name="test", logger=logging.getLogger(__name__))

    asyncio.run(run())
    assert attempts == 3


def test_model_retry_rejects_unbounded_attempt_configuration(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("REPORT_MODEL_RETRY_MAX_ATTEMPTS", "0")

    async def run() -> None:
        async def succeed() -> str:
            return "ok"

        with pytest.raises(ValueError, match="greater than or equal to 1"):
            await retry_model_request(succeed, operation_name="test", logger=logging.getLogger(__name__))

    asyncio.run(run())


def test_model_retry_bounds_each_attempt_with_timeout(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("REPORT_MODEL_RETRY_MAX_ATTEMPTS", "1")
    monkeypatch.setenv("REPORT_MODEL_REQUEST_TIMEOUT_SECONDS", "0.001")

    async def run() -> None:
        async def hang() -> None:
            await asyncio.Event().wait()

        with pytest.raises(TimeoutError):
            await retry_model_request(hang, operation_name="test", logger=logging.getLogger(__name__))

    asyncio.run(run())


@pytest.mark.parametrize("value", ["nan", "inf", "-inf"])
def test_model_retry_rejects_non_finite_timing_configuration(
    monkeypatch: pytest.MonkeyPatch, value: str
) -> None:
    monkeypatch.setenv("REPORT_MODEL_REQUEST_TIMEOUT_SECONDS", value)

    async def run() -> None:
        with pytest.raises(ValueError, match="greater than or equal to 0"):
            await retry_model_request(
                lambda: asyncio.sleep(0),
                operation_name="test",
                logger=logging.getLogger(__name__),
            )

    asyncio.run(run())
