from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Generic, Optional, TypeVar

InputT = TypeVar("InputT")
OutputT = TypeVar("OutputT")
ContextT = TypeVar("ContextT")


@dataclass(frozen=True)
class ValidationResult:
    ok: bool
    message: str = ""
    error_code: str = ""


@dataclass(frozen=True)
class PermissionResult:
    behavior: str
    message: str = ""


@dataclass
class ToolResult(Generic[OutputT, ContextT]):
    data: OutputT
    new_messages: list[str] | None = None
    context_modifier: Optional[Callable[[ContextT], ContextT]] = None
