from __future__ import annotations

import pytest

from crypto_agent_domain.report.domain.material_extraction import (
    ClaimValidationError,
    EvidenceQuote,
    ExtractedClaim,
    ResolvedClaim,
    SegmentationConfig,
    TextEvidenceAnchor,
    TextSource,
    content_hash,
    merge_claims,
    project_legacy,
    segment_source,
    validate_extracted_claim,
    validate_resolved_constraints,
    apply_resolved_constraints,
)


def _validated(
    field_path: str,
    value: object,
    text: str,
    quote: str,
    source_id: str = "source-1",
    entity_id: str | None = None,
):
    source = TextSource(
        source_id=source_id,
        source_type="uploaded_file",
        source_ref=source_id,
        source_name=f"{source_id}.txt",
        content_hash=content_hash(text),
        content=text,
    )
    segment = segment_source(source, SegmentationConfig(target_tokens=20, max_tokens=20, overlap_tokens=0))[0]
    evidence = [EvidenceQuote(segment_id=segment.segment_id, quote=quote)]
    if entity_id is not None and text != quote:
        evidence.append(EvidenceQuote(segment_id=segment.segment_id, quote=text))
    if isinstance(value, list):
        evidence = [
            EvidenceQuote(
                segment_id=segment.segment_id,
                quote=str(property_value),
                entity_index=index,
                property_path=str(property_name),
            )
            for index, item in enumerate(value)
            if isinstance(item, dict)
            for property_name, property_value in item.items()
        ]
    return validate_extracted_claim(
        ExtractedClaim(
            field_path=field_path,
            value=value,
            evidence=tuple(evidence),
            entity_id=entity_id,
        ),
        segments={segment.segment_id: segment},
        extractor_run_id="run-1",
    )


def test_quote_validation_maps_every_exact_occurrence_to_source_offsets() -> None:
    claim = _validated("系统名称", "青岛系统", "青岛系统，以及青岛系统。", "青岛系统")

    assert len(claim.anchors) == 2
    assert [(anchor.source_char_start, anchor.source_char_end) for anchor in claim.anchors] == [(0, 4), (7, 11)]


