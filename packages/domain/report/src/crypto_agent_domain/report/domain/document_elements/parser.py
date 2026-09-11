from __future__ import annotations

import hashlib
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from docx import Document
from docx.document import Document as DocxDocument
from docx.oxml.ns import qn

from .types import DocumentElement, DocumentElementManifest, DocumentElementType, DocumentParseIssue


_PARAGRAPH_TAG = qn("w:p")
_TABLE_TAG = qn("w:tbl")
_ROW_TAG = qn("w:tr")
_CELL_TAG = qn("w:tc")
_TEXT_TAG = qn("w:t")
_TAB_TAG = qn("w:tab")
_BREAK_TAG = qn("w:br")
_DRAWING_TAG = qn("w:drawing")
_OBJECT_TAG = qn("w:object")
_PICT_TAG = qn("w:pict")
_BLIP_TAG = qn("a:blip")
_IMAGE_DATA_TAG = "{urn:schemas-microsoft-com:vml}imagedata"
_OLE_OBJECT_TAG = "{urn:schemas-microsoft-com:office:office}OLEObject"
_REL_EMBED = qn("r:embed")
_REL_ID = qn("r:id")
_TRANSPARENT_BLOCK_WRAPPERS = {
    qn("w:sdt"),
    qn("w:sdtContent"),
    qn("w:customXml"),
    qn("w:ins"),
    qn("w:moveTo"),
}
_EXCLUDED_REVISIONS = {qn("w:del"), qn("w:moveFrom")}
_KNOWN_NON_CONTENT_BLOCKS = {
    qn("w:sectPr"),
    qn("w:sdtPr"),
    qn("w:tcPr"),
    qn("w:tblPr"),
    qn("w:tblGrid"),
    qn("w:bookmarkStart"),
    qn("w:bookmarkEnd"),
    qn("w:sdtEndPr"),
}


def parse_docx_elements(path: str | Path, *, source_id: str | None = None) -> DocumentElementManifest:
    """Parse a DOCX into stable, source-addressable elements in package order."""

    source_path = Path(path).expanduser().resolve(strict=True)
    package_sha256 = _sha256_file(source_path)
    resolved_source_id = source_id or f"docx-{package_sha256[:20]}"
    builder = _ElementBuilder(
        document=Document(str(source_path)),
        source_id=resolved_source_id,
    )
    builder.parse()
    return DocumentElementManifest(
        source_id=resolved_source_id,
        source_name=source_path.name,
        package_sha256=package_sha256,
        elements=tuple(builder.elements),
        issues=tuple(builder.issues),
    )


@dataclass(frozen=True)
class _CellPosition:
    element: Any
    row_index: int
    column_index: int
    row_span: int
    column_span: int


