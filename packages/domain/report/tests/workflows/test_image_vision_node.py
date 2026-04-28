from __future__ import annotations

from types import SimpleNamespace

from crypto_agent_domain.report.workflows.image.nodes import vision_node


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
