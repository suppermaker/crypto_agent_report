from __future__ import annotations

import pytest
from pydantic import ValidationError

from crypto_agent_domain.report.domain.material_extraction import (
    FIELD_DEFINITIONS,
    FIELD_GROUPS,
    SegmentationConfig,
    TextSource,
    FieldDefinition,
    FieldGroup,
)


def test_manifest_has_24_groups_and_covers_every_legacy_leaf_once() -> None:
    paths = [field.field_path for group in FIELD_GROUPS for field in group.fields]

    assert len(FIELD_GROUPS) == 24
    assert len(paths) == 165
    assert len(set(paths)) == 165
    assert set(paths) == set(FIELD_DEFINITIONS)


def test_array_schema_is_strict_and_has_declared_entity_identity() -> None:
    definition = FIELD_DEFINITIONS["被测系统核心信息-dSystemAssetPasswordProducts"]

    assert definition.cardinality == "many"
    assert definition.value_schema["items"]["additionalProperties"] is False
    assert definition.value_schema["items"]["required"] == ["name"]
    assert definition.entity_identity_fields == ("name", "manufacturer", "certificateNumber")


def test_domain_models_forbid_unknown_fields() -> None:
    with pytest.raises(ValidationError, match="extra_forbidden"):
        TextSource(
            source_id="source-1",
            source_type="uploaded_file",
            source_ref="file-1",
            source_name="材料.txt",
            content_hash="abc",
            content="正文",
            unknown=True,
        )


def test_segmentation_config_rejects_invalid_windows() -> None:
    with pytest.raises(ValidationError, match="target_tokens"):
        SegmentationConfig(target_tokens=11, max_tokens=10)
    with pytest.raises(ValidationError, match="overlap_tokens"):
        SegmentationConfig(target_tokens=10, max_tokens=10, overlap_tokens=10)


def test_typed_schema_declares_enums_numbers_dates_and_dependencies() -> None:
    assert FIELD_DEFINITIONS["核心信息表-bIsCloudDepend"].value_schema["enum"] == ["是", "否"]
    assert FIELD_DEFINITIONS["核心信息表-bPwdProductTotal"].value_schema["type"] == "integer"
    assert "pattern" in FIELD_DEFINITIONS["测评过程-preparation_process_start_date"].value_schema
    constraint = FIELD_DEFINITIONS["核心信息表-bCloudPlatformName"].constraints[0]
    assert constraint["field_path"] == "核心信息表-bIsCloudDepend"
    assert "其他" in FIELD_DEFINITIONS["核心信息表-bNetCoverage"].value_schema["enum"]
    assert FIELD_DEFINITIONS[
        "测评项目组成员-assessment_team_member_exam_pass_time"
    ].value_schema["format"] == "date"


def test_field_groups_and_retrieval_queries_must_be_non_empty() -> None:
    definition = FIELD_GROUPS[0].fields[0]
    with pytest.raises(ValidationError, match="fields"):
        FieldGroup(group_id="empty", title="empty", fields=())
    with pytest.raises(ValidationError, match="retrieval_queries"):
        FieldDefinition(**{**definition.model_dump(), "retrieval_queries": ()})
    with pytest.raises(ValidationError, match="searchable text"):
        FieldDefinition(**{**definition.model_dump(), "retrieval_queries": ("   ",)})


def test_assessment_team_fields_support_multiple_entities() -> None:
    definition = FIELD_DEFINITIONS["测评项目组成员-assessment_team_member_name"]
    assert definition.cardinality == "entity_property_many"
