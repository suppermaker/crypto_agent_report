from __future__ import annotations

from pathlib import Path
from typing import Any

from ...base import PermissionResult, ToolResult, ValidationResult
from ...core import BaseTool, ToolExecutionContext, ToolExposure
from .constants import DOCX_EXTENSION, FILE_EMPTY_PLACEHOLDER, FILE_READ_MAX_RESULT_SIZE_CHARS, FILE_READ_TOOL_NAME
from .types import FileReadInput, FileReadOutput
from .utils import is_path_allowed, read_docx_lines, resolve_allowed_roots, slice_lines


class FileReadToolImpl(BaseTool[FileReadInput, FileReadOutput]):
    """本地文件读取工具：负责路径权限、docx/text 读取和按行分页。"""

    name = FILE_READ_TOOL_NAME
    description = "Read local text/docx files with optional line slicing."
    input_model = FileReadInput
    output_model = FileReadOutput
    exposure = ToolExposure.LLM_PUBLIC
    max_result_size_chars = FILE_READ_MAX_RESULT_SIZE_CHARS
    is_read_only = True
    is_concurrency_safe = True
    is_destructive = False

    async def validate_input(
        self,
        args: FileReadInput,
        context: ToolExecutionContext | dict[str, Any],
    ) -> ValidationResult:
        _ = context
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

    async def check_permissions(
        self,
        args: FileReadInput,
        context: ToolExecutionContext | dict[str, Any],
    ) -> PermissionResult:
        """触碰文件系统前先校验 allowed_roots。"""
        target = Path(args.path).expanduser().resolve()
        typed_context = ToolExecutionContext.from_mapping(context)
        roots = resolve_allowed_roots(typed_context.as_legacy_dict())
        if not is_path_allowed(target, roots):
            allowed = ", ".join(str(root) for root in roots) or "<none>"
            return PermissionResult(
                behavior="deny",
                message=f"Path is outside allowed roots: {target}. allowed_roots={allowed}",
            )
        return PermissionResult(behavior="allow")

    async def execute(
        self,
        args: FileReadInput,
        context: ToolExecutionContext,
    ) -> ToolResult[FileReadOutput, ToolExecutionContext]:
        """读取 text/docx 内容，返回结构化的行切片结果。"""
        _ = context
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

    def format_result(
        self,
        args: FileReadInput,
        result: ToolResult[FileReadOutput, ToolExecutionContext],
        context: ToolExecutionContext,
    ) -> str:
        """保持既有 orchestrator 文本协议，方便模型直接引用行号内容。"""
        _ = args
        _ = context
        payload = result.data
        return (
            f"path={payload.path}\n"
            f"line_range={payload.start_line}-{payload.end_line}\n"
            f"total_lines={payload.total_lines}\n"
            f"truncated={payload.truncated}\n\n"
            f"{payload.content}"
        )

    async def description_for(self, args: FileReadInput) -> str:
        return f"Read file at `{args.path}` with optional line slicing."


FileReadTool = FileReadToolImpl()
FileReadToolClass = FileReadToolImpl
