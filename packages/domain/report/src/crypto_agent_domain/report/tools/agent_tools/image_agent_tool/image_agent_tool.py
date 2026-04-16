from __future__ import annotations

from typing import Any

from ...base import PermissionResult, ToolDef, ToolResult, ValidationResult, build_tool
from .constants import IMAGE_AGENT_MAX_RESULT_SIZE_CHARS, IMAGE_AGENT_TOOL_NAME
from .runtime import run_image_agent
from .types import ImageAgentInput, ImageAgentOutput


async def _validate_input(args: ImageAgentInput, _: dict[str, Any]) -> ValidationResult:
    if not args.thread_id or not str(args.thread_id).strip():
        return ValidationResult(
            ok=False,
            message="`thread_id` is required and cannot be empty.",
            error_code="VALIDATION_FAILED",
        )
    if args.thread_id in {"default_user", "default_thread"}:
        return ValidationResult(
            ok=False,
            message="`thread_id` cannot be a placeholder (default_user/default_thread). Please pass the real chat thread id.",
            error_code="VALIDATION_FAILED",
        )
    return ValidationResult(ok=True)


async def _check_permissions(_: ImageAgentInput, __: dict[str, Any]) -> PermissionResult:
    return PermissionResult(behavior="allow")


async def _call(
    args: ImageAgentInput,
    _: dict[str, Any],
    on_progress,
) -> ToolResult[ImageAgentOutput, dict[str, Any]]:
    output = await run_image_agent(args, on_progress=on_progress)
    return ToolResult(data=output)


async def _description(_: ImageAgentInput) -> str:
    return "Analyze and extract images from chat/file inputs with thread-level memory."


ImageAgentTool = build_tool(
    ToolDef[ImageAgentInput, ImageAgentOutput, dict[str, Any], dict[str, Any]](
        name=IMAGE_AGENT_TOOL_NAME,
        call=_call,
        description=_description,
        max_result_size_chars=IMAGE_AGENT_MAX_RESULT_SIZE_CHARS,
        is_read_only=lambda _: False,
        is_concurrency_safe=lambda _: False,
        validate_input=_validate_input,
        check_permissions=_check_permissions,
    )
)