def test_validation_rejects_unknown_field_segment_quote_and_value_shape() -> None:
    source = TextSource(
        source_id="s",
        source_type="uploaded_file",
        source_ref="s",
        source_name="s.txt",
        content_hash=content_hash("系统名称为A。"),
        content="系统名称为A。",
    )
    segment = segment_source(source)[0]
    segments = {segment.segment_id: segment}

    with pytest.raises(ClaimValidationError, match="unknown_field"):
        validate_extracted_claim(
            ExtractedClaim(field_path="fake", value="x", evidence=(EvidenceQuote(segment_id=segment.segment_id, quote="系统"),)),
            segments=segments,
            extractor_run_id="run",
        )

    with pytest.raises(ClaimValidationError, match="value_not_supported_by_evidence"):
        _validated("系统名称", "系统B", "系统名称为系统A", "系统A")
    with pytest.raises(ClaimValidationError, match="value_not_supported_by_evidence"):
        _validated("系统名称", "系统A", "系统AB", "系统AB")
    with pytest.raises(ClaimValidationError, match="value_not_supported_by_evidence"):
        _validated("系统名称", "系统A", "系统AB", "系统A")
    with pytest.raises(ClaimValidationError, match="value_not_supported_by_evidence"):
        _validated("核心信息表-bPwdProductTotal", 2, "数量20", "20")
    with pytest.raises(ClaimValidationError, match="value_not_supported_by_evidence"):
        _validated("核心信息表-bPwdProductTotal", 2, "数量20", "2")
    with pytest.raises(ClaimValidationError, match="value_not_supported_by_evidence"):
        _validated("核心信息表-bIsCloudDepend", "是", "是否依赖云", "是否")
    with pytest.raises(ClaimValidationError, match="value_not_supported_by_evidence"):
        _validated("核心信息表-bIsCloudDepend", "是", "是否依赖云", "是")
    with pytest.raises(ClaimValidationError, match="value_not_supported_by_evidence"):
        _validated("核心信息表-bIsCloudDepend", "是", "本系统不是。", "是")
    with pytest.raises(ClaimValidationError, match="value_not_supported_by_evidence"):
        _validated("核心信息表-bIsCloudDepend", "否", "请确认是否。", "否")
    with pytest.raises(ClaimValidationError, match="value_not_supported_by_evidence"):
        _validated("核心信息表-bIsCloudDepend", "是", "是不是依赖云。", "是")
    with pytest.raises(ClaimValidationError, match="unexpected_entity_id"):
        _validated("系统名称", "系统A", "系统A", "系统A", entity_id="not-allowed")
    with pytest.raises(ClaimValidationError, match="array_too_short"):
        _validated("被测系统核心信息-dSystemAssetPasswordProducts", [], "没有产品", "没有产品")
    with pytest.raises(ClaimValidationError, match="value_not_supported_by_evidence"):
        _validated("核心信息表-bPwdProductStatus", "使用", "未使用。", "使用")
    assert _validated(
        "核心信息表-bPwdProductStatus", "使用", "密码产品已投入使用中。", "使用"
    ).value == "使用"

    multi_source = TextSource(
        source_id="multi",
        source_type="uploaded_file",
        source_ref="multi",
        source_name="multi.txt",
        content_hash=content_hash("非对称算法包括SM2和RSA2048。"),
        content="非对称算法包括SM2和RSA2048。",
    )
    multi_segment = segment_source(multi_source)[0]
    multi = validate_extracted_claim(
        ExtractedClaim(
            field_path="核心信息表-bAlgAsym",
            value="SM2、RSA2048",
            evidence=(
                EvidenceQuote(segment_id=multi_segment.segment_id, quote="SM2"),
                EvidenceQuote(segment_id=multi_segment.segment_id, quote="RSA2048"),
            ),
        ),
        segments={multi_segment.segment_id: multi_segment},
        extractor_run_id="multi-run",
    )
    assert multi.value == "SM2、RSA2048"


def test_typed_lexical_support_uses_complete_source_tokens_and_canonical_dates() -> None:
    with pytest.raises(ClaimValidationError, match="value_not_supported_by_evidence"):
        _validated("核心信息表-bServiceUserNum", 2, "用户数量为-2", "2")
    with pytest.raises(ClaimValidationError, match="value_not_supported_by_evidence"):
        _validated("核心信息表-bServiceUserNum", 2, "用户数量为2.5万", "2")
    with pytest.raises(ClaimValidationError, match="value_not_supported_by_evidence"):
        _validated("核心信息表-bFilingCertNo", "GM2025", "证书GM2025-001", "GM2025")

    date = _validated(
        "核心信息表-bEvaluateTime",
        "2026/2/2",
        "测评时间为2026年2月2日。",
        "2026年2月2日",
    )
    assert date.value == "2026/2/2"
    exam_date = _validated(
        "测评项目组成员-assessment_team_member_exam_pass_time",
        "2026/2/2",
        "张三考核通过时间为2026-02-02。",
        "2026-02-02",
        entity_id="张三",
    )
    assert exam_date.value == "2026/2/2"
    with pytest.raises(ClaimValidationError, match="invalid_calendar_date"):
        _validated("核心信息表-cEditorDate", "2026/99/99", "2026/99/99", "2026/99/99")


def test_nfkc_expansion_does_not_shift_source_boundary_checks() -> None:
    claim = _validated("系统名称", "A", "ﬁ A", "A")
    assert claim.anchors[0].segment_char_start == 2


def test_repeated_quote_keeps_only_occurrence_that_supports_the_typed_value() -> None:
    claim = _validated("核心信息表-bIsCloudDepend", "是", "是否依赖云平台：是。", "是")
    assert [(anchor.segment_char_start, anchor.segment_char_end) for anchor in claim.anchors] == [(8, 9)]


