from __future__ import annotations

import json
import re
from typing import Any

from crypto_agent_domain.report.tools.base import ToolResult
from crypto_agent_domain.report.tools.core.base import BaseTool
from crypto_agent_domain.report.tools.core.context import ToolExecutionContext
from crypto_agent_domain.report.tools.core.enums import ToolExposure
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

        messages = list(args.messages)
        if messages:
            messages = [messages[-1]]
        for message in messages:
            parsed_files: list[dict[str, Any]] = []
            content = _message_content(message)
            if content is not None and content != "":
                content_files, errors = _extract_files_from_content(content)
                parse_errors.extend(errors)
                parsed_files.extend(content_files)
            parsed_files.extend(_message_file_fields(message))
            for file_item in parsed_files:
                file_item = _normalize_file_item(file_item)
                if _is_new_file(file_item, file_list):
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


def _message_content(message: Any) -> Any:
    if isinstance(message, dict):
        return message.get("content")
    return getattr(message, "content", None)


def _message_file_fields(message: Any) -> list[dict[str, Any]]:
    fields: list[Any] = []
    if isinstance(message, dict):
        fields.extend([message.get("files"), message.get("attachments")])
        metadata = message.get("metadata")
        additional_kwargs = message.get("additional_kwargs")
        if isinstance(metadata, dict):
            fields.extend([metadata.get("files"), metadata.get("attachments")])
        if isinstance(additional_kwargs, dict):
            fields.extend([additional_kwargs.get("files"), additional_kwargs.get("attachments")])
    else:
        fields.extend([getattr(message, "files", None), getattr(message, "attachments", None)])
        metadata = getattr(message, "metadata", None)
        additional_kwargs = getattr(message, "additional_kwargs", None)
        if isinstance(metadata, dict):
            fields.extend([metadata.get("files"), metadata.get("attachments")])
        if isinstance(additional_kwargs, dict):
            fields.extend([additional_kwargs.get("files"), additional_kwargs.get("attachments")])
    files: list[dict[str, Any]] = []
    for field in fields:
        if isinstance(field, dict) and isinstance(field.get("files"), list):
            field = field.get("files")
        if isinstance(field, list):
            for item in field:
                if isinstance(item, dict):
                    files.append({**item, "_source": "message_field"})
    return files


def _extract_files_from_content(content: Any) -> tuple[list[dict[str, Any]], list[str]]:
    """从单条消息内容中解析附件引用，支持 OpenWebUI 标记和多模态 file 项。"""
    files: list[dict[str, Any]] = []
    errors: list[str] = []
    if isinstance(content, list):
        for item in content:
            if not isinstance(item, dict):
                continue
            if item.get("type") != "file" and not item.get("file"):
                continue
            files.append(_normalize_file_item(item))
        return files, errors
    if not isinstance(content, str):
        return files, errors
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
        files.extend(_normalize_file_item(item) for item in raw_files if isinstance(item, dict))
    return files, errors


def _normalize_file_item(item: dict[str, Any]) -> dict[str, Any]:
    output = dict(item)
    nested = output.get("file")
    if isinstance(nested, dict):
        output = {**nested, **output}
        output.pop("file", None)
    source = output.pop("_source", None)
    filename = output.get("filename") or output.get("name")
    if filename is not None:
        output["filename"] = str(filename)
        if "name" in output:
            output["name"] = str(filename)
    if output.get("id") is not None:
        output["id"] = str(output["id"])
    if source == "message_field":
        output.setdefault("data", {})
    return output


def _is_new_file(file_item: dict[str, Any], file_list: list[dict[str, Any]]) -> bool:
    file_id = file_item.get("id")
    if file_id:
        return all(str(existing.get("id") or "") != str(file_id) for existing in file_list if isinstance(existing, dict))
    return file_item not in file_list


AttachmentInfoTool = AttachmentInfoToolImpl()
AttachmentInfoToolClass = AttachmentInfoToolImpl
