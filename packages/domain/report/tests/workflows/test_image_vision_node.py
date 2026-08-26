from __future__ import annotations

from types import SimpleNamespace

import pytest

from crypto_agent_domain.report.workflows.image.nodes import vision_node
from crypto_agent_domain.report.tools.agent_tools.image_agent_tool.runtime import _visible_details


def test_get_file_bytes_uses_injected_http_client(monkeypatch) -> None:
    class FakeHttpClient:
        def __init__(self) -> None:
            self.calls = []

        def request_sync(self, method: str, url: str, **kwargs):
            self.calls.append((method, url, kwargs))
            return SimpleNamespace(status_code=200, content=b"image-bytes")

    fake_client = FakeHttpClient()
    monkeypatch.setattr(vision_node, "OPENWEBUI_BASE_URL", "https://openwebui.example")
    monkeypatch.setattr(vision_node, "OPENWEBUI_API_KEY", "test-token")

    content = vision_node.get_file_bytes(
        {"id": "file-1", "filename": "a.png"},
        http_client=fake_client,
    )

    assert content == b"image-bytes"
    assert fake_client.calls == [
        (
            "GET",
            "https://openwebui.example/api/v1/files/file-1/content",
            {"headers": {"Authorization": "Bearer test-token"}, "timeout": 60},
        )
    ]


def test_get_file_bytes_does_not_scan_undeclared_directories(monkeypatch) -> None:
    monkeypatch.setattr(vision_node, "OPENWEBUI_BASE_URL", "")
    monkeypatch.setattr(vision_node, "OPENWEBUI_API_KEY", "")
    monkeypatch.setattr(vision_node, "OPENWEBUI_BASE_API", "")
    monkeypatch.setattr(vision_node, "CRYPTO_AGENT_SECRET", "")

    with pytest.raises(ValueError, match="requires an OpenWebUI base URL"):
        vision_node.get_file_bytes({"id": "file-1", "filename": "same-name.png"})


def test_image_operation_controls_document_image_visibility() -> None:
    details = [{"source": "chat", "txt": "聊天图"}, {"source": "doc", "txt": "文档图"}]

    assert _visible_details(details, "analyze_chat") == [details[0]]
    assert _visible_details(details, "ingest_document") == []
    assert _visible_details(details, "extract_document") == details


def test_get_file_bytes_accepts_agent_secret_auth(monkeypatch) -> None:
    class FakeHttpClient:
        def __init__(self) -> None:
            self.headers = None

        def request_sync(self, method: str, url: str, **kwargs):
            self.headers = kwargs["headers"]
            return SimpleNamespace(status_code=200, content=b"image-bytes")

    client = FakeHttpClient()
    monkeypatch.setattr(vision_node, "OPENWEBUI_BASE_URL", "")
    monkeypatch.setattr(vision_node, "OPENWEBUI_API_KEY", "")
    monkeypatch.setattr(vision_node, "OPENWEBUI_BASE_API", "https://openwebui.example")
    monkeypatch.setattr(vision_node, "CRYPTO_AGENT_SECRET", "agent-secret")

    assert vision_node.get_file_bytes({"id": "file-1"}, client) == b"image-bytes"
    assert client.headers == {"X-Agent-Secret": "agent-secret"}
