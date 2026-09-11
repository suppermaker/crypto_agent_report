from __future__ import annotations

from crypto_agent_domain.report.domain.material_extraction import (
    SegmentationConfig,
    TextSource,
    content_hash,
    segment_source,
)


def _source(content: str) -> TextSource:
    return TextSource(
        source_id="source-1",
        source_type="uploaded_file",
        source_ref="file-1",
        source_name="材料.txt",
        content_hash=content_hash(content),
        content=content,
    )


def test_segmentation_preserves_exact_source_offsets_and_stable_ids() -> None:
    content = "第一段有系统名称。\n\n第二段包含证书 GM2025-001 和型号 SJJ1012。\n\n第三段结束。"
    config = SegmentationConfig(target_tokens=8, max_tokens=12, overlap_tokens=2)

    first = segment_source(_source(content), config)
    second = segment_source(_source(content), config)

    assert first == second
    assert len(first) >= 2
    assert all(content[item.char_start : item.char_end] == item.text for item in first)
    assert [item.ordinal for item in first] == list(range(len(first)))
    assert all(item.token_count <= config.max_tokens for item in first)


def test_sources_are_never_joined_into_one_segment() -> None:
    left = _source("甲材料包含系统名称。")
    right = TextSource(
        source_id="source-2",
        source_type="user_message",
        source_ref="message-2",
        source_name="用户补充",
        content_hash=content_hash("乙材料包含型号。"),
        content="乙材料包含型号。",
    )

    segments = segment_source(left) + segment_source(right)

    assert {segment.source_id for segment in segments} == {"source-1", "source-2"}
    assert all(not ("甲材料" in segment.text and "乙材料" in segment.text) for segment in segments)


def test_segment_identity_includes_the_complete_segmentation_config() -> None:
    source = _source("第一段包含系统名称。第二段包含密码产品。")
    baseline = segment_source(source, SegmentationConfig(target_tokens=8, max_tokens=12, overlap_tokens=2))
    changed = segment_source(source, SegmentationConfig(target_tokens=7, max_tokens=12, overlap_tokens=2))

    assert baseline[0].char_start == changed[0].char_start
    assert baseline[0].char_end == changed[0].char_end
    assert baseline[0].segment_id != changed[0].segment_id


def test_continuous_ascii_content_cannot_bypass_segment_budget() -> None:
    segments = segment_source(
        _source("A" * 1000),
        SegmentationConfig(target_tokens=80, max_tokens=100, overlap_tokens=10),
    )

    assert len(segments) > 1
    assert all(segment.token_count <= 100 for segment in segments)
    assert all(len(segment.text) <= 100 for segment in segments)
