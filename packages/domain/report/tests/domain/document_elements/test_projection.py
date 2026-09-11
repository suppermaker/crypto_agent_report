from pathlib import Path

from docx import Document

from crypto_agent_domain.report.domain.document_elements import (
    locate_projected_range,
    parse_docx_elements,
    project_document_text,
)


def test_projection_preserves_text_order_and_element_coordinates(tmp_path: Path) -> None:
    path = tmp_path / "source.docx"
    document = Document()
    document.add_paragraph("before")
    table = document.add_table(rows=1, cols=1)
    table.cell(0, 0).text = "inside"
    document.add_paragraph("after")
    document.save(path)

    projected = project_document_text(parse_docx_elements(path, source_id="source"))

    assert projected.text == "before\ninside\nafter"
    inside_start = projected.text.index("inside")
    located = locate_projected_range(projected, inside_start, inside_start + len("inside"))
    assert len(located) == 1
    assert located[0].table_index == 0
    assert located[0].row_index == 0
    assert located[0].column_index == 0
    assert projected.structure_hash


def test_projection_is_stable_for_same_package(tmp_path: Path) -> None:
    path = tmp_path / "source.docx"
    document = Document()
    document.add_paragraph("stable")
    document.save(path)

    manifest = parse_docx_elements(path, source_id="source")
    assert project_document_text(manifest) == project_document_text(manifest)
