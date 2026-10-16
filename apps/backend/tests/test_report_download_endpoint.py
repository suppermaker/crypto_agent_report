from __future__ import annotations

import asyncio
import time
import uuid
from pathlib import Path
from urllib.parse import urlencode

from fastapi import FastAPI
from fastapi.testclient import TestClient

from crypto_agent_backend.api.auth import sign_request
from crypto_agent_backend.api.endpoints import router
from crypto_agent_domain.report.workflows.report_lifecycle.downloads import ReportDownloadRegistry


SECRET = "download-test-secret-with-32-bytes-minimum"


def _client() -> TestClient:
    app = FastAPI()
    app.include_router(router)
    return TestClient(app)


def _headers(target: str, *, tenant: str = "tenant-a", user: str = "user-a") -> dict[str, str]:
    timestamp = str(int(time.time()))
    request_id = uuid.uuid4().hex
    return {
        "x-ca-timestamp": timestamp,
        "x-ca-request-id": request_id,
        "x-ca-tenant-id": tenant,
        "x-ca-user-id": user,
        "x-ca-signature": sign_request(
            secret=SECRET,
            method="GET",
            path=target,
            timestamp=timestamp,
            request_id=request_id,
            tenant_id=tenant,
            user_id=user,
        ),
    }


def _register(root: Path, report_path: Path, *, tenant: str = "tenant-a", user: str = "user-a") -> str:
    async def run() -> str:
        artifact = await ReportDownloadRegistry(root).register_file(
            tenant_id=tenant,
            owner_user_id=user,
            thread_id="thread-a",
            report_id="report-a",
            version_id="version-a",
            path=str(report_path),
        )
        return artifact.artifact_id

    return asyncio.run(run())


def _configure(monkeypatch, tmp_path: Path) -> Path:
    runtime_root = tmp_path / "runtime"
    monkeypatch.setenv("CRYPTO_AGENT_AUTH_SECRET", SECRET)
    monkeypatch.setenv("CRYPTO_AGENT_AUTH_REPLAY_ROOT", str(tmp_path / "replay"))
    monkeypatch.setenv("CRYPTO_AGENT_REPORT_RUNTIME_ROOT", str(runtime_root))
    return runtime_root


def test_report_download_serves_registered_owner_artifact(tmp_path: Path, monkeypatch) -> None:
    runtime_root = _configure(monkeypatch, tmp_path)
    report_path = tmp_path / "crypto_report.docx"
    report_path.write_bytes(b"docx-bytes")
    artifact_id = _register(runtime_root, report_path)
    target = "/v1/report/download?" + urlencode({"artifact_id": artifact_id})

    response = _client().get(target, headers=_headers(target))

    assert response.status_code == 200
    assert response.content == b"docx-bytes"
    assert "crypto_report.docx" in response.headers["content-disposition"]


def test_report_download_rejects_different_authenticated_owner(tmp_path: Path, monkeypatch) -> None:
    runtime_root = _configure(monkeypatch, tmp_path)
    report_path = tmp_path / "crypto_report.docx"
    report_path.write_bytes(b"docx-bytes")
    artifact_id = _register(runtime_root, report_path)
    target = "/v1/report/download?" + urlencode({"artifact_id": artifact_id})

    response = _client().get(target, headers=_headers(target, user="user-b"))

    assert response.status_code == 403


def test_report_download_rejects_modified_registered_file(tmp_path: Path, monkeypatch) -> None:
    runtime_root = _configure(monkeypatch, tmp_path)
    report_path = tmp_path / "crypto_report.docx"
    report_path.write_bytes(b"original")
    artifact_id = _register(runtime_root, report_path)
    report_path.write_bytes(b"modified")
    target = "/v1/report/download?" + urlencode({"artifact_id": artifact_id})

    response = _client().get(target, headers=_headers(target))

    assert response.status_code == 409


def test_arbitrary_path_and_url_parameters_are_not_supported(tmp_path: Path, monkeypatch) -> None:
    _configure(monkeypatch, tmp_path)
    path_target = "/v1/report/download?" + urlencode({"path": str(tmp_path / "report.docx")})
    response = _client().get(path_target, headers=_headers(path_target))
    assert response.status_code == 422
    assert _client().get("/v1/report/download-url").status_code == 404
