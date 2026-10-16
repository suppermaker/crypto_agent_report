from __future__ import annotations

import asyncio
import dataclasses
import hashlib
import json
from dataclasses import dataclass, field
from typing import Any

from pydantic import BaseModel

from ..base import ToolResult
from .context import ToolExecutionContext
from .errors import (
    ToolBudgetExceededError,
    ToolFormattingError,
    ToolPermissionError,
    ToolTimeoutError,
    ToolValidationError,
)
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
        self._call_counts: dict[tuple[str, str, str, str], int] = {}
        self._completed_calls: dict[str, ExecutedToolCall] = {}
        self._locks: dict[str, asyncio.Lock] = {}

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

        scope = _execution_scope(typed_context)
        call_count = self._call_counts.get(scope, 0) + 1
        if typed_context.max_tool_calls is not None and call_count > typed_context.max_tool_calls:
            raise ToolBudgetExceededError(
                f"tool call budget exceeded: {call_count} > {typed_context.max_tool_calls}"
            )
        self._call_counts[scope] = call_count

        cache_key = _call_key(tool_name, args, typed_context)
        cacheable = tool.is_read_only or bool(typed_context.idempotency_key)
        lock = self._locks.setdefault(cache_key, asyncio.Lock())
        async with lock:
            cached = self._completed_calls.get(cache_key) if cacheable else None
            if cached is not None:
                return dataclasses.replace(
                    cached,
                    metadata={**cached.metadata, "call_count": call_count, "cache_hit": True},
                )
            try:
                if typed_context.tool_timeout_seconds is None:
                    result = await tool.execute(args, typed_context)
                else:
                    result = await asyncio.wait_for(
                        tool.execute(args, typed_context),
                        timeout=typed_context.tool_timeout_seconds,
                    )
            except TimeoutError as exc:
                raise ToolTimeoutError(
                    f"{tool_name} exceeded timeout={typed_context.tool_timeout_seconds}"
                ) from exc
            try:
                formatted = tool.format_result(args, result, typed_context)
            except Exception as exc:
                raise ToolFormattingError(str(exc)) from exc
            if len(formatted) > tool.max_result_size_chars:
                raise ToolFormattingError(
                    f"{tool_name} formatted result exceeds max_result_size_chars="
                    f"{tool.max_result_size_chars}"
                )
            executed = ExecutedToolCall(
                tool_name=tool_name,
                args=args,
                result=result,
                formatted=formatted,
                metadata={"call_count": call_count, "cache_hit": False},
            )
            if cacheable:
                self._completed_calls[cache_key] = executed
            return executed


def _execution_scope(context: ToolExecutionContext) -> tuple[str, str, str, str]:
    return (
        str(context.tenant_id or ""),
        str(context.user_id or ""),
        str(context.thread_id or ""),
        str(context.version_id or ""),
    )


def _call_key(tool_name: str, args: Any, context: ToolExecutionContext) -> str:
    if isinstance(args, BaseModel):
        payload = args.model_dump(mode="json")
    elif dataclasses.is_dataclass(args):
        payload = dataclasses.asdict(args)
    else:
        payload = args
    identity = {
        "tool": tool_name,
        "args": payload,
        "scope": _execution_scope(context),
        "idempotency_key": context.idempotency_key,
    }
    canonical = json.dumps(identity, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()