def test_array_evidence_rejects_unknown_property_or_entity_index() -> None:
    source = TextSource(
        source_id="array-extra",
        source_type="uploaded_file",
        source_ref="array-extra",
        source_name="array-extra.txt",
        content_hash=content_hash("SSL VPN 噪声"),
        content="SSL VPN 噪声",
    )
    segment = segment_source(source)[0]
    segments = {segment.segment_id: segment}
    with pytest.raises(ClaimValidationError, match="unexpected_property_evidence"):
        validate_extracted_claim(
            ExtractedClaim(
                field_path="被测系统核心信息-dSystemAssetPasswordProducts",
                value=[{"name": "SSL VPN"}],
                evidence=(
                    EvidenceQuote(segment_id=segment.segment_id, quote="SSL VPN", entity_index=0, property_path="name"),
                    EvidenceQuote(segment_id=segment.segment_id, quote="噪声", entity_index=99, property_path="fake"),
                ),
            ),
            segments={segment.segment_id: segment},
            extractor_run_id="run",
        )
    with pytest.raises(ClaimValidationError, match="unknown_segment"):
        validate_extracted_claim(
            ExtractedClaim(field_path="系统名称", value="A", evidence=(EvidenceQuote(segment_id="fake", quote="系统"),)),
            segments=segments,
            extractor_run_id="run",
        )
    with pytest.raises(ClaimValidationError, match="quote_not_found"):
        validate_extracted_claim(
            ExtractedClaim(field_path="系统名称", value="A", evidence=(EvidenceQuote(segment_id=segment.segment_id, quote="不存在"),)),
            segments=segments,
            extractor_run_id="run",
        )
    with pytest.raises(ClaimValidationError, match="expected_array"):
        validate_extracted_claim(
            ExtractedClaim(
                field_path="被测系统核心信息-dSystemAssetPasswordProducts",
                value="not-array",
                evidence=(EvidenceQuote(segment_id=segment.segment_id, quote="系统"),),
            ),
            segments=segments,
            extractor_run_id="run",
        )
    with pytest.raises(ClaimValidationError, match="missing_properties"):
        validate_extracted_claim(
            ExtractedClaim(
                field_path="被测系统核心信息-dSystemAssetPasswordProducts",
                value=[{"manufacturer": "厂商"}],
                evidence=(EvidenceQuote(segment_id=segment.segment_id, quote="系统"),),
            ),
            segments=segments,
            extractor_run_id="run",
        )
    with pytest.raises(ClaimValidationError, match="string_too_short"):
        validate_extracted_claim(
            ExtractedClaim(
                field_path="被测系统核心信息-dSystemAssetPasswordProducts",
                value=[{"name": "VPN", "manufacturer": ""}],
                evidence=(EvidenceQuote(segment_id=segment.segment_id, quote="VPN", entity_index=0, property_path="name"),),
            ),
            segments=segments,
            extractor_run_id="run",
        )


def test_merge_combines_identical_values_and_marks_equal_authority_conflict() -> None:
    first = _validated("系统名称", "系统A", "系统名称为系统A。", "系统A", "s1")
    duplicate = _validated("系统名称", "系统A", "本次测评对象是系统A。", "系统A", "s2")
    conflicting = _validated("系统名称", "系统B", "旧文档写作系统B。", "系统B", "s3")

    merged = merge_claims([first, duplicate])
    conflict = merge_claims([first, conflicting])

    assert merged[0].status == "accepted"
    assert len(merged[0].anchors) == 2
    assert conflict[0].status == "conflicted"
    assert conflict[0].value is None
    assert {candidate.value for candidate in conflict[0].candidate_claims} == {"系统A", "系统B"}


def test_merge_uses_only_explicit_source_precedence() -> None:
    old = _validated("系统名称", "旧系统", "旧系统", "旧系统", "old")
    authoritative = _validated("系统名称", "新系统", "新系统", "新系统", "new")

    result = merge_claims([old, authoritative], source_precedence={"old": 1, "new": 2})

    assert result[0].status == "accepted"
    assert result[0].value == "新系统"
    assert result[0].resolution_reason == "explicit_source_precedence"


