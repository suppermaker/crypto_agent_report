from __future__ import annotations

import asyncio
from types import SimpleNamespace

import pytest

from crypto_agent_domain.report.workflows.image.nodes import vision_node
from crypto_agent_domain.report.tools.agent_tools.image_agent_tool import runtime as image_runtime
from crypto_agent_domain.report.tools.agent_tools.image_agent_tool.runtime import _visible_details
from crypto_agent_domain.report.tools.agent_tools.image_agent_tool.types import ImageAgentInput
from crypto_agent_domain.report.tools.agent_tools.image_agent_tool.utils import get_file_bytes as get_tool_file_bytes
from crypto_agent_domain.report.tools.sessions import FileSessionStore, scoped_image_session_key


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


def test_get_file_bytes_rejects_local_path_outside_allowed_roots(tmp_path) -> None:
    allowed = tmp_path / "allowed"
    allowed.mkdir()
    outside = tmp_path / "outside.png"
    outside.write_bytes(b"image")

    with pytest.raises(PermissionError, match="outside allowed roots"):
        get_tool_file_bytes({"path": str(outside)}, allowed_roots=[str(allowed)])


def test_get_file_bytes_allows_declared_local_path_inside_allowed_roots(tmp_path) -> None:
    allowed = tmp_path / "allowed"
    allowed.mkdir()
    image = allowed / "inside.png"
    image.write_bytes(b"image")

    assert get_tool_file_bytes({"path": str(image)}, allowed_roots=[str(allowed)]) == b"image"


def test_image_runtime_concurrent_updates_do_not_lose_images(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(image_runtime, "extract_all_images_from_message", lambda content: [str(content)])
    monkeypatch.setattr(
        image_runtime,
        "call_qwen_vl",
        lambda image: {
            "target_variable": "var_2_2_images",
            "description": f"description-{image}",
            "category_name": "network",
            "structured_data": {},
        },
    )
    monkeypatch.setattr(image_runtime, "get_visual_fingerprint", lambda image: f"hash-{image}")
    store = FileSessionStore(tmp_path)

    async def run() -> None:
        await asyncio.gather(
            image_runtime.run_image_agent(
                ImageAgentInput(thread_id="thread-1", message_content="image-a"),
                session_store=store,
                tenant_id="tenant-a",
                user_id="user-a",
            ),
            image_runtime.run_image_agent(
                ImageAgentInput(thread_id="thread-1", message_content="image-b"),
                session_store=store,
                tenant_id="tenant-a",
                user_id="user-a",
            ),
        )

    asyncio.run(run())
    session = asyncio.run(store.load(scoped_image_session_key("tenant-a", "user-a", "thread-1")))
    assert {item["img"] for item in session["var_2_2_images"]} == {"image-a", "image-b"}
    assert set(session["_meta"]["visual_hashes"]) == {"hash-image-a", "hash-image-b"}
