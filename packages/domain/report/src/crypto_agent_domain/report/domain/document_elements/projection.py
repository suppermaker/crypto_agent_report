from __future__ import annotations

import hashlib
import json

from pydantic import BaseModel, ConfigDict, Field

from .types import DocumentElementManifest, DocumentElementType


class ElementTextSpan(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    element_id: str = Field(min_length=1)
    element_type: DocumentElementType
    projected_char_start: int = Field(ge=0)
    projected_char_end: int = Field(ge=0)
    element_char_start: int = Field(default=0, ge=0)
    element_char_end: int = Field(ge=0)
    table_index: int | None = Field(default=None, ge=0)
    row_index: int | None = Field(default=None, ge=0)
    column_index: int | None = Field(default=None, ge=0)


class ProjectedDocumentText(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    projection_version: str = "docx-text-projection/v1"
    source_id: str
    text: str
    structure_hash: str
    spans: tuple[ElementTextSpan, ...]


def project_document_text(manifest: DocumentElementManifest) -> ProjectedDocumentText:
    """Project unique paragraph leaves to text while retaining reversible element spans."""
    parts: list[str] = []
    spans: list[ElementTextSpan] = []
    cursor = 0
    elements = {element.element_id: element for element in manifest.elements}
    for element in manifest.elements:
        if element.element_type != DocumentElementType.PARAGRAPH or not element.text:
            continue
        if parts:
            parts.append("\n")
            cursor += 1
        start = cursor
        parts.append(element.text)
        cursor += len(element.text)
        parent = elements.get(element.parent_element_id or "")
        spans.append(
            ElementTextSpan(
                element_id=element.element_id,
                element_type=element.element_type,
                projected_char_start=start,
                projected_char_end=cursor,
                element_char_end=len(element.text),
                table_index=parent.table_index if parent is not None else None,
                row_index=parent.row_index if parent is not None else None,
                column_index=parent.column_index if parent is not None else None,
            )
        )
    structure_payload = [
        element.model_dump(mode="json", exclude={"text"}) | {"text_hash": _hash_text(element.text)}
        for element in manifest.elements
    ]
    structure_hash = hashlib.sha256(
        json.dumps(structure_payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    return ProjectedDocumentText(
        source_id=manifest.source_id,
        text="".join(parts),
        structure_hash=structure_hash,
        spans=tuple(spans),
    )


def locate_projected_range(
    projection: ProjectedDocumentText, start: int, end: int
) -> tuple[ElementTextSpan, ...]:
    if start < 0 or end <= start or end > len(projection.text):
        raise ValueError("projected range is outside document text")
    return tuple(
        span for span in projection.spans
        if span.projected_char_start < end and span.projected_char_end > start
    )


def _hash_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