def test_source_supersession_does_not_override_unrelated_source() -> None:
    old = _validated("系统名称", "旧系统", "旧系统", "旧系统", "old")
    corrected = _validated("系统名称", "更正系统", "更正系统", "更正系统", "new")
    unrelated = _validated("系统名称", "独立系统", "独立系统", "独立系统", "other")

    corrected_pair = merge_claims([old, corrected], source_supersedes={"new": "old"})
    with_unrelated = merge_claims(
        [old, corrected, unrelated],
        source_supersedes={"new": "old"},
    )

    assert corrected_pair[0].status == "accepted"
    assert corrected_pair[0].value == "更正系统"
    assert with_unrelated[0].status == "conflicted"


def test_merge_unions_distinct_collection_entities_and_rejects_property_conflict() -> None:
    path = "被测系统核心信息-dSystemAssetPasswordProducts"
    first = _validated(path, [{"name": "VPN-A", "manufacturer": "甲", "quantity": 1}], "VPN-A 甲 1", "VPN-A", "s1")
    second = _validated(path, [{"name": "VPN-B", "manufacturer": "乙", "quantity": 2}], "VPN-B 乙 2", "VPN-B", "s2")
    disagreeing = _validated(path, [{"name": "VPN-A", "manufacturer": "甲", "quantity": 9}], "VPN-A 甲 9", "VPN-A", "s3")

    union = merge_claims([first, second])
    conflict = merge_claims([first, disagreeing])

    assert union[0].status == "accepted"
    assert {item["name"] for item in union[0].value} == {"VPN-A", "VPN-B"}
    assert conflict[0].status == "conflicted"
    assert conflict[0].resolution_reason.startswith("entity_property_conflict:")
    anchors_by_quote = {anchor.quote: anchor.entity_index for anchor in union[0].anchors}
    assert anchors_by_quote["VPN-A"] == 0
    assert anchors_by_quote["VPN-B"] == 1
    assert set(anchors_by_quote.values()) == {0, 1}


def test_collection_property_conflict_honors_explicit_source_supersession() -> None:
    path = "被测系统核心信息-dSystemAssetPasswordProducts"
    old = _validated(path, [{"name": "VPN-A", "manufacturer": "甲", "quantity": 1}], "VPN-A 甲 1", "VPN-A", "old")
    new = _validated(path, [{"name": "VPN-A", "manufacturer": "甲", "quantity": 2}], "VPN-A 甲 2", "VPN-A", "new")

    resolved = merge_claims([old, new], source_supersedes={"new": "old"})

    assert resolved[0].status == "accepted"
    assert resolved[0].value == [{"name": "VPN-A", "manufacturer": "甲", "quantity": 2}]


def test_projection_preserves_legacy_paths_and_excludes_conflicts() -> None:
    root = merge_claims([_validated("系统名称", "系统A", "系统A", "系统A")])[0]
    core = merge_claims([_validated("核心信息表-bSystemName", "系统A", "系统A", "系统A")])[0]
    chapter = merge_claims(
        [_validated("被测系统核心信息-dSystemAssetPasswordProducts", [{"name": "VPN"}], "VPN", "VPN")]
    )[0]
    conflict = ResolvedClaim(
        field_path="部署环境",
        status="conflicted",
        value=None,
        candidate_claim_ids=("a", "b"),
        anchors=(
            TextEvidenceAnchor(
                source_id="s",
                source_name="s.txt",
                segment_id="seg",
                quote="x",
                segment_char_start=0,
                segment_char_end=1,
                source_char_start=0,
                source_char_end=1,
            ),
        ),
        resolution_reason="equal_authority_values_conflict",
    )

    projection = project_legacy([root, core, chapter, conflict])

    assert projection.merged_info["核心信息表-bSystemName"] == "系统A"
    assert projection.core_info == {"bSystemName": "系统A"}
    assert projection.key_info == {"系统名称": "系统A"}
    assert projection.system_key_info_chapter2["section_2_4_3"] == {
        "dSystemAssetPasswordProducts": [{"name": "VPN"}]
    }
    assert "部署环境" not in projection.merged_info


