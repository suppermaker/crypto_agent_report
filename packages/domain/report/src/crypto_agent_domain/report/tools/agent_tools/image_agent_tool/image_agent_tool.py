from __future__ import annotations

from dataclasses import replace
from typing import Any

from ...base import PermissionResult, ToolResult, ValidationResult
from ...core import BaseTool, ToolExecutionContext, ToolExposure
from crypto_agent_domain.report.integrations import build_default_report_client_provider
from ...sessions import build_report_image_session_store
from .constants import IMAGE_AGENT_MAX_RESULT_SIZE_CHARS, IMAGE_AGENT_TOOL_NAME
from .runtime import run_image_agent
from .types import ImageAgentInput, ImageAgentOutput


class ImageAgentToolImpl(BaseTool[ImageAgentInput, ImageAgentOutput]):
    """图片理解工具：负责会话隔离校验，并委托 runtime 完成图片提取与分析。"""

    name = IMAGE_AGENT_TOOL_NAME
    description = "Analyze and extract images from chat/file inputs with thread-level memory."
    input_model = ImageAgentInput
    output_model = ImageAgentOutput
    exposure = ToolExposure.LLM_PUBLIC
    max_result_size_chars = IMAGE_AGENT_MAX_RESULT_SIZE_CHARS
    is_read_only = False
    is_concurrency_safe = False
    is_destructive = False

    async def validate_input(
        self,
        args: ImageAgentInput,
        context: ToolExecutionContext | dict[str, Any],
    ) -> ValidationResult:
        """校验会话隔离所需的 thread_id 参数。"""
        typed_context = ToolExecutionContext.from_mapping(context)
        if not typed_context.thread_id or not str(typed_context.thread_id).strip():
            return ValidationResult(
                ok=False,
                message="`thread_id` is required and cannot be empty.",
                error_code="VALIDATION_FAILED",
            )
        if typed_context.thread_id in {"default_user", "default_thread"}:
            return ValidationResult(
                ok=False,
                message="`thread_id` cannot be a placeholder (default_user/default_thread). Please pass the real chat thread id.",
                error_code="VALIDATION_FAILED",
            )
        if not typed_context.tenant_id or not typed_context.user_id:
            return ValidationResult(
                ok=False,
                message="trusted tenant_id and user_id are required for image session isolation.",
                error_code="VALIDATION_FAILED",
            )
        return ValidationResult(ok=True)

    async def check_permissions(
        self,
        args: ImageAgentInput,
        context: ToolExecutionContext | dict[str, Any],
    ) -> PermissionResult:
        """当前工作流对调用方默认放行。"""
        _ = args
        _ = context
        return PermissionResult(behavior="allow")

    async def execute(
        self,
        args: ImageAgentInput,
        context: ToolExecutionContext,
    ) -> ToolResult[ImageAgentOutput, ToolExecutionContext]:
        """使用上下文中的 session store 执行图片 runtime。"""
        session_store = context.session_store or build_report_image_session_store()
        runtime = context.runtime or build_default_report_client_provider()
        trusted_args = replace(args, thread_id=context.thread_id)
        output = await run_image_agent(
            trusted_args,
            session_store=session_store,
            http_client=runtime.http,
            allowed_roots=context.allowed_roots,
            tenant_id=context.tenant_id,
            user_id=context.user_id,
        )
        return ToolResult(data=output)

    async def call(
        self,
        args: ImageAgentInput,
        context: ToolExecutionContext | dict[str, Any],
        on_progress=None,
    ) -> ToolResult[ImageAgentOutput, ToolExecutionContext]:
        typed_context = ToolExecutionContext.from_mapping(context)
        session_store = typed_context.session_store or build_report_image_session_store()
        runtime = typed_context.runtime or build_default_report_client_provider()
        trusted_args = replace(args, thread_id=typed_context.thread_id)
        output = await run_image_agent(
            trusted_args,
            on_progress=on_progress,
            session_store=session_store,
            http_client=runtime.http,
            allowed_roots=typed_context.allowed_roots,
            tenant_id=typed_context.tenant_id,
            user_id=typed_context.user_id,
        )
        return ToolResult(data=output)

    def format_result(
        self,
        args: ImageAgentInput,
        result: ToolResult[ImageAgentOutput, ToolExecutionContext],
        context: ToolExecutionContext,
    ) -> str:
        """输出稳定的 orchestrator 文本，同时保留结构化 result.data。"""
        _ = args
        file_list_count = len(context.file_list)
        file_content_count = len(context.file_content)
        payload = result.data
        return (
            f"thread_id={payload.thread_id}\n"
            f"extract_mode={payload.extract_mode}\n"
            f"analyzed_count={payload.analyzed_count}\n"
            f"visible_count={payload.visible_count}\n"
            f"file_list_count={file_list_count}\n"
            f"file_content_count={file_content_count}\n"
            f"session_file={payload.session_file}\n\n"
            f"{payload.summary}"
        )

    async def description_for(self, _: ImageAgentInput) -> str:
        return self.description


# 供 orchestrator 和 ToolRegistry 调用的工具注册入口。
ImageAgentTool = ImageAgentToolImpl()
ImageAgentToolClass = ImageAgentToolImpl
