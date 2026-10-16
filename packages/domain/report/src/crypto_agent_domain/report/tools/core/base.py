from __future__ import annotations

import dataclasses
import json
from abc import ABC, abstractmethod
from typing import Any, ClassVar, Generic, TypeVar, get_args, get_origin

from pydantic import BaseModel, ValidationError

from ..base import PermissionResult, ToolResult, ValidationResult
from .context import ToolExecutionContext
from .enums import ToolExposure
from .errors import ToolValidationError

InputT = TypeVar("InputT")
OutputT = TypeVar("OutputT")


class BaseTool(ABC, Generic[InputT, OutputT]):
    """report 域工具的类式统一契约。

    executor 只依赖这个接口；框架适配器、graph 节点和新增工具不应绕过
    executor 直接调用具体工具内部实现。
    """

    name: ClassVar[str]
    description: ClassVar[str] = ""
    input_model: ClassVar[type[Any]]
    output_model: ClassVar[type[Any]]
    exposure: ClassVar[ToolExposure] = ToolExposure.INTERNAL_ONLY
    max_result_size_chars: ClassVar[int] = 50_000
    is_read_only: ClassVar[bool] = False
    is_concurrency_safe: ClassVar[bool] = False
    is_destructive: ClassVar[bool] = False

    def coerce_input(self, raw: dict[str, Any] | InputT) -> InputT:
        """统一参数构造入口，只做类型构造，不做业务补全。

        新工具应使用 Pydantic 模型；存量 report 工具仍有 dataclass，
        因此迁移桥接集中放在这里，而不是散落到每个 adapter。
        """
        if isinstance(raw, self.input_model):
            return raw
        if not isinstance(raw, dict):
            raise ToolValidationError(f"{self.name} input must be a mapping or {self.input_model.__name__}.")
        try:
            if issubclass(self.input_model, BaseModel):
                return self.input_model.model_validate(raw)
            if dataclasses.is_dataclass(self.input_model):
                return self.input_model(**raw)
            return self.input_model(**raw)
        except (TypeError, ValueError, ValidationError) as exc:
            raise ToolValidationError(str(exc)) from exc

    async def validate_input(self, args: InputT, context: ToolExecutionContext | dict[str, Any]) -> ValidationResult:
        _ = args
        _ = ToolExecutionContext.from_mapping(context)
        return ValidationResult(ok=True)

    async def check_permissions(self, args: InputT, context: ToolExecutionContext | dict[str, Any]) -> PermissionResult:
        _ = args
        _ = ToolExecutionContext.from_mapping(context)
        return PermissionResult(behavior="allow")

    @abstractmethod
    async def execute(self, args: InputT, context: ToolExecutionContext) -> ToolResult[OutputT, ToolExecutionContext]:
        raise NotImplementedError

    async def call(
        self,
        args: InputT,
        context: ToolExecutionContext | dict[str, Any],
        on_progress=None,
    ) -> ToolResult[OutputT, ToolExecutionContext]:
        """兼容旧 `ToolDef` 风格调用方，内部仍进入类式 execute。"""
        _ = on_progress
        return await self.execute(args, ToolExecutionContext.from_mapping(context))

    async def description_for(self, args: InputT) -> str:
        _ = args
        return self.description

    async def description_text(self, args: InputT) -> str:
        return await self.description_for(args)

    def format_result(
        self,
        args: InputT,
        result: ToolResult[OutputT, ToolExecutionContext],
        context: ToolExecutionContext,
    ) -> str:
        """渲染面向调用方的文本，同时保持结构化 result.data 不被改写。"""
        _ = args
        _ = context
        data = result.data
        if isinstance(data, BaseModel):
            return json.dumps(data.model_dump(mode="json"), ensure_ascii=False)
        if dataclasses.is_dataclass(data):
            return json.dumps(dataclasses.asdict(data), ensure_ascii=False)
        return str(data)


def unwrap_optional_type(annotation: Any) -> Any:
    origin = get_origin(annotation)
    if origin is None:
        return annotation
    args = [arg for arg in get_args(annotation) if arg is not type(None)]
    if len(args) == 1:
        return args[0]
    return annotation
