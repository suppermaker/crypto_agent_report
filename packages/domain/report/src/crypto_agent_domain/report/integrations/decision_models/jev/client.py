from __future__ import annotations

import logging
import math
import os
import time
from typing import Any

import httpx
from pydantic import BaseModel, Field, ValidationError

from .types import JevRouteDecision, JevRouteObservation, JevRouteState, ReportRoute

LOGGER = logging.getLogger("crypto_agent.report.jev")

TYPESAFE_API_KEY_ENV = "TYPESAFE_API_KEY"
TYPESAFE_BASE_URL_ENV = "TYPESAFE_BASE_URL"
TYPESAFE_DEFAULT_MODEL_ENV = "TYPESAFE_DEFAULT_MODEL"
REPORT_JEV_SHADOW_MODE_ENV = "REPORT_JEV_SHADOW_MODE"
REPORT_JEV_TIMEOUT_SECONDS_ENV = "REPORT_JEV_TIMEOUT_SECONDS"
REPORT_JEV_MAX_RETRIES_ENV = "REPORT_JEV_MAX_RETRIES"
REPORT_JEV_BACKOFF_SECONDS_ENV = "REPORT_JEV_BACKOFF_SECONDS"

DEFAULT_BASE_URL = "https://api.typesafe.ai"
DEFAULT_MODEL = "jev-latest"
DEFAULT_TIMEOUT_SECONDS = 3.0
DEFAULT_MAX_RETRIES = 2
DEFAULT_BACKOFF_SECONDS = 0.25
MAX_ERROR_MESSAGE_LENGTH = 240

ROUTE_CRITERIA: dict[ReportRoute, str] = {
    "manage_materials": "提交、补充、提取、更新或整理密评报告材料。",
    "generate_report": "材料已提取或确认后，明确要求生成、导出或渲染正式密评报告。",
    "report_interaction": "查询、查看或解释已经生成的报告内容，不修改报告。",
    "edit_report": "修改、重写、替换或删除已经生成的报告内容。",
    "image": "分析聊天图片，或生成、修改、提取视觉内容。",
    "qa_problem": "密码测评题库、标准、规范或合规知识问答。",
    "orchestrator": "不属于以上类别的通用工具编排或文件处理任务。",
}


class _ChoiceAnswer(BaseModel):
    type: str
    choice: ReportRoute
    confidence: float = Field(ge=0.0, le=1.0)
    probabilities: dict[str, float]


class _NoulAnswer(BaseModel):
    type: str
    noul: float = Field(ge=0.0, le=1.0)


class _ScoreAnswer(BaseModel):
    type: str
    score: float = Field(ge=0.0, le=3.0)
    confidence: float = Field(ge=0.0, le=1.0)
    probabilities: dict[str, float] = Field(default_factory=dict)


class _SystemOneResponse(BaseModel):
    model: str
    answers: dict[str, dict[str, Any]]


class JevDecisionError(RuntimeError):
    pass


