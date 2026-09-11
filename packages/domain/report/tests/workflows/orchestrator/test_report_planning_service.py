from crypto_agent_domain.report.workflows.report_lifecycle.services import (
    ReportPlanningInput,
    ReportPlanningService,
)


def test_report_planning_service_loads_plan_and_schema_metadata() -> None:
    result = ReportPlanningService().load_plan()

    assert result.status == "succeeded"
    assert result.gate_results[0].passed is True
    plan = result.data["report_plan"]
    dependency_map = result.data["dependency_map"]
    prompt_map = result.data["prompt_map"]
    chapter_specs = result.data["chapter_specs"]

    chapter_ids = {item["id"] for item in plan}
    assert "assessment_objects" in chapter_ids
    assert "appendix_a_1" in chapter_ids
    assert "section_5_2" in chapter_ids
    assert dependency_map["section_5_2"] == [
        "appendix_a_1",
        "appendix_a_2",
        "appendix_a_3",
        "appendix_a_4",
        "appendix_a_5",
        "appendix_a_6",
        "appendix_a_7",
        "appendix_a_8",
    ]
    assert prompt_map["section_5_2"] == []
    assert "prompt_system_info_table" in prompt_map["system_info_table"]
    assert dependency_map["appendix_a_2"] == ["assessment_objects"]
    assert dependency_map["section_3_3_2_1"] == ["assessment_objects"]
    assert chapter_specs["section_2_4_3"]["evidence_requirements"][0]["requirement_id"] == "products"
    assert chapter_specs["section_5_2"]["evidence_requirements"] == []


def test_report_planning_service_rejects_dependency_missing_from_selected_plan() -> None:
    result = ReportPlanningService().load_plan(ReportPlanningInput(chapter_ids=["section_5_2"]))

    assert result.status == "failed"
    assert result.error_code.value == "schema_mismatch"
    assert any(gate.error_details.get("section_id") == "section_5_2" for gate in result.gate_results)


def test_report_planning_service_rejects_unknown_selected_chapter() -> None:
    result = ReportPlanningService().load_plan(ReportPlanningInput(chapter_ids=["missing_section"]))

    assert result.status == "failed"
    assert any(gate.error_code and gate.error_code.value == "section_not_found" for gate in result.gate_results)
