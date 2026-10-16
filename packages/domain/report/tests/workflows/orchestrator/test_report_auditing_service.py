from __future__ import annotations

from pathlib import Path

from docx import Document

from crypto_agent_domain.report.workflows.report_lifecycle.services import (
    ReportAuditingInput,
    ReportAuditingService,
)


def _write_docx(path: Path, text: str) -> None:
    doc = Document()
    doc.add_paragraph(text)
    doc.save(path)


def test_report_auditing_service_outputs_passed_audit_result(tmp_path: Path) -> None:
    report_path = tmp_path / "report.docx"
    _write_docx(report_path, "系统A 密码应用测评结论：符合")

    result = ReportAuditingService().audit(
        ReportAuditingInput(
            report_draft_path=str(report_path),
            report_draft_roots=[str(tmp_path)],
            key_info={"system_name": "系统A"},
        )
    )

    assert result.status == "succeeded"
    audit_result = result.data["audit_result"]
    assert audit_result["passed"] is True
    assert audit_result["integrity_passed"] is True
    assert audit_result["consistency_passed"] is True
    assert audit_result["issues"] == []


def test_report_auditing_service_outputs_structured_issues(tmp_path: Path) -> None:
    report_path = tmp_path / "report.docx"
    _write_docx(report_path, "{{ missing_var }}")

    result = ReportAuditingService().audit(
        ReportAuditingInput(
            report_draft_path=str(report_path),
            report_draft_roots=[str(tmp_path)],
            key_info={"system_name": "系统A"},
        )
    )

    assert result.status == "succeeded"
    audit_result = result.data["audit_result"]
    assert audit_result["passed"] is False
    issue_codes = {issue["code"] for issue in audit_result["issues"]}
    assert {"integrity", "consistency"}.issubset(issue_codes)


def test_report_auditing_service_rejects_report_outside_roots(tmp_path: Path) -> None:
    report_path = tmp_path / "report.docx"
    allowed_root = tmp_path / "allowed"
    allowed_root.mkdir()
    _write_docx(report_path, "系统A 符合")

    result = ReportAuditingService().audit(
        ReportAuditingInput(
            report_draft_path=str(report_path),
            report_draft_roots=[str(allowed_root)],
            key_info={"system_name": "系统A"},
        )
    )

    assert result.status == "failed"
    assert result.error_details == {"error_class": "ValueError", "gate": "audit"}


def test_report_auditing_service_reports_non_blocking_count_mismatch(tmp_path: Path) -> None:
    report_path = tmp_path / "report.docx"
    _write_docx(report_path, "系统A 密码应用测评结论：符合")

    result = ReportAuditingService().audit(
        ReportAuditingInput(
            report_draft_path=str(report_path),
            report_draft_roots=[str(tmp_path)],
            key_info={
                "system_name": "系统A",
                "section_5_2": {"var_5_2_table_1": {"v1": 33, "v2": 7, "v3": 1, "v4": 0}},
                "section_6": {"var_6_content_1": {"v1": 0, "v2": 5, "v3": 0}},
                "front_overall_3_1": {"var_0_context_3_1": {"v2": 41, "v3": 0, "v5": 33, "v6": 7, "v7": 1}},
            },
        )
    )

    assert result.status == "succeeded"
    audit_result = result.data["audit_result"]
    assert audit_result["passed"] is False
    assert any("section_5_2 缺陷项数为 8" in issue["message"] for issue in audit_result["issues"])


def test_report_auditing_service_accepts_matching_counts(tmp_path: Path) -> None:
    report_path = tmp_path / "report.docx"
    _write_docx(report_path, "系统A 密码应用测评结论：符合")

    result = ReportAuditingService().audit(
        ReportAuditingInput(
            report_draft_path=str(report_path),
            report_draft_roots=[str(tmp_path)],
            key_info={
                "system_name": "系统A",
                "section_5_2": {"var_5_2_table_1": {"v1": 33, "v2": 7, "v3": 1, "v4": 0}},
                "section_6": {"var_6_content_1": {"v1": 0, "v2": 8, "v3": 0}},
                "front_overall_3_1": {"var_0_context_3_1": {"v2": 41, "v3": 0, "v5": 33, "v6": 7, "v7": 1}},
            },
        )
    )

    assert result.status == "succeeded"
    assert result.data["audit_result"]["passed"] is True


