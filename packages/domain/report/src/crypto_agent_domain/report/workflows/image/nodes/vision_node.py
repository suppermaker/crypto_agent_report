from __future__ import annotations

from types import SimpleNamespace
from typing import Any, Literal, cast

from langchain_core.callbacks.manager import adispatch_custom_event
from langchain_core.runnables import RunnableConfig

from crypto_agent_domain.report.integrations import ReportHttpClient, build_default_report_client_provider
from crypto_agent_domain.report.tools.agent_tools.image_agent_tool.runtime import run_image_agent
from crypto_agent_domain.report.tools.agent_tools.image_agent_tool.constants import (
    CRYPTO_AGENT_SECRET,
    OPENWEBUI_API_KEY,
    OPENWEBUI_BASE_API,
    OPENWEBUI_BASE_URL,
)
from crypto_agent_domain.report.tools.agent_tools.image_agent_tool.types import ImageAgentInput
from crypto_agent_domain.report.tools.agent_tools.image_agent_tool.utils import get_file_bytes as _get_file_bytes
from crypto_agent_domain.report.tools.sessions import build_report_image_session_store


def get_file_bytes(
    file_info: dict[str, Any],
    http_client: ReportHttpClient | None = None,
    *,
    allowed_roots: list[str] | None = None,
) -> bytes:
    """Compatibility entrypoint backed by the single image attachment resolver."""
    return _get_file_bytes(
        file_info,
        http_client,
        openwebui_base_url=OPENWEBUI_BASE_URL or OPENWEBUI_BASE_API,
        openwebui_api_key=OPENWEBUI_API_KEY,
        agent_secret=CRYPTO_AGENT_SECRET,
        allowed_roots=allowed_roots,
    )


def _last_message(state: dict[str, Any]) -> tuple[str, Any]:
    messages = state.get("messages") or []
    if not messages:
        return "", None
    message = messages[-1]
    content = message.get("content") if isinstance(message, dict) else getattr(message, "content", None)
    if isinstance(content, str):
        return content, content
    return "", content


def _file_records(value: Any) -> list[dict[str, Any]]:
    if isinstance(value, dict):
        value = value.get("files", [])
    if not isinstance(value, list):
        return []
    return [item for item in value if isinstance(item, dict)]


async def vision_node(state: dict[str, Any], config: RunnableConfig) -> dict[str, Any]:
    """Adapt the image subgraph state to the canonical image-agent runtime."""
    configurable = config.get("configurable", {})
    thread_id = str(configurable.get("logical_thread_id") or configurable.get("thread_id") or "").strip()
    tenant_id = str(configurable.get("tenant_id") or "").strip()
    user_id = str(configurable.get("user_id") or configurable.get("owner_user_id") or "").strip()
    if not thread_id or thread_id in {"default_user", "default_thread"}:
        raise ValueError("a non-placeholder thread_id is required for image workflow session isolation")
    if not tenant_id or not user_id:
        raise ValueError("tenant_id and user_id are required for image workflow session isolation")

    message, message_content = _last_message(state)
    output = await run_image_agent(
        ImageAgentInput(
            message=message,
            message_content=message_content,
            thread_id=thread_id,
            file_list=_file_records(state.get("file_list")),
            file_content=_file_records(state.get("file_content")),
            operation=cast(
                Literal["analyze_chat", "ingest_document", "extract_document"],
                str(state.get("image_operation") or "analyze_chat"),
            ),
            force_extract_mode=bool(state.get("image_extract_mode", False)),
        ),
        session_store=build_report_image_session_store(),
        http_client=build_default_report_client_provider().http,
        allowed_roots=[str(root) for root in config.get("configurable", {}).get("allowed_roots", [])],
        tenant_id=tenant_id,
        user_id=user_id,
    )
    if output.visible_count:
        await adispatch_custom_event(
            "content::custom",
            {"chunk": SimpleNamespace(content=output.summary)},
            config=config,
        )
    return {"report_images": output.report_images}