def test_validation_enforces_enum_and_cross_field_dependency() -> None:
    with pytest.raises(ClaimValidationError, match="value_not_in_enum"):
        _validated("核心信息表-bIsCloudDepend", "不确定", "不确定", "不确定")

    cloud_name = merge_claims([_validated("核心信息表-bCloudPlatformName", "云平台A", "云平台A", "云平台A")])[0]
    cloud_disabled = merge_claims([_validated("核心信息表-bIsCloudDepend", "否", "否", "否")])[0]
    cloud_enabled = merge_claims([_validated("核心信息表-bIsCloudDepend", "是", "是", "是")])[0]

    with pytest.raises(ClaimValidationError, match="field_dependency_not_satisfied"):
        validate_resolved_constraints([cloud_name, cloud_disabled])
    validate_resolved_constraints([cloud_name, cloud_enabled])

    filtered, violations = apply_resolved_constraints([cloud_name, cloud_disabled])
    assert [claim.field_path for claim in filtered] == ["核心信息表-bCloudPlatformName", "核心信息表-bIsCloudDepend"]
    invalid = next(claim for claim in filtered if claim.field_path == "核心信息表-bCloudPlatformName")
    assert invalid.status == "constraint_violated"
    assert invalid.value == "云平台A"
    assert invalid.anchors == cloud_name.anchors
    assert violations[0].field_path == "核心信息表-bCloudPlatformName"

    with pytest.raises(ClaimValidationError, match="invalid_calendar_date"):
        _validated(
            "测评过程-preparation_process_start_date",
            "2026/99/99",
            "2026/99/99",
            "2026/99/99",
        )


def test_chinese_values_require_an_exact_verbatim_span() -> None:
    claim = _validated(
        "系统名称", "青岛政务服务系统", "系统名称为青岛政务服务系统。", "青岛政务服务系统"
    )
    assert claim.value == "青岛政务服务系统"
    assert claim.anchors[0].quote == claim.value


def test_date_and_scaled_integer_spans_use_complete_typed_tokens() -> None:
    with pytest.raises(ClaimValidationError, match="value_not_supported_by_evidence"):
        _validated("核心信息表-bEvaluateTime", "2026/2/2", "编号12026/2/2。", "2026/2/2")
    with pytest.raises(ClaimValidationError, match="value_not_supported_by_evidence"):
        _validated("核心信息表-bServiceUserNum", 2, "用户2万人。", "2")
    assert _validated("核心信息表-bServiceUserNum", 20000, "用户2万人。", "2").value == 20000
    assert _validated("核心信息表-bServiceUserNum", 25000, "用户2 万5千人。", "2").value == 25000
    assert _validated(
        "核心信息表-bServiceUserNum", 230000000, "用户2亿3千万人。", "2"
    ).value == 230000000


def test_collection_identity_merges_incremental_properties() -> None:
    path = "被测系统核心信息-dSystemAssetPasswordProducts"
    first = _validated(path, [{"name": "VPN", "manufacturer": "厂商甲"}], "VPN 厂商甲", "VPN", "s1")
    second = _validated(
        path,
        [{"name": "VPN", "manufacturer": "厂商甲", "certificateNumber": "CERT1"}],
        "VPN 厂商甲 CERT1",
        "VPN",
        "s2",
    )

    result = merge_claims([first, second])[0]

    assert result.status == "accepted"
    assert result.value == [{"name": "VPN", "manufacturer": "厂商甲", "certificateNumber": "CERT1"}]


def test_collection_identity_does_not_bridge_conflicting_complete_entities() -> None:
    path = "被测系统核心信息-dSystemAssetPasswordProducts"
    partial = _validated(path, [{"name": "VPN"}], "VPN", "VPN", "s1")
    first = _validated(path, [{"name": "VPN", "manufacturer": "厂商甲"}], "VPN 厂商甲", "VPN", "s2")
    second = _validated(path, [{"name": "VPN", "manufacturer": "厂商乙"}], "VPN 厂商乙", "VPN", "s3")

    result = merge_claims([partial, first, second])[0]

    assert result.status == "conflicted"
    assert result.resolution_reason == "ambiguous_partial_entity_identity"
    assert {candidate.value[0].get("manufacturer") for candidate in result.candidate_claims} == {None, "厂商甲", "厂商乙"}