class JevHTTPStatusError(JevDecisionError):
    def __init__(self, status_code: int, message: str, *, request_id: str | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.request_id = request_id


class JevDecisionClient:
    def __init__(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        model: str | None = None,
        timeout_seconds: float | None = None,
        max_retries: int | None = None,
        backoff_seconds: float | None = None,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self.api_key = str(api_key or os.environ.get(TYPESAFE_API_KEY_ENV) or "").strip()
        self.base_url = str(base_url or os.environ.get(TYPESAFE_BASE_URL_ENV) or DEFAULT_BASE_URL).rstrip("/")
        self.model = str(model or os.environ.get(TYPESAFE_DEFAULT_MODEL_ENV) or DEFAULT_MODEL).strip()
        self.timeout_seconds = timeout_seconds if timeout_seconds is not None else _env_float(
            REPORT_JEV_TIMEOUT_SECONDS_ENV, DEFAULT_TIMEOUT_SECONDS
        )
        self.max_retries = max_retries if max_retries is not None else _env_int(
            REPORT_JEV_MAX_RETRIES_ENV, DEFAULT_MAX_RETRIES
        )
        self.backoff_seconds = backoff_seconds if backoff_seconds is not None else _env_float(
            REPORT_JEV_BACKOFF_SECONDS_ENV, DEFAULT_BACKOFF_SECONDS
        )
        self.transport = transport
        if not self.api_key:
            raise ValueError(f"{TYPESAFE_API_KEY_ENV} is required")
        if not self.model:
            raise ValueError("Jev model is required")
        if self.timeout_seconds <= 0:
            raise ValueError("Jev timeout must be greater than 0")
        if self.max_retries < 0:
            raise ValueError("Jev max retries must be greater than or equal to 0")

    def decide_route(self, state: JevRouteState) -> JevRouteDecision:
        started = time.monotonic()
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": "crypto-agent-report/0.1.0",
        }
        with httpx.Client(
            base_url=self.base_url,
            timeout=self.timeout_seconds,
            transport=self.transport,
        ) as client:
            response = self._post_with_retry(client, _request_payload(state, self.model), headers)
        request_id = response.headers.get("x-request-id") or response.headers.get("request-id")
        try:
            body = _SystemOneResponse.model_validate(response.json())
            route = _ChoiceAnswer.model_validate(body.answers["route"])
            confirmation = _NoulAnswer.model_validate(body.answers["requires_confirmation"])
            risk = _ScoreAnswer.model_validate(body.answers["risk"])
        except (KeyError, ValueError, ValidationError) as exc:
            raise JevDecisionError("Jev response schema is invalid") from exc
        return JevRouteDecision(
            route=route.choice,
            confidence=route.confidence,
            probabilities=route.probabilities,
            requires_confirmation=confirmation.noul >= 0.5,
            risk_score=risk.score,
            model=body.model,
            request_id=request_id,
            latency_ms=round((time.monotonic() - started) * 1000),
        )

    def _post_with_retry(
        self,
        client: httpx.Client,
        payload: dict[str, Any],
        headers: dict[str, str],
    ) -> httpx.Response:
        attempt = 0
        while True:
            try:
                response = client.post("/v1/systemone", json=payload, headers=headers)
            except (httpx.TimeoutException, httpx.TransportError) as exc:
                if attempt >= self.max_retries:
                    raise JevDecisionError("Jev request failed after retries") from exc
                _sleep_backoff(self.backoff_seconds, attempt)
                attempt += 1
                continue
            if response.status_code < 400:
                return response
            request_id = response.headers.get("x-request-id") or response.headers.get("request-id")
            if response.status_code not in {408, 429, 500, 502, 503, 504, 529} or attempt >= self.max_retries:
                raise JevHTTPStatusError(
                    response.status_code,
                    f"Jev API returned HTTP {response.status_code}",
                    request_id=request_id,
                )
            _sleep_backoff(self.backoff_seconds, attempt)
            attempt += 1


def observe_route(state: JevRouteState) -> JevRouteObservation:
    if not jev_shadow_enabled():
        return JevRouteObservation(status="disabled")
    started = time.monotonic()
    try:
        decision = JevDecisionClient().decide_route(state)
        return JevRouteObservation(status="ok", decision=decision, latency_ms=decision.latency_ms)
    except Exception as exc:
        latency_ms = round((time.monotonic() - started) * 1000)
        LOGGER.warning("Jev shadow route failed error_class=%s", type(exc).__name__)
        return JevRouteObservation(
            status="failed",
            error_class=type(exc).__name__,
            error_message=_safe_error_message(exc),
            latency_ms=latency_ms,
        )


def jev_shadow_enabled() -> bool:
    raw = os.environ.get(REPORT_JEV_SHADOW_MODE_ENV)
    if raw is None:
        return False
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _request_payload(state: JevRouteState, model: str) -> dict[str, Any]:
    return {
        "model": model,
        "state": state.model_dump(mode="json"),
        "questions": {
            "route": {
                "type": "choice",
                "instructions": "根据最后一条用户请求和当前报告状态，选择唯一应进入的密评智能体业务流程。",
                "criteria": ROUTE_CRITERIA,
            },
            "requires_confirmation": {
                "type": "noul",
                "instructions": "执行该请求前是否需要用户再次明确确认，尤其是生成或修改正式报告？",
                "criteria": {
                    "true": "请求含糊，或会生成、修改正式报告且用户尚未明确确认。",
                    "false": "请求明确，或属于只读、材料整理、题库问答等不需要再次确认的操作。",
                },
            },
            "risk": {
                "type": "score",
                "instructions": "该请求被错误路由后造成业务影响的严重程度。",
                "criteria": [
                    "只读且影响很低。",
                    "可能产生额外模型调用或错误分流。",
                    "可能更新材料或报告业务状态。",
                    "可能生成、修改或发布正式报告。",
                ],
            },
        },
    }


def _sleep_backoff(initial: float, attempt: int) -> None:
    if initial > 0:
        time.sleep(initial * (2**attempt))


def _safe_error_message(exc: Exception) -> str:
    if isinstance(exc, (JevDecisionError, ValueError)):
        return str(exc)[:MAX_ERROR_MESSAGE_LENGTH]
    return "Jev request failed"


def _env_float(name: str, default: float) -> float:
    raw = os.environ.get(name)
    if raw is None or not raw.strip():
        return default
    value = float(raw)
    if not math.isfinite(value) or value < 0:
        raise ValueError(f"{name} must be greater than or equal to 0")
    return value


def _env_int(name: str, default: int) -> int:
    raw = os.environ.get(name)
    if raw is None or not raw.strip():
        return default
    value = int(raw)
    if value < 0:
        raise ValueError(f"{name} must be greater than or equal to 0")
    return value
