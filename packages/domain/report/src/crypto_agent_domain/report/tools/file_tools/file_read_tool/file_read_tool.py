from __future__ import annotations

from pathlib import Path
from typing import Any

from ...base import PermissionResult, ToolDef, ToolResult, ValidationResult, build_tool
from .constants import DOCX_EXTENSION, FILE_EMPTY_PLACEHOLDER, FILE_READ_MAX_RESULT_SIZE_CHARS, FILE_READ_TOOL_NAME
from .types import FileReadInput, FileReadOutput
from .utils import is_path_allowed, read_docx_lines, resolve_allowed_roots, slice_lines


async def _validate_input(args: FileReadInput, _: dict[str, Any]) -> ValidationResult:
    if not args.path or not args.path.strip():
        return ValidationResult(ok=False, message="`path` is required.", error_code="VALIDATION_FAILED")
    if args.limit is not None and args.limit <= 0:
        return ValidationResult(ok=False, message="`limit` must be greater than 0.", error_code="VALIDATION_FAILED")
    if args.offset == 0:
        return ValidationResult(
            ok=False,
            message="`offset=0` is ambiguous. Use positive (from start) or negative (from end).",
            error_code="VALIDATION_FAILED",
        )
    return ValidationResult(ok=True)


async def _check_permissions(args: FileReadInput, context: dict[str, Any]) -> PermissionResult:
    target = Path(args.path).expanduser().resolve()
    roots = resolve_allowed_roots(context)
    if not is_path_allowed(target, roots):
        allowed = ", ".join(str(root) for root in roots) or "<none>"
        return PermissionResult(
            behavior="deny",
            message=f"Path is outside allowed roots: {target}. allowed_roots={allowed}",
        )
    return PermissionResult(behavior="allow")


async def _call(
    args: FileReadInput,
    _: dict[str, Any],
    on_progress,
) -> ToolResult[FileReadOutput, dict[str, Any]]:
    _ = on_progress
    target = Path(args.path).expanduser().resolve()

    if not target.exists():
        raise FileNotFoundError(f"File not found: {target}")
    if not target.is_file():
        raise IsADirectoryError(f"Expected file path, got directory: {target}")

    # 按文件类型选择读取策略：docx 提取段落+表格，其余按纯文本读取
    if target.suffix.lower() == DOCX_EXTENSION:
        lines = read_docx_lines(target)
    else:
        text = target.read_text(encoding=args.encoding)
        lines = text.splitlines()
    sliced, start_line, end_line, truncated = slice_lines(lines, args.offset, args.limit)
    content = "\n".join(f"{idx}|{line}" for idx, line in enumerate(sliced, start=start_line))

    return ToolResult(
        data=FileReadOutput(
            path=str(target),
            content=content if content else FILE_EMPTY_PLACEHOLDER,
            start_line=start_line,
            end_line=end_line,
            total_lines=len(lines),
            truncated=truncated,
        )
    )


async def _description(args: FileReadInput) -> str:
    return f"Read file at `{args.path}` with optional line slicing."


FileReadTool = build_tool(
    ToolDef[FileReadInput, FileReadOutput, dict[str, Any], dict[str, Any]](
        name=FILE_READ_TOOL_NAME,
        call=_call,
        description=_description,
        max_result_size_chars=FILE_READ_MAX_RESULT_SIZE_CHARS,
        is_read_only=lambda _: True,
        is_concurrency_safe=lambda _: True,
        validate_input=_validate_input,
        check_permissions=_check_permissions,
    )
)

