from __future__ import annotations

import pytest

from crypto_agent_domain.report.domain.score_summary.quantitative import (
    calculate_5_2_summary,
    parse_score,
)


def _complete_appendices(score: object = 1.0) -> dict:
    specs = {
        "appendix_a_1": (["identity", "access_integrity", "surveillance_integrity"], True),
        "appendix_a_2": (["identity", "comm_integrity", "data_confidentiality", "nac_integrity", "access_auth"], True),
        "appendix_a_3": (["identity", "channel_sercurity", "information_integrity", "label_integrity", "log_integrity", "program_integrity"], True),
        "appendix_a_4": (["identity", "control_integrity", "label_integrity", "transmission_confidentiality", "storage_confidentiality", "transmission_integrity", "storage_integrity", "non_repudiation"], True),
        "appendix_a_5": (["security_management", "key_management", "operate_procedure", "revision_policy", "release_process", "record_retention"], False),
        "appendix_a_6": (["understand_system", "job_responsibility", "train_evaluation", "personnel_evaluation", "confidentiality_departure"], False),
        "appendix_a_7": (["application_plan", "management_strategy", "implementation_plan", "security_assessment", "attack_defense"], False),
        "appendix_a_8": (["emergency_strategy", "incident_handle", "report_situation"], False),
    }
    return {
        chapter: {f"var_A_{index}_table_1": {unit: {"score" if technical else "v3": score} for unit in units}}
        for index, (chapter, (units, technical)) in enumerate(specs.items(), start=1)
    }


def test_calculate_5_2_summary_scores_complete_compliance() -> None:
    result = calculate_5_2_summary(_complete_appendices())

    table = result["var_5_2_table_1"]
    assert table["v1"] == 41
    assert table["v2"] == table["v3"] == table["v4"] == 0
    assert table["v5"] == 100.0


def test_calculate_5_2_summary_rejects_missing_unit_score() -> None:
    data = _complete_appendices()
    del data["appendix_a_1"]["var_A_1_table_1"]["identity"]["score"]

    with pytest.raises(ValueError, match="required score is missing"):
        calculate_5_2_summary(data)


def test_calculate_5_2_summary_accepts_official_adjusted_score_format() -> None:
    data = _complete_appendices()
    data["appendix_a_1"]["var_A_1_table_1"]["identity"]["score"] = (
        "调整前分值：0.4375调整后分值：0.4818"
    )

    result = calculate_5_2_summary(data)

    assert result["var_5_2_table_1"]["physical_environment"]["rooms"][0]["v5"] == 0.4818


def test_calculate_5_2_summary_keeps_fully_not_applicable_layer() -> None:
    data = _complete_appendices()
    for unit in data["appendix_a_1"]["var_A_1_table_1"].values():
        unit["score"] = "/"

    result = calculate_5_2_summary(data)

    assert result["var_5_2_table_1"]["physical_environment"]["score"] == "/"


@pytest.mark.parametrize("value", ["unknown", 1.2, -0.1, True, None])
def test_parse_score_rejects_invalid_values(value: object) -> None:
    with pytest.raises(ValueError):
        parse_score(value, field="appendix.unit")
