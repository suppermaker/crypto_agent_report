from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, TypedDict


@dataclass(frozen=True)
class FileReadInput:
    path: str
    offset: Optional[int] = None
    limit: Optional[int] = None
    encoding: str = "utf-8"


@dataclass(frozen=True)
class FileReadOutput:
    path: str
    content: str
    start_line: int
    end_line: int
    total_lines: int
    truncated: bool


class FileReadInputJSONSchema(TypedDict):
    type: str
    properties: dict[str, object]
    required: list[str]


FILE_READ_INPUT_SCHEMA: FileReadInputJSONSchema = {
    "type": "object",
    "properties": {
        "path": {"type": "string", "description": "Absolute or relative file path."},
        "offset": {"type": "integer", "description": "1-indexed start line, negative from file end."},
        "limit": {"type": "integer", "description": "Max number of lines to return."},
        "encoding": {"type": "string", "description": "Text encoding for non-docx files."},
    },
    "required": ["path"],
}

