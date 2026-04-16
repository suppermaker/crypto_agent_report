from __future__ import annotations

from dataclasses import dataclass
from typing import Awaitable, Callable, Generic, Optional, Protocol, TypeVar

InputT = TypeVar("InputT")
OutputT = TypeVar("OutputT")
ProgressT = TypeVar("ProgressT")
ContextT = TypeVar("ContextT")


@dataclass(frozen=True)
class ValidationResult:
    ok: bool
    message: str = ""
    error_code: str = ""


@dataclass(frozen=True)
class PermissionResult:
    behavior: str  # "allow" | "deny" | "ask"
    message: str = ""


@dataclass
class ToolResult(Generic[OutputT, ContextT]):
    data: OutputT
    new_messages: list[str] | None = None
    context_modifier: Optional[Callable[[ContextT], ContextT]] = None


class Tool(Protocol, Generic[InputT, OutputT, ProgressT, ContextT]):
    # 元数据
    name: str
    max_result_size_chars: int

    # 核心执行
    async def call(
        self,
        args: InputT,
        context: ContextT,
        on_progress: Optional[Callable[[ProgressT], None]] = None,
    ) -> ToolResult[OutputT, ContextT]:
        ...

    # 安全语义
    def is_read_only(self, input: InputT) -> bool: ...
    def is_concurrency_safe(self, input: InputT) -> bool: ...
    def is_destructive(self, input: InputT) -> bool: ...

    # 校验与权限
    async def validate_input(self, input: InputT, context: ContextT) -> ValidationResult: ...
    async def check_permissions(self, input: InputT, context: ContextT) -> PermissionResult: ...

    # 描述（给模型/日志/UI）
    async def description(self, input: InputT) -> str: ...


ToolCall = Callable[
    [InputT, ContextT, Optional[Callable[[ProgressT], None]]],
    Awaitable[ToolResult[OutputT, ContextT]],
]
ToolDescription = Callable[[InputT], Awaitable[str]]
ToolPredicate = Callable[[InputT], bool]
ToolValidation = Callable[[InputT, ContextT], Awaitable[ValidationResult]]
ToolPermission = Callable[[InputT, ContextT], Awaitable[PermissionResult]]
ToolEnabled = Callable[[], bool]


async def _default_description(_: InputT) -> str:
    return ""


async def _default_validate_input(_: InputT, __: ContextT) -> ValidationResult:
    return ValidationResult(ok=True)


async def _default_check_permissions(_: InputT, __: ContextT) -> PermissionResult:
    return PermissionResult(behavior="allow", message="")


def _default_is_enabled() -> bool:
    return True


def _default_is_concurrency_safe(_: InputT) -> bool:
    # fail-closed：默认不并发
    return False


def _default_is_read_only(_: InputT) -> bool:
    # fail-closed：默认非只读
    return False


def _default_is_destructive(_: InputT) -> bool:
    return False


@dataclass
class ToolDef(Generic[InputT, OutputT, ProgressT, ContextT]):
    name: str
    call: ToolCall[InputT, OutputT, ProgressT, ContextT]
    max_result_size_chars: int = 50_000
    description: ToolDescription[InputT] = _default_description
    is_enabled: ToolEnabled = _default_is_enabled
    is_concurrency_safe: ToolPredicate[InputT] = _default_is_concurrency_safe
    is_read_only: ToolPredicate[InputT] = _default_is_read_only
    is_destructive: ToolPredicate[InputT] = _default_is_destructive
    validate_input: ToolValidation[InputT, ContextT] = _default_validate_input
    check_permissions: ToolPermission[InputT, ContextT] = _default_check_permissions


@dataclass
class BuiltTool(Generic[InputT, OutputT, ProgressT, ContextT]):
    name: str
    max_result_size_chars: int
    _call: ToolCall[InputT, OutputT, ProgressT, ContextT]
    _description: ToolDescription[InputT]
    _is_enabled: ToolEnabled
    _is_concurrency_safe: ToolPredicate[InputT]
    _is_read_only: ToolPredicate[InputT]
    _is_destructive: ToolPredicate[InputT]
    _validate_input: ToolValidation[InputT, ContextT]
    _check_permissions: ToolPermission[InputT, ContextT]

    async def call(
        self,
        args: InputT,
        context: ContextT,
        on_progress: Optional[Callable[[ProgressT], None]] = None,
    ) -> ToolResult[OutputT, ContextT]:
        return await self._call(args, context, on_progress)

    async def description(self, input: InputT) -> str:
        return await self._description(input)

    def is_enabled(self) -> bool:
        return self._is_enabled()

    def is_concurrency_safe(self, input: InputT) -> bool:
        return self._is_concurrency_safe(input)

    def is_read_only(self, input: InputT) -> bool:
        return self._is_read_only(input)

    def is_destructive(self, input: InputT) -> bool:
        return self._is_destructive(input)

    async def validate_input(self, input: InputT, context: ContextT) -> ValidationResult:
        return await self._validate_input(input, context)

    async def check_permissions(self, input: InputT, context: ContextT) -> PermissionResult:
        return await self._check_permissions(input, context)


def build_tool(
    definition: ToolDef[InputT, OutputT, ProgressT, ContextT],
) -> BuiltTool[InputT, OutputT, ProgressT, ContextT]:
    return BuiltTool(
        name=definition.name,
        max_result_size_chars=definition.max_result_size_chars,
        _call=definition.call,
        _description=definition.description,
        _is_enabled=definition.is_enabled,
        _is_concurrency_safe=definition.is_concurrency_safe,
        _is_read_only=definition.is_read_only,
        _is_destructive=definition.is_destructive,
        _validate_input=definition.validate_input,
        _check_permissions=definition.check_permissions,
    )