from __future__ import annotations

import json
import re
from typing import Any

from ...base import ToolResult
from ...core import BaseTool, ToolExecutionContext, ToolExposure
from .types import AttachmentInfoInput, AttachmentInfoOutput

OPENWEBUI_FILES_PATTERN = re.compile(
    r"<openwebui_files>\s*(.*?)\s*</openwebui_files>",
    re.DOTALL | re.IGNORECASE,
)


class AttachmentInfoToolImpl(BaseTool[AttachmentInfoInput, AttachmentInfoOutput]):
    """附件信息解析工具：从消息上下文中提取 OpenWebUI 注入的文件列表。"""

    name = "attachment_info"
    description = "Parse OpenWebUI file descriptors from workflow messages."
    input_model = AttachmentInfoInput
    output_model = AttachmentInfoOutput
    exposure = ToolExposure.INTERNAL_ONLY
    is_read_only = True
    is_concurrency_safe = True
    is_destructive = False

    async def execute(
        self,
        args: AttachmentInfoInput,
        context: ToolExecutionContext,
    ) -> ToolResult[AttachmentInfoOutput, ToolExecutionContext]:
        """解析所有 openwebui_files 块，并按现有列表计算本轮新增文件。"""
        _ = context
        file_list = list(args.existing_files)
        current_files: list[dict[str, Any]] = []
        parse_errors: list[str] = []

        for message in args.messages:
            content = getattr(message, "content", None)
            if not isinstance(content, str) or not content:
                continue
            parsed_files, errors = _extract_files_from_content(content)
            parse_errors.extend(errors)
            for file_item in parsed_files:
                if file_item not in file_list:
                    file_list.append(file_item)
                    current_files.append(file_item)

        return ToolResult(
            data=AttachmentInfoOutput(
                file_list=file_list,
                current_files=current_files,
                parse_errors=parse_errors,
            )
        )

    def format_result(
        self,
        args: AttachmentInfoInput,
        result: ToolResult[AttachmentInfoOutput, ToolExecutionContext],
        context: ToolExecutionContext,
    ) -> str:
        """内部工具的文本输出只用于日志或调试；状态合并使用结构化 data。"""
        _ = args
        _ = context
        payload = result.data
        return (
            f"file_count={len(payload.file_list)}\n"
            f"current_file_count={len(payload.current_files)}\n"
            f"parse_error_count={len(payload.parse_errors)}"
        )


def _extract_files_from_content(content: str) -> tuple[list[dict[str, Any]], list[str]]:
    """从单条消息文本中解析所有 openwebui_files JSON 块。"""
    files: list[dict[str, Any]] = []
    errors: list[str] = []
    for idx, match in enumerate(OPENWEBUI_FILES_PATTERN.finditer(content), start=1):
        json_text = match.group(1).strip()
        try:
            payload = json.loads(json_text)
        except json.JSONDecodeError as exc:
            errors.append(f"openwebui_files block {idx} JSON parse error: {exc.msg}")
            continue

        raw_files = payload.get("files") if isinstance(payload, dict) else payload
        if not isinstance(raw_files, list):
            errors.append(f"openwebui_files block {idx} does not contain a file list.")
            continue
        files.extend(item for item in raw_files if isinstance(item, dict))
    return files, errors


AttachmentInfoTool = AttachmentInfoToolImpl()
AttachmentInfoToolClass = AttachmentInfoToolImpl
