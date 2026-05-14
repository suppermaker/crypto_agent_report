from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from crypto_agent_domain.report.tools import AttachmentInfoTool, ToolExecutionContext, ToolExecutor, build_default_tool_registry
from crypto_agent_domain.report.tools.runtime import ReportHttpClient, build_default_report_client_provider


class UploadedFileResolutionInput(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    messages: list[Any] = Field(default_factory=list)
    file_list: list[dict[str, Any]] = Field(default_factory=list)
    current_files: list[dict[str, Any]] = Field(default_factory=list)
    existing_files: list[dict[str, Any]] = Field(default_factory=list)
    existing_resolved_files: list[dict[str, Any]] = Field(default_factory=list)
    openwebui_base_api: str | None = None
    agent_secret: str | None = None
    http_client: Any = Field(default=None, exclude=True)


class UploadedFileResolutionResult(BaseModel):
    file_list: list[dict[str, Any]] = Field(default_factory=list)
    current_files: list[dict[str, Any]] = Field(default_factory=list)
    resolved_files: list[dict[str, Any]] = Field(default_factory=list)
    issues: list[dict[str, Any]] = Field(default_factory=list)


class UploadedFileResolutionService:
    def __init__(self, *, tool_executor: ToolExecutor | None = None, http_client: ReportHttpClient | None = None) -> None:
        self.tool_executor = tool_executor or ToolExecutor(build_default_tool_registry())
        self.http = http_client or build_default_report_client_provider().http

    async def resolve(self, payload: UploadedFileResolutionInput) -> UploadedFileResolutionResult:
        explicit_file_list = _normalize_file_list(payload.file_list)
        explicit_current_files = _normalize_file_list(payload.current_files)
        attachment_result = await self.tool_executor.execute(
            AttachmentInfoTool.name,
            {
                "messages": payload.messages,
                "existing_files": explicit_file_list or payload.existing_files,
            },
            ToolExecutionContext(),
        )
        attachment_payload = attachment_result.result.data
        file_list = _merge_file_lists(explicit_file_list or payload.existing_files, list(attachment_payload.file_list))
        current_files = explicit_current_files or _current_from_file_list(explicit_file_list) or list(attachment_payload.current_files)
        resolved_files = [_normalize_resolved_file(item) for item in payload.existing_resolved_files]
        issues = [_issue("attachment", message) for message in attachment_payload.parse_errors]

        unresolved_files = _files_without_resolved_content(current_files, resolved_files)
        if not unresolved_files:
            return UploadedFileResolutionResult(
                file_list=file_list,
                current_files=current_files,
                resolved_files=resolved_files,
                issues=issues,
            )

        base_api = str(payload.openwebui_base_api or "").strip().rstrip("/")
        secret = str(payload.agent_secret or "").strip()
        if not base_api:
            issues.append(_issue("file_resolution", "OPENWEBUI_BASE_API is required to resolve uploaded files."))
            return UploadedFileResolutionResult(file_list=file_list, current_files=current_files, resolved_files=resolved_files, issues=issues)
        if not secret:
            issues.append(_issue("file_resolution", "CRYPTO_AGENT_SECRET is required to resolve uploaded files."))
            return UploadedFileResolutionResult(file_list=file_list, current_files=current_files, resolved_files=resolved_files, issues=issues)

        unresolved_files = [item for item in unresolved_files if not _resolved_file_text(item).strip()]
        if not unresolved_files:
            return UploadedFileResolutionResult(
                file_list=file_list,
                current_files=current_files,
                resolved_files=resolved_files,
                issues=issues,
            )

        ids = [str(item.get("id")) for item in unresolved_files if item.get("id")]
        if not ids:
            issues.append(_issue("file_resolution", "uploaded file descriptors do not contain file ids."))
            return UploadedFileResolutionResult(file_list=file_list, current_files=current_files, resolved_files=resolved_files, issues=issues)

        response = await (payload.http_client or self.http).get(
            f"{base_api}/api/v1/agent_file/get_file_info",
            headers={"X-Agent-Secret": secret},
            params={"ids": ids},
            timeout=60,
        )
        if getattr(response, "status_code", None) != 200:
            issues.append(
                _issue(
                    "file_resolution",
                    "uploaded file API returned non-200 status.",
                    status_code=getattr(response, "status_code", None),
                )
            )
            return UploadedFileResolutionResult(file_list=file_list, current_files=current_files, resolved_files=resolved_files, issues=issues)

        api_data = response.json()
        if not isinstance(api_data, list):
            issues.append(_issue("file_resolution", "uploaded file API response must be a list.", response_type=type(api_data).__name__))
            return UploadedFileResolutionResult(file_list=file_list, current_files=current_files, resolved_files=resolved_files, issues=issues)

        descriptors_by_id = {str(item.get("id")): item for item in file_list if isinstance(item, dict) and item.get("id")}
        for item in api_data:
            if not isinstance(item, dict):
                issues.append(_issue("file_resolution", "uploaded file API item must be an object.", item_type=type(item).__name__))
                continue
            normalized = _normalize_resolved_file(item, descriptors_by_id.get(str(item.get("id") or "")))
            if not _resolved_file_text(normalized).strip():
                issues.append(_issue("file_resolution", "uploaded file content is empty.", file_id=normalized.get("id"), filename=normalized.get("filename")))
                continue
            resolved_files = _upsert_resolved_file(resolved_files, normalized)

        return UploadedFileResolutionResult(
            file_list=file_list,
            current_files=current_files,
            resolved_files=resolved_files,
            issues=issues,
        )


def _files_without_resolved_content(files: list[dict[str, Any]], resolved_files: list[dict[str, Any]]) -> list[dict[str, Any]]:
    resolved_ids = {str(item.get("id")) for item in resolved_files if item.get("id") and _resolved_file_text(item).strip()}
    return [item for item in files if isinstance(item, dict) and (not item.get("id") or str(item.get("id")) not in resolved_ids)]


def _normalize_file_list(value: list[dict[str, Any]] | Any) -> list[dict[str, Any]]:
    if isinstance(value, dict) and isinstance(value.get("files"), list):
        value = value.get("files")
    if not isinstance(value, list):
        return []
    output: list[dict[str, Any]] = []
    for item in value:
        if not isinstance(item, dict):
            continue
        normalized = dict(item)
        nested = normalized.get("file")
        if isinstance(nested, dict):
            normalized = {**nested, **normalized}
            normalized.pop("file", None)
        data = normalized.get("data")
        if not isinstance(data, dict):
            data = {}
        filename = normalized.get("filename") or normalized.get("name") or normalized.get("file_name") or data.get("filename") or data.get("file_name")
        if filename is not None:
            normalized["filename"] = str(filename)
            normalized["name"] = str(filename)
        content = data.get("content")
        if content is None:
            content = normalized.get("content")
        if content is None:
            content = normalized.get("file_content")
        if content is None:
            content = data.get("file_content")
        if content is not None:
            data["content"] = str(content)
            normalized["content"] = str(content)
        normalized["data"] = data
        if normalized.get("id") is not None:
            normalized["id"] = str(normalized["id"])
        normalized.pop("file_name", None)
        normalized.pop("file_content", None)
        output = _upsert_descriptor(output, normalized)
    return output


def _merge_file_lists(*file_lists: list[dict[str, Any]]) -> list[dict[str, Any]]:
    output: list[dict[str, Any]] = []
    for file_list in file_lists:
        for item in _normalize_file_list(file_list):
            output = _upsert_descriptor(output, item)
    return output


def _current_from_file_list(file_list: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [item for item in _normalize_file_list(file_list) if item.get("id") or item.get("filename")]


def _upsert_descriptor(files: list[dict[str, Any]], item: dict[str, Any]) -> list[dict[str, Any]]:
    item_id = item.get("id")
    if not item_id:
        if item in files:
            return files
        return [*files, item]
    output: list[dict[str, Any]] = []
    replaced = False
    for existing in files:
        if isinstance(existing, dict) and str(existing.get("id") or "") == str(item_id):
            output.append({**existing, **item})
            replaced = True
        else:
            output.append(existing)
    if not replaced:
        output.append(item)
    return output


def _normalize_resolved_file(item: dict[str, Any], descriptor: dict[str, Any] | None = None) -> dict[str, Any]:
    output = dict(item)
    if descriptor:
        output = {**descriptor, **output}
    data = output.get("data")
    if not isinstance(data, dict):
        data = {}
    content = data.get("content")
    if content is None:
        content = output.get("content")
    if content is None:
        content = output.get("file_content")
    if content is None:
        content = data.get("file_content")
    if content is not None:
        data["content"] = str(content)
        output["content"] = str(content)
    output["data"] = data
    filename = output.get("filename") or output.get("name") or output.get("file_name") or data.get("filename") or data.get("file_name")
    if filename is not None:
        output["filename"] = str(filename)
        output["name"] = str(filename)
    if output.get("id") is not None:
        output["id"] = str(output["id"])
    output.pop("file_name", None)
    output.pop("file_content", None)
    return output


def _resolved_file_text(item: dict[str, Any]) -> str:
    data = item.get("data")
    if isinstance(data, dict) and data.get("content") is not None:
        return str(data.get("content"))
    if item.get("content") is not None:
        return str(item.get("content"))
    return ""


def _upsert_resolved_file(files: list[dict[str, Any]], item: dict[str, Any]) -> list[dict[str, Any]]:
    item_id = item.get("id")
    if not item_id:
        return [*files, item]
    output: list[dict[str, Any]] = []
    replaced = False
    for existing in files:
        if isinstance(existing, dict) and str(existing.get("id") or "") == str(item_id):
            output.append(item)
            replaced = True
        else:
            output.append(existing)
    if not replaced:
        output.append(item)
    return output


def _issue(stage: str, message: str, **details: Any) -> dict[str, Any]:
    return {"stage": stage, "message": message, "details": {key: value for key, value in details.items() if value is not None}}
