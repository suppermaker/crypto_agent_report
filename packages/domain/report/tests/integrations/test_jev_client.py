from __future__ import annotations

import json

import httpx

from crypto_agent_domain.report.integrations.decision_models.jev import client as jev_module
from crypto_agent_domain.report.integrations.decision_models.jev import JevDecisionClient, JevRouteState


def _response_payload(route: str = "generate_report") -> dict:
    return {
        "model": "jev-test",
        "answers": {
            "route": {
                "type": "choice",
                "choice": route,
                "confidence": 0.93,
                "probabilities": {route: 0.93, "orchestrator": 0.07},
            },
            "requires_confirmation": {"type": "noul", "noul": 0.2},
            "risk": {
                "type": "score",
                "score": 2.5,
                "confidence": 0.88,
                "legend": {"0": "low", "3": "high"},
                "probabilities": {"2": 0.5, "3": 0.5},
            },
        },
        "usage": {"input_tokens": 10, "output_tokens": 3},
    }


def _state() -> JevRouteState:
    return JevRouteState(
        last_user_text="确认生成报告",
        has_uploaded_file=False,
        has_image=False,
        material_snapshot_ready=True,
        report_generated=False,
    )


def test_jev_client_uses_official_system_one_protocol_and_parses_decision() -> None:
    seen: dict = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["authorization"] = request.headers.get("authorization")
        seen["path"] = request.url.path
        seen["json"] = json.loads(request.content)
        return httpx.Response(200, json=_response_payload(), headers={"x-request-id": "req-a"})

    client = JevDecisionClient(
        api_key="secret-key",
        model="jev-test",
        transport=httpx.MockTransport(handler),
        backoff_seconds=0,
    )
    decision = client.decide_route(_state())

    assert seen["authorization"] == "Bearer secret-key"
    assert seen["path"] == "/v1/systemone"
    assert seen["json"]["model"] == "jev-test"
    assert seen["json"]["state"] == _state().model_dump(mode="json")
    assert "tenant_id" not in seen["json"]["state"]
    assert "user_id" not in seen["json"]["state"]
    assert set(seen["json"]["questions"]) == {"route", "requires_confirmation", "risk"}
    assert decision.route == "generate_report"
    assert decision.confidence == 0.93
    assert decision.requires_confirmation is False
    assert decision.risk_score == 2.5
    assert decision.request_id == "req-a"


def test_jev_client_retries_transient_status() -> None:
    attempts = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal attempts
        attempts += 1
        if attempts == 1:
            return httpx.Response(429, json={"detail": "busy"})
        return httpx.Response(200, json=_response_payload("qa_problem"))

    client = JevDecisionClient(
        api_key="secret-key",
        transport=httpx.MockTransport(handler),
        max_retries=1,
        backoff_seconds=0,
    )

    assert client.decide_route(_state()).route == "qa_problem"
    assert attempts == 2


def test_observe_route_is_disabled_by_default(monkeypatch) -> None:
    monkeypatch.delenv(jev_module.REPORT_JEV_SHADOW_MODE_ENV, raising=False)

    observation = jev_module.observe_route(_state())

    assert observation.status == "disabled"
    assert observation.decision is None


def test_observe_route_fails_closed_without_api_key(monkeypatch) -> None:
    monkeypatch.setenv(jev_module.REPORT_JEV_SHADOW_MODE_ENV, "true")
    monkeypatch.delenv(jev_module.TYPESAFE_API_KEY_ENV, raising=False)

    observation = jev_module.observe_route(_state())

    assert observation.status == "failed"
    assert observation.error_class == "ValueError"
    assert "TYPESAFE_API_KEY" in (observation.error_message or "")
    assert "secret" not in (observation.error_message or "")
