from __future__ import annotations


class ToolSystemError(Exception):
    """Base exception for report tool system failures."""


class ToolRegistrationError(ToolSystemError):
    """Raised when tool registration violates registry invariants."""


class ToolNotFoundError(ToolSystemError):
    """Raised when a tool name is not registered."""


class ToolValidationError(ToolSystemError):
    """Raised when raw or typed tool input is invalid."""


class ToolPermissionError(ToolSystemError):
    """Raised when a tool permission check rejects execution."""


class ToolExecutionError(ToolSystemError):
    """Raised when a tool execution fails."""


class ToolTimeoutError(ToolExecutionError):
    """Raised when a tool exceeds its explicit execution deadline."""


class ToolBudgetExceededError(ToolExecutionError):
    """Raised when an execution context exceeds its tool-call budget."""


class ToolFormattingError(ToolSystemError):
    """Raised when formatting a successful structured result fails."""
