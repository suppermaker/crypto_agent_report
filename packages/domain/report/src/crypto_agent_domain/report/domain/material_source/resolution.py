from __future__ import annotations

import hashlib
import json
import re
from typing import Any

OPENWEBUI_FILES_PATTERN = re.compile(
    r"<openwebui_files>\s*(.*?)\s*</openwebui_files>",
    re.DOTALL | re.IGNORECASE,
)


def has_completed_material_snapshot(state: dict[str, Any]) -> bool:
    if has_values(state.get("key_info_chapter")) or has_values(state.get("core_info")):
        return True
    if has_values(state.get("system_key_info_chapter2")):
        return True
    session = state.get("report_session")
    snapshot = getattr(session, "collection_snapshot", None)
    if isinstance(snapshot, dict) and has_values(snapshot):
        return True
    return False


def has_report_material_source(state: dict[str, Any]) -> bool:
    return bool(collect_report_material_sources(state))


def strip_openwebui_file_protocol(text: str) -> str:
    """Remove attachment transport envelopes before treating message text as evidence."""
    return OPENWEBUI_FILES_PATTERN.sub("", str(text)).strip()


def has_openwebui_file_protocol(text: object) -> bool:
    return isinstance(text, str) and OPENWEBUI_FILES_PATTERN.search(text) is not None


def parse_openwebui_file_manifest(text: object) -> list[Any] | None:
    if not isinstance(text, str):
        return None
    matches = list(OPENWEBUI_FILES_PATTERN.finditer(text))
    if not matches:
        return None
    files: list[Any] = []
    for match in matches:
        try:
            payload = json.loads(match.group(1).strip())
        except json.JSONDecodeError as exc:
            raise ValueError("openwebui_files envelope contains invalid JSON") from exc
        if not isinstance(payload, dict) or not isinstance(payload.get("files"), list):
            raise ValueError("openwebui_files envelope must contain a files array")
        files.extend(payload["files"])
    return files


