from __future__ import annotations

import json
from typing import Annotated

from langchain.tools import tool
from langchain_core.runnables import RunnableConfig
from langgraph.config import get_config
from langgraph.prebuilt import InjectedState
from crypto_agent_domain.report.integrations.postgres_writer_store import load_writer_chapter
from crypto_agent_domain.report.tools.sessions import physical_session_key
from .runtime_config import _build_lifecycle_store, _configurable, _lifecycle_runtime_config, _writer_database_url

from ...tools import (
    FileReadTool,
    ImageAgentTool,
    ToolExecutionError,
    ToolPermissionError,
    ToolValidationError,
    build_default_orchestrator_adapter,
)

_TOOL_ADAPTER = build_default_orchestrator_adapter()


async def _execute_orchestrator_tool(
    tool_name: str,
    raw_args: dict,
    *,
    state: dict | None = None,
    config: RunnableConfig | None = None,
) -> str:
    runtime_config = config
    if not runtime_config:
        try:
            runtime_config = get_config()
        except RuntimeError:
            runtime_config = None
    try:
        executed = await _TOOL_ADAPTER.execute(tool_name, raw_args, config=runtime_config, state=state)
        return executed.formatted
    except ToolValidationError as exc:
        return f"[validation_error] {exc}"
    except ToolPermissionError as exc:
        return f"[permission_deny] {exc}"
    except ToolExecutionError as exc:
        return f"[execution_error] {exc}"
    except (FileNotFoundError, IsADirectoryError, OSError, UnicodeDecodeError) as exc:
        return f"[execution_error] {exc}"


@tool
async def read_local_file(
    path: str,
    offset: int | None = None,
    limit: int | None = None,
    encoding: str = "utf-8",
) -> str:
    """
    读取本地工作目录中的文件内容，支持按行分页与 docx 文档（含表格）提取。
    注意：该工具不用于 OpenWebUI 附件读取；附件场景请调用 run_image_agent_tool。
    """
    return await _execute_orchestrator_tool(
        FileReadTool.name,
        {"path": path, "offset": offset, "limit": limit, "encoding": encoding},
    )


@tool
async def run_image_agent_tool(
    message: str = "",
    force_extract_mode: bool | None = None,
    message_content: object | None = None,
    file_list: object | None = None,
    file_content: object | None = None,
    state: Annotated[dict, InjectedState] = None,
    config: RunnableConfig | None = None,
) -> str:
    """
    运行图像理解工具：提取并分析聊天图片/文档图片，返回分类与摘要。
    """
    return await _execute_orchestrator_tool(
        ImageAgentTool.name,
        {
            "message": message,
            "force_extract_mode": force_extract_mode,
            "message_content": message_content,
            "file_list": file_list,
            "file_content": file_content,
        },
        state=state,
        config=config,
    )


@tool
async def read_published_report_chapter(
    chapter_id: str | None = None,
    offset: int = 0,
    state: Annotated[dict, InjectedState] = None,
    config: RunnableConfig | None = None,
) -> dict:
    """查询已发布的 PostgreSQL 报告。省略章节 ID 列出目录，指定章节后可用 next_offset 继续读取。"""
    runtime = _lifecycle_runtime_config(state or {}, config)
    cfg = _configurable(runtime)
    session = await _build_lifecycle_store(runtime).load_session(cfg.get("thread_id"), cfg.get("user_id"))
    artifact = session.report_index.get(session.active_version_id or "")
    if artifact is None or not artifact.writer_run_id:
        raise ValueError("Current session has no published PostgreSQL report")
    if chapter_id is None:
        return {
            "version_id": artifact.version_id,
            "chapters": {key: chapter.title for key, chapter in artifact.section_index.items()},
        }
    if chapter_id not in artifact.section_index:
        raise ValueError(f"Chapter is absent from the published report: {chapter_id}")
    if offset < 0:
        raise ValueError("Report chapter offset must be nonnegative")
    dsn = _writer_database_url()
    if dsn is None:
        raise RuntimeError("A database connection is required to read the published report")
    namespace_id = physical_session_key("report-writer", cfg.get("tenant_id"), session.owner_user_id, session.thread_id)
    content = await load_writer_chapter(dsn, namespace_id, artifact.writer_run_id, chapter_id)
    text = json.dumps(content, ensure_ascii=False)
    end = offset + 3600
    return {
        "version_id": artifact.version_id,
        "chapter_id": chapter_id,
        "content": text[offset:end],
        "next_offset": end if end < len(text) else None,
    }


@tool
def finish() -> str:
    """
    当编排任务已完成时调用。
    """
    return "orchestrator task completed."
