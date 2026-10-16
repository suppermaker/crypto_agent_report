from __future__ import annotations

import json
import os
from abc import ABC, abstractmethod
from typing import Any

from langchain_core.runnables import RunnableConfig

from .context import ToolExecutionContext


class ContextProvider(ABC):
    """把框架运行态转换为 ToolExecutionContext 的抽象入口。"""

    @abstractmethod
    async def build_context(
        self,
        config: RunnableConfig | dict[str, Any] | None,
        state: dict[str, Any] | None,
        params: dict[str, Any] | None = None,
    ) -> ToolExecutionContext:
        raise NotImplementedError


class DefaultOrchestratorContextProvider(ContextProvider):
    """从 LangGraph state 和 RunnableConfig 构建 ToolExecutionContext。

    orchestrator 包装层可能只传入部分参数。这里集中处理消息内容、
    附件列表、config 值和上下文快照，避免每个工具重复实现解析逻辑。
    """

    async def build_context(
        self,
        config: RunnableConfig | dict[str, Any] | None,
        state: dict[str, Any] | None,
        params: dict[str, Any] | None = None,
    ) -> ToolExecutionContext:
        """集中抽取 config/state/tool 参数，形成工具系统唯一上下文对象。"""
        runtime_config = config or {}
        configurable = runtime_config.get("configurable", {}) if isinstance(runtime_config, dict) else {}
        runtime_state = state or {}
        runtime_params = params or {}
        message_content = self._first_present(
            runtime_params.get("message_content"),
            configurable.get("message_content"),
            self._extract_state_last_user_content(runtime_state),
        )
        file_list = self._normalize_file_items(
            self._first_present(runtime_params.get("file_list"), configurable.get("file_list"), runtime_state.get("file_list"))
        )
        if not file_list:
            file_list = self._extract_file_items_from_message_content(message_content)
        file_content = self._normalize_file_items(
            self._first_present(
                runtime_params.get("file_content"),
                configurable.get("file_content"),
                runtime_state.get("file_content"),
            )
        )
        thread_id = self._first_present(
            configurable.get("thread_id"),
            runtime_state.get("thread_id"),
        )
        context_snapshot = {}
        ctx_buffer = runtime_state.get("ctx_buffer")
        section_task = runtime_params.get("section_task") or runtime_state.get("section_task")
        if not section_task and runtime_state.get("current_chapter_id"):
            section_task = {
                "chapter_id": runtime_state.get("current_chapter_id"),
                "prompt": runtime_params.get("prompt", ""),
            }
        if not ctx_buffer and section_task:
            from crypto_agent_domain.report.workflows.report_lifecycle.context import build_ctx_buffer

            ctx_buffer = build_ctx_buffer(
                runtime_state,
                section_task,
                prev_chapter_id=runtime_params.get("prev_chapter_id") or runtime_state.get("prev_chapter_id"),
            )
        if ctx_buffer:
            context_snapshot["ctx_buffer"] = ctx_buffer
        return ToolExecutionContext(
            tenant_id=self._first_present(configurable.get("tenant_id"), runtime_state.get("tenant_id")),
            thread_id=thread_id,
            report_id=self._first_present(configurable.get("report_id"), runtime_state.get("active_report_id"), runtime_state.get("report_id")),
            version_id=self._first_present(configurable.get("version_id"), runtime_state.get("active_version_id")),
            user_id=self._first_present(configurable.get("user_id"), runtime_state.get("owner_user_id"), runtime_state.get("user_id")),
            allowed_roots=[os.getcwd()],
            message_content=message_content,
            file_list=file_list,
            file_content=file_content,
            state=runtime_state,
            configurable=dict(configurable),
            context_snapshot=context_snapshot,
        )

    def hydrate_args(self, tool_name: str, raw_args: dict[str, Any], context: ToolExecutionContext) -> dict[str, Any]:
        """上下文构造完成后，按工具协议补齐必要运行时参数。

        水合范围只限 thread_id、消息附件等框架运行态值；业务默认值应放在
        工具实现或输入模型中。
        """
        args = dict(raw_args)
        if tool_name == "image_agent_tool":
            args["thread_id"] = context.thread_id
            args["message_content"] = args.get("message_content", context.message_content)
            args["file_list"] = args.get("file_list") or [item.model_dump(mode="python") for item in context.file_list]
            args["file_content"] = args.get("file_content") or [
                item.model_dump(mode="python") for item in context.file_content
            ]
        return args

    @staticmethod
    def _first_present(*values: Any) -> Any:
        for value in values:
            if value is not None:
                return value
        return None

    @staticmethod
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

    @staticmethod
    def _extract_file_items_from_message_content(value: object) -> list[dict[str, Any]]:
        if not isinstance(value, list):
            return []
        output: list[dict[str, Any]] = []
        for item in value:
            if not isinstance(item, dict) or item.get("type") != "file":
                continue
            file_id = item.get("id")
            filename = item.get("name") or item.get("filename")
            if file_id or filename:
                output.append({"id": file_id, "filename": filename, **item})
        return output

    @staticmethod
    def _normalize_file_items(value: object) -> list[dict[str, Any]]:
        if value is None:
            return []
        parsed = value
        if isinstance(value, str):
            try:
                parsed = json.loads(value)
            except json.JSONDecodeError:
                return []
        if isinstance(parsed, dict):
            if isinstance(parsed.get("files"), list):
                parsed = parsed["files"]
            else:
                parsed = [parsed]
        if not isinstance(parsed, list):
            return []
        output: list[dict[str, Any]] = []
        for item in parsed:
            if not isinstance(item, dict):
                continue
            normalized = dict(item)
            filename = normalized.get("filename") or normalized.get("name") or normalized.get("file_name")
            if filename is not None:
                normalized["filename"] = str(filename)
                normalized["name"] = str(filename)
            content = normalized.get("content")
            if content is None:
                content = normalized.get("file_content")
            if content is not None:
                normalized["content"] = str(content)
            normalized.pop("file_name", None)
            normalized.pop("file_content", None)
            if normalized.get("id") or normalized.get("filename") or normalized.get("content"):
                output.append(normalized)
        return output
