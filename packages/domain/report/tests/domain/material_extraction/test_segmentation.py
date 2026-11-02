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



def test_v2_keeps_short_sections_whole_and_never_crosses_headings() -> None:
    content = "1.项目概述\n项目用于密码应用。\n1.1 项目背景\n背景说明完整。\n2.安全设计\n安全要求完整。"
    segments = segment_source(_source(content), SegmentationConfig(target_tokens=20, max_tokens=40, overlap_tokens=5))

    assert [item.section_title for item in segments] == ["1.项目概述", "1.1 项目背景", "2.安全设计"]
    assert segments[0].chapter_path == ("1.项目概述",)
    assert segments[1].chapter_path == ("1.项目概述", "1.1 项目背景")
    assert all(content[item.char_start:item.char_end] == item.text for item in segments)
    assert all("2.安全设计" not in item.text for item in segments[:2])


def test_v2_long_section_overlap_stays_inside_its_section() -> None:
    content = "1.长章节\n" + "甲乙丙丁戊己庚辛壬癸。" * 8 + "\n2.短章节\n结束。"
    config = SegmentationConfig(target_tokens=24, max_tokens=30, overlap_tokens=5)
    segments = segment_source(_source(content), config)
    long_segments = [item for item in segments if item.section_title == "1.长章节"]
    short_segments = [item for item in segments if item.section_title == "2.短章节"]

    assert len(long_segments) > 1
    assert len(short_segments) == 1
    assert all("2.短章节" not in item.text for item in long_segments)
    assert long_segments[-1].char_end <= short_segments[0].char_start
    assert long_segments[0].char_end > long_segments[1].char_start


def test_v2_excludes_table_of_contents_and_restores_body_headings() -> None:
    content = "目 录\n1.项目概述 ........ 1\n1.1 项目背景 ...... 2\n1.项目概述\n正文内容。\n1.1 项目背景\n背景正文。"
    segments = segment_source(_source(content))

    assert all("......" not in item.text for item in segments)
    assert [item.section_title for item in segments] == ["1.项目概述", "1.1 项目背景"]


def test_v2_retrieval_text_adds_path_without_changing_evidence_offsets() -> None:
    content = "第一章 总体说明\n1.1 项目背景\n原始证据内容。"
    segment = segment_source(_source(content))[-1]

    assert segment.text == content[segment.char_start:segment.char_end]
    assert segment.retrieval_text.startswith("章节路径：第一章 总体说明 > 1.1 项目背景\n")
    assert segment.retrieval_text.endswith(segment.text)
    assert segment.text == "1.1 项目背景\n原始证据内容。"


def test_v2_unstructured_text_uses_compatible_windows() -> None:
    content = "无标题材料第一段。\n\n无标题材料第二段。" * 8
    config = SegmentationConfig(target_tokens=20, max_tokens=26, overlap_tokens=4)
    segments = segment_source(_source(content), config)

    assert len(segments) > 1
    assert all(item.segment_kind == "window" and item.chapter_path == () for item in segments)
    assert all(item.retrieval_text == item.text for item in segments)


def test_explicit_v1_configuration_remains_available() -> None:
    content = "1.标题\n正文内容。\n2.标题\n更多正文。"
    segments = segment_source(_source(content), SegmentationConfig(target_tokens=8, max_tokens=12, overlap_tokens=2, version="text-segmentation/v1"))

    assert all(item.segment_kind == "window" for item in segments)
    assert all(item.chapter_path == () for item in segments)


def test_v2_does_not_treat_dates_ip_addresses_or_sentence_enumerations_as_headings() -> None:
    content = "2025.10.24\n192.168.1.10\n1. 这是普通枚举，包含完整句子。\n以上均为正文。"
    segments = segment_source(_source(content))

    assert len(segments) == 1
    assert segments[0].segment_kind == "window"
    assert segments[0].section_title is None



def test_v2_omits_heading_only_parent_but_keeps_it_in_child_path() -> None:
    content = "1.项目概述\n1.1项目背景\n正文"
    segments = segment_source(_source(content))

    assert len(segments) == 1
    assert segments[0].section_title == "1.1项目背景"
    assert segments[0].chapter_path == ("1.项目概述", "1.1项目背景")
    assert segments[0].text == "1.1项目背景\n正文"


def test_v2_treats_consecutive_single_level_numbered_items_as_a_list() -> None:
    content = "1. SM2算法\n2. SM3算法\n3. SM4算法"
    segments = segment_source(_source(content))

    assert len(segments) == 1
    assert segments[0].segment_kind == "window"
    assert segments[0].chapter_path == ()
    assert segments[0].text == content


def test_v2_keeps_single_heading_followed_by_child_heading_structure() -> None:
    content = "1. 项目概述\n概述正文。\n1.1 项目背景\n背景正文。"
    segments = segment_source(_source(content))

    assert [item.section_title for item in segments] == ["1. 项目概述", "1.1 项目背景"]
    assert segments[1].chapter_path == ("1. 项目概述", "1.1 项目背景")


def test_v2_recognizes_single_level_heading_without_space() -> None:
    content = "1.项目概述\n项目正文。"
    segment = segment_source(_source(content))[0]

    assert segment.section_title == "1.项目概述"
    assert segment.chapter_path == ("1.项目概述",)



def test_v2_long_unpunctuated_table_lines_break_at_newlines() -> None:
    rows = [f"单元格字段{index:03d}：" + "数据" * 4 for index in range(180)]
    content = "1.长表格阶段\n" + "\n".join(rows) + "\n2.下一章节\n结束"
    config = SegmentationConfig(target_tokens=48, max_tokens=64, overlap_tokens=8)
    segments = segment_source(_source(content), config)
    table_segments = [item for item in segments if item.section_title == "1.长表格阶段"]
    next_segment = next(item for item in segments if item.section_title == "2.下一章节")

    assert len(table_segments) > 1
    assert all(content[item.char_end:item.char_end + 1] == "\n" for item in table_segments)
    assert all(item.text == content[item.char_start:item.char_end] for item in table_segments)
    assert all(item.char_end <= next_segment.char_start for item in table_segments)
    assert all(left.char_end > right.char_start for left, right in zip(table_segments, table_segments[1:]))
    assert all(item.token_count <= config.max_tokens for item in table_segments)
