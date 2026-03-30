from __future__ import annotations

from typing import Any, Dict, MutableMapping, Optional, TypeVar

from ..tools.errors import ToolError, NOT_FOUND


T = TypeVar("T")


class MissingToolError(ToolError):
    """当需要的 Tool 未在注册表中配置时抛出的异常。"""

    def __init__(self, name: str) -> None:
        super().__init__(
            code=NOT_FOUND,
            message=f"Tool not found in registry: {name}",
            details={"name": name},
        )


class ToolRegistry:
    """
    简单的 Tool 注册表。

    设计要点：
    - 仅在域内部使用（report_generation），不做全局单例。
    - 通过字符串 name 做 Key，value 为任意 Tool 实例（满足对应 Protocol 即可）。
    - 不承担依赖注入框架职责，只作为一个轻量的 Map 封装。
    """

    def __init__(self) -> None:
        self._store: MutableMapping[str, Any] = {}

    def register(self, name: str, tool: Any, *, overwrite: bool = False) -> None:
        """
        注册一个 Tool 实例。

        - name：逻辑名称，例如 'http', 'file_store', 'object_store'
        - overwrite：为 False 时，重复注册会抛异常，避免静默覆盖。
        """
        if not overwrite and name in self._store:
            raise ToolError(
                code="DUPLICATE_TOOL",
                message=f"Tool already registered: {name}",
                details={"name": name},
            )
        self._store[name] = tool

    def get(self, name: str, default: Optional[T] = None) -> Optional[T]:
        """获取 Tool，如果不存在则返回 default。"""
        value = self._store.get(name, default)
        return value  # type: ignore[return-value]

    def require(self, name: str) -> Any:
        """
        获取 Tool，如果不存在则抛 MissingToolError。

        建议在关键路径使用，以便尽早暴露配置问题。
        """
        if name not in self._store:
            raise MissingToolError(name)
        return self._store[name]

    def all_tools(self) -> Dict[str, Any]:
        """返回当前已注册的所有 Tool（浅拷贝）。"""
        return dict(self._store)


__all__ = [
    "ToolRegistry",
    "MissingToolError",
]

