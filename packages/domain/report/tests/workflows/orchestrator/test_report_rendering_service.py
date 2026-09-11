from __future__ import annotations

import json
from pathlib import Path

from docx import Document

from crypto_agent_domain.report.workflows.report_lifecycle.services import (
    ReportRenderingInput,
    ReportRenderingService,
)
from crypto_agent_domain.report.domain.report_rendering import complete_render_context, pre_process_data


def _create_template(path: Path) -> None:
    doc = Document()
    doc.add_paragraph("{{ system_name }} 符合")
    doc.save(path)


def _docx_text(path: Path) -> str:
    doc = Document(path)
    return "\n".join(paragraph.text for paragraph in doc.paragraphs)


def test_pre_process_data_keeps_unselected_other_fields_blank() -> None:
    context = {
        "var_0_table_1": {
            "system": {
                "service": {
                    "people": {"v1": True, "v4": False, "other_name": "未提供"},
                    "object": {"v2": True, "v4": False, "other_name": "未提供"},
                    "network": {"v1": True, "v3": False, "other_name": "未提供"},
                    "scope": {"v5": True, "v6": False, "v6_number": "未提供"},
                },
                "link": {"v3": True, "v4": False, "other_name": "未提供"},
            }
        }
    }

    processed = pre_process_data(context)

    assert processed["var_0_table_1"]["system"]["service"]["people"]["other_name"] == ""
    assert processed["var_0_table_1"]["system"]["service"]["object"]["other_name"] == ""
    assert processed["var_0_table_1"]["system"]["service"]["network"]["other_name"] == ""
    assert processed["var_0_table_1"]["system"]["service"]["scope"]["v6_number"] == ""
    assert processed["var_0_table_1"]["system"]["link"]["other_name"] == ""


def test_pre_process_data_marks_selected_other_fields_missing() -> None:
    context = {
        "var_0_table_1": {
            "system": {
                "service": {
                    "people": {"v4": True, "other_name": "未提供"},
                }
            }
        }
    }

    processed = pre_process_data(context)

    assert "RichText" in type(processed["var_0_table_1"]["system"]["service"]["people"]["other_name"]).__name__


def test_render_context_contract_initializes_optional_template_fields() -> None:
    context = complete_render_context({"var_0_context_1": {"v1": "系统A"}})

    assert context["var_2_2_images"] == []
    assert context["var_A_8_images"] == []
    assert context["var_B_1_table_1"]["images"] == []
    assert context["var_B_5_table_1"]["text"] == {"name": "", "date": ""}


def test_report_rendering_service_renders_docx_from_writer_artifact(tmp_path: Path) -> None:
    template_path = tmp_path / "template.docx"
    generated_data_path = tmp_path / "generated.json"
    output_dir = tmp_path / "out"
    _create_template(template_path)
    generated_data_path.write_text(
        json.dumps({"section_1": {"system_name": "系统A"}}, ensure_ascii=False),
        encoding="utf-8",
    )

    result = ReportRenderingService().render(
        ReportRenderingInput(
            generated_data_path=str(generated_data_path),
            generated_data_roots=[str(tmp_path)],
            template_path=str(template_path),
            template_roots=[str(tmp_path)],
            output_dir=str(output_dir),
            output_root=str(tmp_path),
        )
    )

    assert result.status == "succeeded"
    output_path = Path(result.data["report_draft_path"])
    assert output_path.exists()
    assert output_path.suffix == ".docx"
    assert "系统A 符合" in _docx_text(output_path)


def test_report_rendering_service_rejects_template_outside_roots(tmp_path: Path) -> None:
    template_path = tmp_path / "template.docx"
    generated_data_path = tmp_path / "generated.json"
    allowed_root = tmp_path / "allowed"
    allowed_root.mkdir()
    _create_template(template_path)
    generated_data_path.write_text("{}", encoding="utf-8")

    result = ReportRenderingService().render(
        ReportRenderingInput(
            generated_data_path=str(generated_data_path),
            generated_data_roots=[str(tmp_path)],
            template_path=str(template_path),
            template_roots=[str(allowed_root)],
            output_dir=str(tmp_path / "out"),
            output_root=str(tmp_path),
        )
    )

    assert result.status == "failed"
    assert result.error_code.value == "tool_execution_failed"
    assert result.gate_results[0].gate == "render"


def test_report_rendering_service_rejects_generated_data_outside_roots(tmp_path: Path) -> None:
    template_path = tmp_path / "template.docx"
    generated_data_path = tmp_path / "generated.json"
    allowed_root = tmp_path / "allowed"
    allowed_root.mkdir()
    _create_template(template_path)
    generated_data_path.write_text("{}", encoding="utf-8")

    result = ReportRenderingService().render(
        ReportRenderingInput(
            generated_data_path=str(generated_data_path),
            generated_data_roots=[str(allowed_root)],
            template_path=str(template_path),
            template_roots=[str(tmp_path)],
            output_dir=str(tmp_path / "out"),
            output_root=str(tmp_path),
        )
    )

    assert result.status == "failed"
    assert result.error_details == {"error_class": "ValueError", "gate": "render"}


def test_report_rendering_service_reports_missing_template_variable(tmp_path: Path) -> None:
    template_path = tmp_path / "template.docx"
    generated_data_path = tmp_path / "generated.json"
    output_dir = tmp_path / "out"
    doc = Document()
    doc.add_paragraph("{{ custom_required_value.v1 }}")
    doc.save(template_path)
    generated_data_path.write_text("{}", encoding="utf-8")

    result = ReportRenderingService().render(
        ReportRenderingInput(
            generated_data_path=str(generated_data_path),
            generated_data_roots=[str(tmp_path)],
            template_path=str(template_path),
            template_roots=[str(tmp_path)],
            output_dir=str(output_dir),
            output_root=str(tmp_path),
        )
    )

    assert result.status == "failed"
    assert result.error_details == {
        "error_class": "UndefinedError",
        "gate": "render",
        "resource_ref": "custom_required_value",
    }
    assert result.data["missing_variable"] == "custom_required_value"
