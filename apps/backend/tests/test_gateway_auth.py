from __future__ import annotations

import json
import time
import uuid

from fastapi import FastAPI
from fastapi.testclient import TestClient

from crypto_agent_backend.api.auth import sign_request
from crypto_agent_backend.api.endpoints import router


SECRET = "test-gateway-secret-with-32-bytes-minimum"


def _client() -> TestClient:
    app = FastAPI()
    app.include_router(router)
    return TestClient(app)


def _headers(*, method: str, target: str, body: bytes = b"", tenant: str = "tenant-a", user: str = "user-a", timestamp: int | None = None, request_id: str | None = None) -> dict[str, str]:
    timestamp_value = str(timestamp or int(time.time()))
    request_id_value = request_id or uuid.uuid4().hex
    return {
        "x-ca-timestamp": timestamp_value,
        "x-ca-request-id": request_id_value,
        "x-ca-tenant-id": tenant,
        "x-ca-user-id": user,
        "x-ca-signature": sign_request(
            secret=SECRET,
            method=method,
            path=target,
            timestamp=timestamp_value,
            request_id=request_id_value,
            tenant_id=tenant,
            user_id=user,
            body=body,
        ),
    }


def test_chat_uses_signed_principal_as_authority(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("CRYPTO_AGENT_AUTH_SECRET", SECRET)
    monkeypatch.setenv("CRYPTO_AGENT_AUTH_REPLAY_ROOT", str(tmp_path / "replay"))
    payload = {
        "messages": [{"role": "user", "content": "hello"}],
        "metadata": {"chat_id": "chat-a", "user_id": "forged-user"},
    }
    body = json.dumps(payload, separators=(",", ":")).encode()
    response = _client().post(
        "/v1/chat/completions",
        content=body,
        headers={"content-type": "application/json", **_headers(method="POST", target="/v1/chat/completions", body=body)},
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "metadata user_id does not match authenticated principal"


def test_auth_rejects_replayed_request_id(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("CRYPTO_AGENT_AUTH_SECRET", SECRET)
    monkeypatch.setenv("CRYPTO_AGENT_AUTH_REPLAY_ROOT", str(tmp_path / "replay"))
    target = "/v1/report/download?artifact_id=rpt_" + "0" * 64
    headers = _headers(method="GET", target=target, request_id="same-request")
    first = _client().get(target, headers=headers)
    second = _client().get(target, headers=headers)
    assert first.status_code == 404
    assert second.status_code == 401
    assert second.json()["detail"] == "request has already been used"


def test_auth_rejects_expired_timestamp(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("CRYPTO_AGENT_AUTH_SECRET", SECRET)
    monkeypatch.setenv("CRYPTO_AGENT_AUTH_REPLAY_ROOT", str(tmp_path / "replay"))
    target = "/v1/report/download?artifact_id=rpt_" + "0" * 64
    response = _client().get(target, headers=_headers(method="GET", target=target, timestamp=int(time.time()) - 301))
    assert response.status_code == 401
    assert response.json()["detail"] == "authentication timestamp is outside allowed skew"


def test_auth_signature_covers_query_string(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("CRYPTO_AGENT_AUTH_SECRET", SECRET)
    monkeypatch.setenv("CRYPTO_AGENT_AUTH_REPLAY_ROOT", str(tmp_path / "replay"))
    signed_target = "/v1/report/download?artifact_id=rpt_" + "0" * 64
    changed_target = "/v1/report/download?artifact_id=rpt_" + "1" * 64
    response = _client().get(changed_target, headers=_headers(method="GET", target=signed_target))
    assert response.status_code == 401
    assert response.json()["detail"] == "invalid request signature"