def test_collection_output_order_remains_source_order_after_ten_entities() -> None:
    path = "被测系统核心信息-dSystemAssetPasswordProducts"
    claims = [
        _validated(path, [{"name": f"VPN-{index}"}], f"VPN-{index}", f"VPN-{index}", f"source-{index}")
        for index in range(12)
    ]

    result = merge_claims(claims)[0]

    assert [item["name"] for item in result.value] == [f"VPN-{index}" for index in range(12)]


def test_service_scope_count_and_network_coverage_other_constraints() -> None:
    count = merge_claims([_validated("核心信息表-bServiceScopeCount", 3, "跨3个", "3")])[0]
    national = merge_claims([_validated("核心信息表-bServiceScope", "全国", "全国", "全国")])[0]
    cross_region = merge_claims(
        [_validated("核心信息表-bServiceScope", "跨省（区、市）跨3个", "跨省（区、市）跨3个", "跨省（区、市）跨3个")]
    )[0]
    with pytest.raises(ClaimValidationError, match="field_dependency_not_satisfied"):
        validate_resolved_constraints([count, national])
    validate_resolved_constraints([count, cross_region])
    wrong_count = merge_claims([_validated("核心信息表-bServiceScopeCount", 4, "跨4个", "4")])[0]
    with pytest.raises(ClaimValidationError, match="field_dependency_not_satisfied"):
        validate_resolved_constraints([wrong_count, cross_region])

    other = _validated("核心信息表-bNetCoverage", "其他", "其他", "其他")
    assert other.value == "其他"


def test_project_legacy_accumulates_assessment_team_entities() -> None:
    first = _validated(
        "测评项目组成员-assessment_team_member_name", "张三", "张三", "张三", entity_id="张三"
    )
    second = _validated(
        "测评项目组成员-assessment_team_member_name", "李四", "李四", "李四", entity_id="李四"
    )

    projection = project_legacy(merge_claims([first, second]))
    assert projection.key_info["assessment_team_member_name"] == ["张三", "李四"]
    assert projection.key_info["assessment_team_members"] == [
        {"entity_id": "张三", "assessment_team_member_name": "张三"},
        {"entity_id": "李四", "assessment_team_member_name": "李四"},
    ]


def test_assessment_member_property_requires_quoted_member_identity() -> None:
    source = TextSource(
        source_id="team",
        source_type="uploaded_file",
        source_ref="team",
        source_name="team.txt",
        content_hash=content_hash("李四负责审核"),
        content="李四负责审核",
    )
    segment = segment_source(source)[0]
    with pytest.raises(ClaimValidationError, match="entity_identity_not_supported_by_evidence"):
        validate_extracted_claim(
            ExtractedClaim(
                field_path="测评项目组成员-assessment_team_member_task_allocation",
                value="审核",
                evidence=(EvidenceQuote(segment_id=segment.segment_id, quote="审核"),),
                entity_id="张三",
            ),
            segments={segment.segment_id: segment},
            extractor_run_id="run",
        )


def test_assessment_member_name_is_the_canonical_entity_id() -> None:
    with pytest.raises(ClaimValidationError, match="entity_id_must_equal_member_name"):
        _validated(
            "测评项目组成员-assessment_team_member_name",
            "张三",
            "张三 member-1",
            "张三",
            entity_id="member-1",
        )


def test_assessment_member_fields_join_only_on_evidence_backed_canonical_name() -> None:
    name = _validated(
        "测评项目组成员-assessment_team_member_name",
        "张三",
        "张三",
        "张三",
        entity_id="张三",
    )
    task = _validated(
        "测评项目组成员-assessment_team_member_task_allocation",
        "审核",
        "张三负责审核",
        "审核",
        entity_id="张三",
    )

    projection = project_legacy(merge_claims([task, name]))

    assert projection.key_info["assessment_team_members"] == [{
        "entity_id": "张三",
        "assessment_team_member_name": "张三",
        "assessment_team_member_task_allocation": "审核",
    }]