class _ElementBuilder:
    def __init__(self, *, document: DocxDocument, source_id: str) -> None:
        self.document = document
        self.source_id = source_id
        self.elements: list[DocumentElement] = []
        self.issues: list[DocumentParseIssue] = []
        self._order = 0
        self._paragraph_index = 0
        self._table_index = 0
        self._id_counts: dict[str, int] = {}

    def parse(self) -> list[DocumentElement]:
        self._parse_block_container(self.document.element.body, parent_id=None, locator="body")
        return self.elements

    def _parse_block_container(self, container: Any, *, parent_id: str | None, locator: str) -> None:
        sibling_counts: dict[str, int] = {}
        for child in container.iterchildren():
            local_name = _local_name(child.tag)
            index = sibling_counts.get(local_name, 0)
            sibling_counts[local_name] = index + 1
            child_locator = f"{locator}/{local_name}[{index}]"
            if child.tag == _PARAGRAPH_TAG:
                self._parse_paragraph(child, parent_id=parent_id, locator=child_locator)
            elif child.tag == _TABLE_TAG:
                self._parse_table(child, parent_id=parent_id, locator=child_locator)
            elif child.tag in _TRANSPARENT_BLOCK_WRAPPERS:
                self._parse_block_container(child, parent_id=parent_id, locator=child_locator)
            elif child.tag in _EXCLUDED_REVISIONS or child.tag in _KNOWN_NON_CONTENT_BLOCKS:
                continue
            elif _contains_block_content(child):
                self.issues.append(
                    DocumentParseIssue(
                        code="unknown_block_element",
                        locator=child_locator,
                        xml_tag=child.tag,
                        message="The block element was not parsed because its semantics are unknown.",
                    )
                )

    def _parse_paragraph(self, paragraph: Any, *, parent_id: str | None, locator: str) -> None:
        paragraph_index = self._paragraph_index
        self._paragraph_index += 1
        element_id = self._stable_id("paragraph", locator)
        self._append(
            element_id=element_id,
            element_type=DocumentElementType.PARAGRAPH,
            text=_paragraph_text(paragraph),
            parent_element_id=parent_id,
            paragraph_index=paragraph_index,
            source_part=self.document.part.partname,
        )
        inline_offset = 0
        for inline_kind, inline in _iter_inline_payloads(paragraph):
            inline_locator = f"{locator}/{inline_kind}[{inline_offset}]"
            if inline_kind == "image":
                relationship_id = _image_relationship_id(inline)
                self._append_relationship_element(
                    relationship_id=relationship_id,
                    element_id=self._stable_id("image", inline_locator),
                    element_type=DocumentElementType.IMAGE,
                    parent_element_id=element_id,
                    inline_offset=inline_offset,
                )
            else:
                ole_object = next((node for node in inline.iter() if node.tag == _OLE_OBJECT_TAG), None)
                relationship_id = ole_object.get(_REL_ID) if ole_object is not None else None
                self._append_relationship_element(
                    relationship_id=relationship_id,
                    element_id=self._stable_id("embedded-object", inline_locator),
                    element_type=DocumentElementType.EMBEDDED_OBJECT,
                    parent_element_id=element_id,
                    inline_offset=inline_offset,
                    object_program_id=ole_object.get("ProgID") if ole_object is not None else None,
                )
            inline_offset += 1

    def _parse_table(self, table: Any, *, parent_id: str | None, locator: str) -> None:
        table_index = self._table_index
        self._table_index += 1
        table_id = self._stable_id("table", locator)
        self._append(
            element_id=table_id,
            element_type=DocumentElementType.TABLE,
            parent_element_id=parent_id,
            table_index=table_index,
            source_part=self.document.part.partname,
        )
        for cell in _table_cell_positions(table):
            cell_locator = f"{locator}/tr[{cell.row_index}]/tc[{cell.column_index}]"
            cell_id = self._stable_id("table-cell", cell_locator)
            self._append(
                element_id=cell_id,
                element_type=DocumentElementType.TABLE_CELL,
                text=_cell_text(cell.element),
                parent_element_id=table_id,
                table_index=table_index,
                row_index=cell.row_index,
                column_index=cell.column_index,
                row_span=cell.row_span,
                column_span=cell.column_span,
                source_part=self.document.part.partname,
            )
            self._parse_block_container(cell.element, parent_id=cell_id, locator=cell_locator)

    def _append_relationship_element(
        self,
        *,
        relationship_id: str | None,
        element_id: str,
        element_type: DocumentElementType,
        parent_element_id: str,
        inline_offset: int,
        object_program_id: str | None = None,
    ) -> None:
        target_part = None
        content_type = None
        content_hash = None
        if relationship_id and relationship_id in self.document.part.rels:
            relationship = self.document.part.rels[relationship_id]
            if not relationship.is_external:
                target = relationship.target_part
                target_part = str(target.partname)
                content_type = target.content_type
                content_hash = hashlib.sha256(target.blob).hexdigest()
            else:
                target_part = relationship.target_ref
        self._append(
            element_id=element_id,
            element_type=element_type,
            parent_element_id=parent_element_id,
            inline_offset=inline_offset,
            relationship_id=relationship_id,
            source_part=self.document.part.partname,
            target_part=target_part,
            content_type=content_type,
            content_hash=content_hash,
            object_program_id=object_program_id,
        )

    def _stable_id(self, kind: str, locator: str) -> str:
        digest = hashlib.sha256(f"{self.source_id}\0{kind}\0{locator}".encode()).hexdigest()[:20]
        base = f"{self.source_id}:{kind}:{digest}"
        count = self._id_counts.get(base, 0)
        self._id_counts[base] = count + 1
        return base if count == 0 else f"{base}:{count}"

    def _append(self, **values: Any) -> None:
        self.elements.append(DocumentElement(order=self._order, **values))
        self._order += 1


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _paragraph_text(paragraph: Any) -> str:
    chunks: list[str] = []
    for node in _iter_final_view(paragraph):
        if node.tag == _TEXT_TAG and node.text:
            chunks.append(node.text)
        elif node.tag == _TAB_TAG:
            chunks.append("\t")
        elif node.tag == _BREAK_TAG:
            chunks.append("\n")
    return "".join(chunks)


