from __future__ import annotations

from types import SimpleNamespace

import pytest
from docx import Document

from crypto_agent_domain.report.workflows.report_lifecycle.harness.smoke_real_inputs import (
    _extraction_step_status,
    _read_text_preview,
)


def test_smoke_reader_rejects_unsupported_or_empty_inputs(tmp_path) -> None:
    unsupported = tmp_path / "input.bin"
    unsupported.write_bytes(b"metadata only")
    with pytest.raises(ValueError, match="unsupported"):
        _read_text_preview(unsupported)

    empty_docx = tmp_path / "empty.docx"
    Document().save(empty_docx)
    with pytest.raises(ValueError, match="no extractable text"):
        _read_text_preview(empty_docx)


def test_smoke_reader_includes_docx_table_text(tmp_path) -> None:
    path = tmp_path / "table.docx"
    document = Document()
    table = document.add_table(rows=1, cols=2)
    table.cell(0, 0).text = "系统名称"
    table.cell(0, 1).text = "测试系统"
    document.save(path)

    assert "系统名称 | 测试系统" in _read_text_preview(path)


def test_smoke_extraction_requires_at_least_one_accepted_field() -> None:
    assert _extraction_step_status(SimpleNamespace(issues=(), accepted_mapped_claim_count=1)) == "passed"
    assert _extraction_step_status(SimpleNamespace(issues=(), accepted_mapped_claim_count=0)) == "failed"
    assert _extraction_step_status(SimpleNamespace(issues=("bad",), accepted_mapped_claim_count=1)) == "failed"
