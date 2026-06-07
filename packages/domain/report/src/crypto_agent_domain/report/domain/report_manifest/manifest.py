from __future__ import annotations

from .types import WriterExecutionManifest

DETERMINISTIC_CHAPTER_IDS: set[str] = {
    "assessment_objects",
    "system_info_table",
    "section_5_2",
    "section_3_1_3",
    "section_7",
    "front_overall_3_1",
    "front_overall_3_10",
}

FRONTEND_MILESTONE_CONFIG: dict[str, str] = {
    "appendix_a_8": "附录 A 测评结果记录生成完毕",
    "section_4_2_4_2": "第四章 单元测评生成完毕",
    "section_5_2": "第五章 整体测评生成完毕",
    "section_6": "第六章 风险分析生成完毕",
    "section_7": "第七章 评估结论生成完毕",
    "section_1_4": "第一章 测评项目概述生成完毕",
    "section_2_7": "第二章 被测系统情况生成完毕",
    "section_3_3_2_1": "第三章 测评范围与方法生成完毕",
    "front_suggestions_4_8": "报告摘要与整改建议生成完毕",
}

WRITER_DEFAULT_MAX_CONCURRENCY = 3

WRITER_EXECUTION_MANIFEST = WriterExecutionManifest(
    deterministic_chapter_ids=set(DETERMINISTIC_CHAPTER_IDS),
    frontend_milestones=dict(FRONTEND_MILESTONE_CONFIG),
    default_max_concurrency=WRITER_DEFAULT_MAX_CONCURRENCY,
)


def is_deterministic_chapter(chapter_id: str) -> bool:
    return chapter_id in WRITER_EXECUTION_MANIFEST.deterministic_chapter_ids


def frontend_milestone_for(chapter_id: str) -> str | None:
    return WRITER_EXECUTION_MANIFEST.frontend_milestones.get(chapter_id)