def material_source_ref(source: dict[str, Any]) -> str:
    if source.get("id") is not None:
        return str(source["id"])
    filename = str(source.get("filename") or source.get("name") or "")
    content = _source_text(source)
    digest = hashlib.sha256(
        json.dumps([filename, content], ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    return f"inline:{digest[:24]}"


def collect_report_material_sources(state: dict[str, Any]) -> list[dict[str, Any]]:
    sources: list[dict[str, Any]] = []
    sources.extend(_collect_file_like_sources(state.get("current_files"), "state.current_files"))
    sources.extend(_collect_file_like_sources(state.get("file_list"), "state.file_list"))
    sources.extend(_collect_file_like_sources(state.get("file_content"), "state.file_content"))
    sources.extend(_collect_file_like_sources(state.get("resolved_files"), "state.resolved_files"))
    for index, message in enumerate(state.get("messages") or []):
        sources.extend(_collect_message_sources(message, f"messages.{index}"))
    return _dedupe_sources(sources)


def _collect_message_sources(message: Any, source_ref: str) -> list[dict[str, Any]]:
    sources: list[dict[str, Any]] = []
    for field_name in ("files", "attachments"):
        sources.extend(_collect_file_like_sources(_message_field(message, field_name), f"{source_ref}.{field_name}"))
    metadata = _message_field(message, "metadata")
    if isinstance(metadata, dict):
        for field_name in ("files", "attachments"):
            sources.extend(_collect_file_like_sources(metadata.get(field_name), f"{source_ref}.metadata.{field_name}"))
    sources.extend(_collect_content_sources(_message_content(message), source_ref))
    return sources


def _collect_content_sources(content: Any, source_ref: str) -> list[dict[str, Any]]:
    sources: list[dict[str, Any]] = []
    if isinstance(content, list):
        for index, item in enumerate(content):
            if not isinstance(item, dict):
                continue
            if item.get("type") == "file" or isinstance(item.get("file"), dict):
                source = normalize_material_source(item, f"{source_ref}.content.{index}")
                if source:
                    sources.append(source)
            else:
                sources.extend(_collect_file_like_sources(item.get("files"), f"{source_ref}.content.{index}.files"))
        return sources
    if not isinstance(content, str):
        return sources
    for match in OPENWEBUI_FILES_PATTERN.finditer(content):
        try:
            payload = json.loads(match.group(1).strip())
        except json.JSONDecodeError:
            continue
        raw_files = payload.get("files") if isinstance(payload, dict) else payload
        sources.extend(_collect_file_like_sources(raw_files, f"{source_ref}.openwebui_files"))
    return sources


def _collect_file_like_sources(value: Any, source_ref: str) -> list[dict[str, Any]]:
    if isinstance(value, dict) and isinstance(value.get("files"), list):
        value = value.get("files")
    if isinstance(value, dict):
        value = [value]
    if not isinstance(value, list):
        return []
    output: list[dict[str, Any]] = []
    for item in value:
        source = normalize_material_source(item, source_ref)
        if source:
            output.append(source)
    return output


def normalize_material_source(item: Any, source_ref: str = "") -> dict[str, Any] | None:
    if not isinstance(item, dict):
        return None
    output = dict(item)
    nested = output.get("file")
    if isinstance(nested, dict):
        output = {**nested, **output}
        output.pop("file", None)
    data = output.get("data")
    if not isinstance(data, dict):
        data = {}
    file_id = output.get("id") or output.get("file_id")
    filename = output.get("filename") or output.get("name") or output.get("file_name") or data.get("filename") or data.get("file_name")
    content = data.get("content")
    if content is None:
        content = output.get("content")
    if content is None:
        content = output.get("file_content")
    if content is None:
        content = data.get("file_content")
    if file_id is None and filename is None and content is None:
        return None
    if file_id is not None:
        output["id"] = str(file_id)
    if filename is not None:
        output["filename"] = str(filename)
        output["name"] = str(filename)
    if content is not None:
        data["content"] = str(content)
        output["content"] = str(content)
    output["data"] = data
    output.setdefault("source_ref", source_ref)
    output["material_ref"] = material_source_ref(output)
    if content is not None and str(content).strip():
        output.setdefault("source_type", "resolved_content")
    elif file_id is not None:
        output.setdefault("source_type", "openwebui_file")
    else:
        output.setdefault("source_type", "file_reference")
    output.pop("file_name", None)
    output.pop("file_content", None)
    return output


def normalized_file_descriptors_from_sources(sources: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        source
        for source in _dedupe_sources(normalize_material_source(item) for item in sources)
        if source and (source.get("id") or source.get("filename"))
    ]


def resolved_files_from_sources(sources: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        source
        for source in _dedupe_sources(normalize_material_source(item) for item in sources)
        if source and _source_text(source).strip()
    ]


def _source_text(source: dict[str, Any]) -> str:
    data = source.get("data")
    if isinstance(data, dict) and data.get("content") is not None:
        return str(data.get("content"))
    if source.get("content") is not None:
        return str(source.get("content"))
    return ""


def _dedupe_sources(values: Any) -> list[dict[str, Any]]:
    output: list[dict[str, Any]] = []
    positions: dict[tuple[str, str], int] = {}
    for value in values or []:
        if not isinstance(value, dict):
            continue
        file_id = value.get("id")
        if file_id:
            identity = ("id", str(file_id))
        else:
            identity = ("inline", material_source_ref(value))
        existing_index = positions.get(identity)
        if existing_index is None:
            positions[identity] = len(output)
            output.append(value)
        else:
            output[existing_index] = _merge_source_records(output[existing_index], value)
    return output


def _merge_source_records(left: dict[str, Any], right: dict[str, Any]) -> dict[str, Any]:
    """Merge repeated descriptors while preferring the record carrying resolved content."""
    merged = {**left, **right}
    left_data = left.get("data") if isinstance(left.get("data"), dict) else {}
    right_data = right.get("data") if isinstance(right.get("data"), dict) else {}
    merged["data"] = {**left_data, **right_data}
    left_text, right_text = _source_text(left), _source_text(right)
    if left_text and right_text and left_text != right_text:
        raise ValueError(f"conflicting material content for source id {left.get('id')!r}")
    content = right_text or left_text
    if content:
        merged["content"] = content
        merged["data"]["content"] = content
        merged["source_type"] = "resolved_content"
    return merged


def _message_content(message: Any) -> Any:
    if isinstance(message, dict):
        return message.get("content")
    return getattr(message, "content", None)


def _message_field(message: Any, field: str) -> Any:
    if isinstance(message, dict):
        return message.get(field)
    return getattr(message, field, None)


def has_values(value: Any) -> bool:
    if isinstance(value, dict):
        for item in value.values():
            if has_values(item):
                return True
        return False
    if isinstance(value, list):
        return any(has_values(item) for item in value)
    return value not in (None, "", {}, [])