def test_report_auditing_service_reports_overall_problem_detail(tmp_path: Path) -> None:
    report_path = tmp_path / "report.docx"
    _write_docx(report_path, "系统A 密码应用测评结论：符合")

    result = ReportAuditingService().audit(
        ReportAuditingInput(
            report_draft_path=str(report_path),
            report_draft_roots=[str(tmp_path)],
            key_info={
                "system_name": "系统A",
                "front_overall_3_3": {"var_0_context_3_3": {"v1": "采用安全通信链路。存在问题：证书配置不足。"}},
            },
        )
    )

    assert result.status == "succeeded"
    audit_result = result.data["audit_result"]
    assert audit_result["passed"] is False
    assert any("front_overall_3_3 总体评价包含问题/建议/风险表述" in issue["message"] for issue in audit_result["issues"])


def test_report_auditing_service_reports_section_6_risk_level_mismatch(tmp_path: Path) -> None:
    report_path = tmp_path / "report.docx"
    _write_docx(report_path, "系统A 密码应用测评结论：符合")

    result = ReportAuditingService().audit(
        ReportAuditingInput(
            report_draft_path=str(report_path),
            report_draft_roots=[str(tmp_path)],
            key_info={
                "system_name": "系统A",
                "section_6": {
                    "var_6_table_1": {
                        "rooms": [
                            {"idx": 1, "v3": "存在风险，因此，风险等级为高。", "v4": 0, "v5": 1, "v6": 0},
                            {"idx": 2, "v3": "存在风险，因此，风险等级为低。", "v4": 0, "v5": 1, "v6": 1},
                        ],
                        "v2": 0,
                        "v3": 2,
                        "v4": 0,
                    },
                    "var_6_content_1": {"v1": 0, "v2": 2, "v3": 0},
                },
            },
        )
    )

    assert result.status == "succeeded"
    audit_result = result.data["audit_result"]
    assert audit_result["passed"] is False
    assert any("section_6 第 1 条风险分析文本等级为高" in issue["message"] for issue in audit_result["issues"])
    assert any("section_6 第 2 条风险等级标记 v4/v5/v6 不唯一" in issue["message"] for issue in audit_result["issues"])


def test_report_auditing_service_accepts_situation_only_overall_text(tmp_path: Path) -> None:
    report_path = tmp_path / "report.docx"
    _write_docx(report_path, "系统A 密码应用测评结论：符合")

    result = ReportAuditingService().audit(
        ReportAuditingInput(
            report_draft_path=str(report_path),
            report_draft_roots=[str(tmp_path)],
            key_info={
                "system_name": "系统A",
                "front_overall_3_3": {"var_0_context_3_3": {"v1": "采用安全通信链路和合规密码算法。"}},
            },
        )
    )

    assert result.status == "succeeded"
    assert result.data["audit_result"]["passed"] is True


def test_report_auditing_service_blocks_missing_required_evidence(tmp_path: Path) -> None:
    report_path = tmp_path / "report.docx"
    _write_docx(report_path, "\u7cfb\u7edfA \u5bc6\u7801\u5e94\u7528\u6d4b\u8bc4\u7ed3\u8bba\uff1a\u7b26\u5408")

    result = ReportAuditingService().audit(
        ReportAuditingInput(
            report_draft_path=str(report_path),
            report_draft_roots=[str(tmp_path)],
            key_info={"system_name": "\u7cfb\u7edfA"},
            evidence_quality_reports={
                "section_4_1": {
                    "missing_required_count": 1,
                    "status": "generated_with_insufficient_material",
                }
            },
        )
    )

    audit_result = result.data["audit_result"]
    assert audit_result["passed"] is False
    assert audit_result["evidence_passed"] is False
    assert audit_result["issues"] == [
        {
            "code": "evidence_coverage",
            "message": (
                "chapter section_4_1 has insufficient required evidence: "
                "missing_required_count=1, status=generated_with_insufficient_material"
            ),
            "section_id": "section_4_1",
            "evidence_ref": None,
        }
    ]



def test_report_auditing_service_blocks_missing_evidence_quality_report(tmp_path: Path) -> None:
    report_path = tmp_path / "report.docx"
    _write_docx(report_path, "\u7cfb\u7edfA \u5bc6\u7801\u5e94\u7528\u6d4b\u8bc4\u7ed3\u8bba\uff1a\u7b26\u5408")
    result = ReportAuditingService().audit(
        ReportAuditingInput(
            report_draft_path=str(report_path),
            report_draft_roots=[str(tmp_path)],
            key_info={"system_name": "\u7cfb\u7edfA"},
            required_evidence_chapter_ids=["section_4_1"],
        )
    )
    audit = result.data["audit_result"]
    assert audit["passed"] is False
    assert audit["evidence_passed"] is False
    assert audit["issues"][0]["code"] == "evidence_report_missing"
