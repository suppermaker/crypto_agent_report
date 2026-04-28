from __future__ import annotations

from typing import Any

from .base import BaseTool
from .enums import ToolExposure
from .errors import ToolNotFoundError, ToolRegistrationError


class ToolRegistry:
    """report 域工具注册中心，负责工具发现和 public/internal 暴露边界。"""

    def __init__(self) -> None:
        self._tools: dict[str, BaseTool[Any, Any]] = {}
        self._exposures: dict[str, ToolExposure] = {}

    def register(self, tool: BaseTool[Any, Any], *, exposure: ToolExposure | None = None) -> None:
        """注册工具实例；同名工具直接拒绝，避免调用时出现不确定解析。"""
        if not tool.name:
            raise ToolRegistrationError("tool name cannot be empty.")
        if tool.name in self._tools:
            raise ToolRegistrationError(f"tool already registered: {tool.name}")
        self._tools[tool.name] = tool
        self._exposures[tool.name] = exposure or tool.exposure

    def get_tool(self, name: str) -> BaseTool[Any, Any]:
        try:
            return self._tools[name]
        except KeyError as exc:
            raise ToolNotFoundError(f"tool not registered: {name}") from exc

    def list_tools(self) -> list[BaseTool[Any, Any]]:
        return list(self._tools.values())

    def list_public_tools(self) -> list[BaseTool[Any, Any]]:
        """返回允许暴露给 LLM/Orchestrator 的工具集合。"""
        return [tool for name, tool in self._tools.items() if self._exposures[name] == ToolExposure.LLM_PUBLIC]

    def list_internal_tools(self) -> list[BaseTool[Any, Any]]:
        return [tool for name, tool in self._tools.items() if self._exposures[name] == ToolExposure.INTERNAL_ONLY]

    def exposure_for(self, name: str) -> ToolExposure:
        self.get_tool(name)
        return self._exposures[name]
