from __future__ import annotations

from base64 import b64decode
from pathlib import Path

from docx import Document
from docx.oxml import parse_xml
from docx.shared import Inches

from crypto_agent_domain.report.domain.document_elements import (
    DocumentElementType,
    parse_docx_elements,
)


_PNG_1PX = b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
)


def test_parser_preserves_body_and_table_structure_order(tmp_path: Path) -> None:
    path = tmp_path / "ordered.docx"
    document = Document()
    document.add_paragraph("before")
    table = document.add_table(rows=2, cols=2)
    table.cell(0, 0).text = "A"
    table.cell(0, 1).text = "B"
    table.cell(1, 0).text = "C"
    table.cell(1, 1).text = "D"
    document.add_paragraph("after")
    document.save(path)

    manifest = parse_docx_elements(path, source_id="case-source")
    elements = manifest.elements

    assert [element.order for element in elements] == list(range(len(elements)))
    top_level = [element for element in elements if element.parent_element_id is None]
    assert [(element.element_type, element.text) for element in top_level] == [
        (DocumentElementType.PARAGRAPH, "before"),
        (DocumentElementType.TABLE, ""),
        (DocumentElementType.PARAGRAPH, "after"),
    ]
    cells = [element for element in elements if element.element_type == DocumentElementType.TABLE_CELL]
    assert [(cell.row_index, cell.column_index, cell.text) for cell in cells] == [
        (0, 0, "A"),
        (0, 1, "B"),
        (1, 0, "C"),
        (1, 1, "D"),
    ]
    assert all(cell.parent_element_id == top_level[1].element_id for cell in cells)


def test_parser_records_merged_cell_spans_without_duplicate_cell(tmp_path: Path) -> None:
    path = tmp_path / "merged.docx"
    document = Document()
    table = document.add_table(rows=2, cols=3)
    table.cell(0, 0).merge(table.cell(0, 1)).text = "horizontal"
    table.cell(0, 2).merge(table.cell(1, 2)).text = "vertical"
    document.save(path)

    cells = [
        element
        for element in parse_docx_elements(path).elements
        if element.element_type == DocumentElementType.TABLE_CELL
    ]

    horizontal = next(cell for cell in cells if cell.text == "horizontal")
    vertical = next(cell for cell in cells if cell.text == "vertical")
    assert horizontal.column_span == 2
    assert horizontal.row_span == 1
    assert vertical.column_span == 1
    assert vertical.row_span == 2
    assert len(cells) == 4


def test_parser_emits_image_and_embedded_object_at_paragraph_position(tmp_path: Path) -> None:
    image_path = tmp_path / "pixel.png"
    image_path.write_bytes(_PNG_1PX)
    path = tmp_path / "payloads.docx"
    document = Document()
    paragraph = document.add_paragraph("payloads")
    paragraph.add_run().add_picture(str(image_path), width=Inches(0.1))
    paragraph._p.append(
        parse_xml(
            '<w:object xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
            'xmlns:o="urn:schemas-microsoft-com:office:office" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            '<o:OLEObject Type="Embed" ProgID="Visio.Drawing" r:id="rIdMissing"/>'
            "</w:object>"
        )
    )
    document.save(path)

    manifest = parse_docx_elements(path, source_id="payload-source")
    paragraph_element = next(
        element for element in manifest.elements if element.element_type == DocumentElementType.PARAGRAPH
    )
    image = next(element for element in manifest.elements if element.element_type == DocumentElementType.IMAGE)
    embedded = next(
        element
        for element in manifest.elements
        if element.element_type == DocumentElementType.EMBEDDED_OBJECT
    )

    assert image.parent_element_id == paragraph_element.element_id
    assert image.inline_offset == 0
    assert image.target_part == "/word/media/image1.png"
    assert image.content_type == "image/png"
    assert image.content_hash
    assert embedded.parent_element_id == paragraph_element.element_id
    assert embedded.inline_offset == 1
    assert embedded.relationship_id == "rIdMissing"
    assert embedded.object_program_id == "Visio.Drawing"


def test_element_ids_are_stable_for_identical_package_and_source_id(tmp_path: Path) -> None:
    path = tmp_path / "stable.docx"
    document = Document()
    document.add_paragraph("stable")
    document.save(path)

    first = parse_docx_elements(path, source_id="source-a")
    second = parse_docx_elements(path, source_id="source-a")

    assert first.package_sha256 == second.package_sha256
    assert [element.element_id for element in first.elements] == [
        element.element_id for element in second.elements
    ]


def test_parser_traverses_content_controls_and_uses_final_revision_view(tmp_path: Path) -> None:
    path = tmp_path / "content-controls.docx"
    document = Document()
    body = document.element.body
    body.insert(
        len(body) - 1,
        parse_xml(
            '<w:sdt xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            "<w:sdtPr/><w:sdtContent>"
            '<w:p><w:r><w:t>control</w:t></w:r>'
            '<w:ins><w:r><w:t> inserted</w:t></w:r></w:ins>'
            '<w:del><w:r><w:delText> deleted</w:delText></w:r></w:del>'
            "</w:p>"
            '<w:customXml><w:p><w:r><w:t>custom</w:t></w:r></w:p></w:customXml>'
            "</w:sdtContent></w:sdt>"
        ),
    )
    document.save(path)

    manifest = parse_docx_elements(path)
    paragraph_texts = [
        element.text
        for element in manifest.elements
        if element.element_type == DocumentElementType.PARAGRAPH
    ]

    assert "control inserted" in paragraph_texts
    assert "custom" in paragraph_texts
    assert all("deleted" not in text for text in paragraph_texts)
    assert manifest.revision_view.value == "final"
    assert manifest.issues == ()


def test_parser_reports_unknown_wrapper_instead_of_silently_flattening(tmp_path: Path) -> None:
    path = tmp_path / "unknown-wrapper.docx"
    document = Document()
    document.element.body.insert(
        len(document.element.body) - 1,
        parse_xml(
            '<x:container xmlns:x="urn:example" '
            'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            '<w:p><w:r><w:t>must not be silently accepted</w:t></w:r></w:p>'
            "</x:container>"
        ),
    )
    document.save(path)

    manifest = parse_docx_elements(path)

    assert all("must not" not in element.text for element in manifest.elements)
    assert len(manifest.issues) == 1
    assert manifest.issues[0].code == "unknown_block_element"
    assert manifest.issues[0].xml_tag == "{urn:example}container"
