from __future__ import annotations

from pathlib import Path
from typing import Any

from crypto_agent_domain.report.tools.base import ToolResult
from crypto_agent_domain.report.tools.core.base import BaseTool
from crypto_agent_domain.report.tools.core.context import ToolExecutionContext
from crypto_agent_domain.report.tools.core.enums import ToolExposure
from crypto_agent_domain.report.tools.sessions import (
    FileSessionStore,
    ToolSessionStore,
    default_report_image_session_dir,
    scoped_image_session_key,
)
from .types import ImageSessionReadInput, ImageSessionReadOutput


class ImageSessionReadToolImpl(BaseTool[ImageSessionReadInput, ImageSessionReadOutput]):
    """writer 图片 session 读取工具：从 ToolSessionStore 中生成图片说明上下文。"""

    name = "image_session_read"
    description = "Read image session data and render writer picture context."
    input_model = ImageSessionReadInput
    output_model = ImageSessionReadOutput
    exposure = ToolExposure.INTERNAL_ONLY
    is_read_only = True
    is_concurrency_safe = True
    is_destructive = False

    async def execute(
        self,
        args: ImageSessionReadInput,
        context: ToolExecutionContext,
    ) -> ToolResult[ImageSessionReadOutput, ToolExecutionContext]:
        """通过 ToolSessionStore 读取图片 session 并渲染上下文。"""
        store = context.session_store or FileSessionStore(default_image_session_dir())
        if not context.tenant_id or not context.user_id or not context.thread_id:
            raise ValueError("trusted tenant_id, user_id and thread_id are required for image session access")
        if args.thread_id != context.thread_id:
            raise ValueError("thread_id must match the trusted execution context")
        session_data = await store.load(scoped_image_session_key(context.tenant_id, context.user_id, context.thread_id))
        context_text, matched_vars = build_pictures_context_from_session(session_data, args.picture_vars)
        return ToolResult(data=ImageSessionReadOutput(context_text=context_text, matched_vars=matched_vars))

    def format_result(
        self,
        args: ImageSessionReadInput,
        result: ToolResult[ImageSessionReadOutput, ToolExecutionContext],
        context: ToolExecutionContext,
    ) -> str:
        """内部工具文本输出只呈现匹配规模。"""
        _ = args
        _ = context
        return f"matched_vars={len(result.data.matched_vars)}\ncontext_chars={len(result.data.context_text)}"


def default_image_session_dir() -> Path:
    """Return the runtime-owned image session directory."""
    return default_report_image_session_dir()


def session_key(thread_id: str) -> str:
    """把 thread_id 映射为 FileSessionStore 逻辑 key。"""
    raise ValueError("session_key requires trusted tenant/user identity; use scoped_image_session_key")


def build_pictures_context_from_session(
    session_data: dict[str, Any],
    picture_vars: list[str],
) -> tuple[str, list[str]]:
    """从图片 session 数据中提取 display_title，渲染给 writer 使用的上下文。"""
    if not picture_vars or not isinstance(session_data, dict) or not session_data:
        return "", []

    lines: list[str] = []
    matched_vars: list[str] = []
    for var_name in picture_vars:
        images = session_data.get(var_name)
        if not isinstance(images, list) or not images:
            continue
        titles = [
            item.get("display_title")
            for item in images
            if isinstance(item, dict) and isinstance(item.get("display_title"), str) and item.get("display_title").strip()
        ]
        if not titles:
            continue
        matched_vars.append(var_name)
        lines.append("【图片说明】")
        for title in titles:
            lines.append(f"图片序号：{title}")
        lines.append("")
    return "\n".join(lines), matched_vars


ImageSessionReadTool = ImageSessionReadToolImpl()
ImageSessionReadToolClass = ImageSessionReadToolImpl
