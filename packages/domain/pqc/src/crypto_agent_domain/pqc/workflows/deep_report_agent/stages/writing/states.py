from __future__ import annotations

from typing import Any, Dict, List, TypedDict
from typing import Annotated

from ...utils.dict_utils import merge_dicts


class WritingSectionState(TypedDict):
    report_state: Any
    search_client: Any
    section_order: List[str]
    current_section_idx: int
    current_section_id: str
    current_section_md: str
    current_review_round: int
    current_issues: List[Dict[str, Any]]
    completed_sections: List[str]
    max_review_rounds: int
    review_allowed_sources: List[str]
    review_tool_remaining: int
    review_outputs: Annotated[Dict[str, Any], merge_dicts]

    # Agent 写作相关字段
    agent_search_count: int  # 当前章节 Agent 的搜索工具调用次数
    agent_new_source_ids: List[str]  # 当前章节 Agent 搜索新增的 source_id 列表
