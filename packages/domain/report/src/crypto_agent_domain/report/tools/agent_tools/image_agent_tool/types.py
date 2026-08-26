from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal, Optional, TypedDict


@dataclass(frozen=True)
class ImageAgentInput:
    message: str = ""
    message_content: Any = None
    thread_id: Optional[str] = None
    file_list: list[dict[str, Any]] = field(default_factory=list)
    file_content: list[dict[str, Any]] = field(default_factory=list)
    operation: Literal["analyze_chat", "ingest_document", "extract_document"] = "analyze_chat"
    force_extract_mode: Optional[bool] = None


@dataclass(frozen=True)
class ImageAgentOutput:
    thread_id: str
    session_file: str
    extract_mode: bool
    analyzed_count: int
    visible_count: int
    summary: str
    details: list[dict[str, Any]]
    report_images: dict[str, Any]


class ImageAgentInputJSONSchema(TypedDict):
    type: str
    properties: dict[str, object]
    required: list[str]


IMAGE_AGENT_INPUT_SCHEMA: ImageAgentInputJSONSchema = {
    "type": "object",
    "properties": {
        "message": {"type": "string", "description": "User text message."},
        "message_content": {"description": "Multimodal message content."},
        "thread_id": {"type": "string", "description": "Session thread id."},
        "file_list": {"type": "array", "description": "Raw file descriptors."},
        "file_content": {"type": "array", "description": "Resolved file metadata/content."},
        "operation": {
            "type": "string",
            "enum": ["analyze_chat", "ingest_document", "extract_document"],
            "description": "Explicit image workflow operation.",
        },
        "force_extract_mode": {"type": "boolean", "description": "Force image extraction mode."},
    },
    "required": [],
}
