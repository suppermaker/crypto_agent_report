from .parser import parse_docx_elements
from .projection import ElementTextSpan, ProjectedDocumentText, locate_projected_range, project_document_text
from .types import (
    DocumentElement,
    DocumentElementManifest,
    DocumentElementType,
    DocumentParseIssue,
    RevisionView,
)

__all__ = [
    "DocumentElement",
    "DocumentElementManifest",
    "DocumentElementType",
    "DocumentParseIssue",
    "ElementTextSpan",
    "ProjectedDocumentText",
    "RevisionView",
    "locate_projected_range",
    "parse_docx_elements",
    "project_document_text",
]
