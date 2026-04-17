import os
import json
from typing import Annotated, Any

from langchain.tools import tool
from langchain_core.runnables import RunnableConfig
from langgraph.config import get_config
from langgraph.prebuilt import InjectedState

from ...tools import FileReadInput, FileReadTool, ImageAgentInput, ImageAgentTool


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
    args = FileReadInput(path=path, offset=offset, limit=limit, encoding=encoding)
    context = {"allowed_roots": [os.getcwd()]}

    validation = await FileReadTool.validate_input(args, context)
    if not validation.ok:
        return f"[validation_error] {validation.message}"

    permission = await FileReadTool.check_permissions(args, context)
    if permission.behavior != "allow":
        return f"[permission_{permission.behavior}] {permission.message}"

    result = await FileReadTool.call(args, context)
    payload = result.data

    return (
        f"path={payload.path}\n"
        f"line_range={payload.start_line}-{payload.end_line}\n"
        f"total_lines={payload.total_lines}\n"
        f"truncated={payload.truncated}\n\n"
        f"{payload.content}"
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
    def _extract_state_last_user_content(runtime_state: dict[str, Any] | None) -> object | None:
        if not isinstance(runtime_state, dict):
            return None
        messages = runtime_state.get("messages")
        if not isinstance(messages, list):
            return None
        for msg in reversed(messages):
            role = getattr(msg, "type", None) or getattr(msg, "role", None)
            if role in ("human", "user"):
                return getattr(msg, "content", None)
            if isinstance(msg, dict) and msg.get("role") == "user":
                return msg.get("content")
        return None

    def _extract_file_items_from_message_content(value: object) -> list[dict[str, Any]]:
        if not isinstance(value, list):
            return []
        output: list[dict[str, Any]] = []
        for item in value:
            if not isinstance(item, dict):
                continue
            if item.get("type") != "file":
                continue
            file_id = item.get("id")
            filename = item.get("name") or item.get("filename")
            if file_id or filename:
                output.append({"id": file_id, "filename": filename, **item})
        return output

    def _normalize_file_items(value: object) -> list[dict[str, Any]]:
        if value is None:
            return []
        parsed = value
        if isinstance(value, str):
            try:
                parsed = json.loads(value)
            except Exception:
                return []
        if isinstance(parsed, dict):
            if isinstance(parsed.get("files"), list):
                parsed = parsed["files"]
            else:
                return []
        if not isinstance(parsed, list):
            return []
        output: list[dict[str, Any]] = []
        for item in parsed:
            if isinstance(item, dict):
                output.append(item)
        return output

    runtime_config = config
    if not runtime_config:
        try:
            runtime_config = get_config()
        except RuntimeError:
            runtime_config = None

    configurable = (runtime_config or {}).get("configurable", {})
    runtime_thread_id = configurable.get("thread_id")
    runtime_message_content = configurable.get("message_content")
    runtime_file_list = configurable.get("file_list")
    runtime_file_content = configurable.get("file_content")
    state_message_content = _extract_state_last_user_content(state)
    state_file_list = state.get("file_list") if isinstance(state, dict) else None
    state_file_content = state.get("file_content") if isinstance(state, dict) else None

    # thread_id must come from RunnableConfig.configurable.
    effective_thread_id = runtime_thread_id
    effective_message_content = (
        message_content
        if message_content is not None
        else (runtime_message_content if runtime_message_content is not None else state_message_content)
    )
    effective_file_list = (
        file_list
        if file_list is not None
        else (runtime_file_list if runtime_file_list is not None else state_file_list)
    )
    effective_file_content = (
        file_content
        if file_content is not None
        else (runtime_file_content if runtime_file_content is not None else state_file_content)
    )
    normalized_file_list = _normalize_file_items(effective_file_list) or _extract_file_items_from_message_content(
        effective_message_content
    )
    normalized_file_content = _normalize_file_items(effective_file_content)
    # print(
    #     "[orchestrator.run_image_agent_tool] resolved inputs:",
    #     {
    #         "thread_id": effective_thread_id,
    #         "thread_id_source": "configurable" if runtime_thread_id else "missing",
    #         "config_source": "arg" if config else ("context" if runtime_config else "missing"),
    #         "message_content_source": (
    #             "tool_arg"
    #             if message_content is not None
    #             else (
    #                 "configurable"
    #                 if runtime_message_content is not None
    #                 else ("state" if state_message_content is not None else "missing")
    #             )
    #         ),
    #         "file_list_source": (
    #             "tool_arg"
    #             if file_list is not None
    #             else (
    #                 "configurable"
    #                 if runtime_file_list is not None
    #                 else ("state" if state_file_list is not None else "missing")
    #             )
    #         ),
    #         "file_content_source": (
    #             "tool_arg"
    #             if file_content is not None
    #             else (
    #                 "configurable"
    #                 if runtime_file_content is not None
    #                 else ("state" if state_file_content is not None else "missing")
    #             )
    #         ),
    #         "state_has_messages": bool(state.get("messages")) if isinstance(state, dict) else False,
    #         "file_list_count": len(normalized_file_list),
    #         "file_content_count": len(normalized_file_content),
    #         "has_message_content": effective_message_content is not None,
    #         "force_extract_mode": force_extract_mode,
    #     },
    # )

    args = ImageAgentInput(
        message=message,
        thread_id=effective_thread_id,
        force_extract_mode=force_extract_mode,
        message_content=effective_message_content,
        file_list=normalized_file_list,
        file_content=normalized_file_content,
    )
    context = {"allowed_roots": [os.getcwd()]}

    validation = await ImageAgentTool.validate_input(args, context)
    if not validation.ok:
        return f"[validation_error] {validation.message}"

    permission = await ImageAgentTool.check_permissions(args, context)
    if permission.behavior != "allow":
        return f"[permission_{permission.behavior}] {permission.message}"

    result = await ImageAgentTool.call(args, context)
    payload = result.data
    # print(
    #     "[orchestrator.run_image_agent_tool] tool output:",
    #     {
    #         "thread_id": payload.thread_id,
    #         "extract_mode": payload.extract_mode,
    #         "analyzed_count": payload.analyzed_count,
    #         "visible_count": payload.visible_count,
    #         "session_file": payload.session_file,
    #     },
    # )
    return (
        f"thread_id={payload.thread_id}\n"
        f"extract_mode={payload.extract_mode}\n"
        f"analyzed_count={payload.analyzed_count}\n"
        f"visible_count={payload.visible_count}\n"
        f"file_list_count={len(normalized_file_list)}\n"
        f"file_content_count={len(normalized_file_content)}\n"
        f"session_file={payload.session_file}\n\n"
        f"{payload.summary}"
    )


@tool
def finish() -> str:
    """
    当编排任务已完成时调用。
    """
    return "orchestrator task completed."

