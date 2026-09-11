from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class DocumentElementType(StrEnum):
    PARAGRAPH = "paragraph"
    TABLE = "table"
    TABLE_CELL = "table_cell"
    IMAGE = "image"
    EMBEDDED_OBJECT = "embedded_object"


class RevisionView(StrEnum):
    FINAL = "final"


class DocumentParseIssue(BaseModel):
    model_config = ConfigDict(frozen=True)

    code: str
    locator: str
    xml_tag: str
    message: str


class DocumentElement(BaseModel):
    """A source-addressable element in a DOCX package."""

    model_config = ConfigDict(frozen=True)

    element_id: str
    element_type: DocumentElementType
    order: int = Field(ge=0)
    text: str = ""
    parent_element_id: str | None = None
    paragraph_index: int | None = Field(default=None, ge=0)
    table_index: int | None = Field(default=None, ge=0)
    row_index: int | None = Field(default=None, ge=0)
    column_index: int | None = Field(default=None, ge=0)
    row_span: int | None = Field(default=None, ge=1)
    column_span: int | None = Field(default=None, ge=1)
    inline_offset: int | None = Field(default=None, ge=0)
    relationship_id: str | None = None
    source_part: str
    target_part: str | None = None
    content_type: str | None = None
    content_hash: str | None = None
    object_program_id: str | None = None


class DocumentElementManifest(BaseModel):
    model_config = ConfigDict(frozen=True)

    source_id: str
    source_name: str
    package_sha256: str
    revision_view: RevisionView = RevisionView.FINAL
    elements: tuple[DocumentElement, ...]
    issues: tuple[DocumentParseIssue, ...] = ()