def _cell_text(cell: Any) -> str:
    return "\n".join(
        text
        for child in cell.iterchildren()
        if child.tag == _PARAGRAPH_TAG and (text := _paragraph_text(child))
    )


def _iter_inline_payloads(paragraph: Any) -> Iterator[tuple[str, Any]]:
    for node in _iter_final_view(paragraph):
        if node.tag == _OLE_OBJECT_TAG:
            yield "embedded-object", node
        elif node.tag == _DRAWING_TAG:
            for blip in (child for child in node.iter() if child.tag == _BLIP_TAG):
                yield "image", blip
        elif node.tag == _IMAGE_DATA_TAG and not _is_embedded_object_preview(node):
            yield "image", node


def _is_embedded_object_preview(node: Any) -> bool:
    parent = node.getparent()
    while parent is not None:
        if parent.tag == _OBJECT_TAG:
            return any(child.tag == _OLE_OBJECT_TAG for child in parent.iter())
        parent = parent.getparent()
    return False


def _image_relationship_id(node: Any) -> str | None:
    return node.get(_REL_EMBED) or node.get(_REL_ID)


def _iter_final_view(root: Any) -> Iterator[Any]:
    yield root
    for child in root.iterchildren():
        if child.tag in _EXCLUDED_REVISIONS:
            continue
        yield from _iter_final_view(child)


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _contains_block_content(node: Any) -> bool:
    return any(child.tag in {_PARAGRAPH_TAG, _TABLE_TAG} for child in node.iter())


def _table_cell_positions(table: Any) -> list[_CellPosition]:
    raw_cells: list[tuple[Any, int, int, int, str | None]] = []
    for row_index, row in enumerate(child for child in table.iterchildren() if child.tag == _ROW_TAG):
        column_index = 0
        for cell in (child for child in row.iterchildren() if child.tag == _CELL_TAG):
            column_span = _grid_span(cell)
            raw_cells.append((cell, row_index, column_index, column_span, _vertical_merge(cell)))
            column_index += column_span

    continuation_ids: set[int] = set()
    row_spans: dict[int, int] = {}
    active: dict[int, int] = {}
    for index, (_, _, column_index, column_span, vertical_merge) in enumerate(raw_cells):
        covered_columns = range(column_index, column_index + column_span)
        if vertical_merge == "restart":
            row_spans[index] = 1
            for column in covered_columns:
                active[column] = index
        elif vertical_merge == "continue":
            starts = {active[column] for column in covered_columns if column in active}
            if len(starts) == 1:
                start = starts.pop()
                continuation_ids.add(index)
                row_spans[start] = row_spans.get(start, 1) + 1
            else:
                row_spans[index] = 1
        else:
            for column in covered_columns:
                active.pop(column, None)
            row_spans[index] = 1

    return [
        _CellPosition(
            element=cell,
            row_index=row_index,
            column_index=column_index,
            row_span=row_spans.get(index, 1),
            column_span=column_span,
        )
        for index, (cell, row_index, column_index, column_span, _) in enumerate(raw_cells)
        if index not in continuation_ids
    ]


def _grid_span(cell: Any) -> int:
    properties = cell.find(qn("w:tcPr"))
    grid_span = properties.find(qn("w:gridSpan")) if properties is not None else None
    value = grid_span.get(qn("w:val")) if grid_span is not None else None
    return max(1, int(value)) if value and value.isdigit() else 1


def _vertical_merge(cell: Any) -> str | None:
    properties = cell.find(qn("w:tcPr"))
    merge = properties.find(qn("w:vMerge")) if properties is not None else None
    if merge is None:
        return None
    return "restart" if merge.get(qn("w:val")) == "restart" else "continue"
