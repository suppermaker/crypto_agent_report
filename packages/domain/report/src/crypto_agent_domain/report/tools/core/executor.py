from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from ..base import ToolResult
from .context import ToolExecutionContext
from .errors import ToolFormattingError, ToolPermissionError, ToolValidationError
from .registry import ToolRegistry


@dataclass(frozen=True)
class ExecutedToolCall:
    """executor 的标准输出，同时保留结构化数据和渲染文本。"""

    tool_name: str
    args: Any
    result: ToolResult[Any, ToolExecutionContext]
    formatted: str
    metadata: dict[str, Any] = field(default_factory=dict)


class ToolExecutor:
    """已注册工具的唯一执行入口。

    这里固定工具执行顺序。调用方不应绕过它自行做校验或权限检查，
    否则 orchestrator 与 workflow 节点的工具行为会分叉。
    """

    def __init__(self, registry: ToolRegistry) -> None:
        self.registry = registry

    async def execute(
        self,
        tool_name: str,
        raw_args: dict[str, Any] | Any,
        context: ToolExecutionContext | dict[str, Any] | None,
    ) -> ExecutedToolCall:
        """按查找、构造、校验、权限、执行、格式化的固定链路运行工具。"""
        tool = self.registry.get_tool(tool_name)
        typed_context = ToolExecutionContext.from_mapping(context)
        args = tool.coerce_input(raw_args)

        validation = await tool.validate_input(args, typed_context)
        if not validation.ok:
            raise ToolValidationError(validation.message or f"{tool_name} input validation failed.")

        permission = await tool.check_permissions(args, typed_context)
        if permission.behavior != "allow":
            raise ToolPermissionError(permission.message or f"{tool_name} permission denied.")

        result = await tool.execute(args, typed_context)
        try:
            formatted = tool.format_result(args, result, typed_context)
        except Exception as exc:
            raise ToolFormattingError(str(exc)) from exc
        if len(formatted) > tool.max_result_size_chars:
            raise ToolFormattingError(
                f"{tool_name} formatted result exceeds max_result_size_chars="
                f"{tool.max_result_size_chars}"
            )
        return ExecutedToolCall(tool_name=tool_name, args=args, result=result, formatted=formatted)
