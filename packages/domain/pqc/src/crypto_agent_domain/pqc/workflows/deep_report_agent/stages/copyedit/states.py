from __future__ import annotations

import operator
from typing import Any, Dict, List, NotRequired, TypedDict
from typing import Annotated

from ...utils.dict_utils import merge_dicts


class CopyeditChunk(TypedDict):
    chunk_idx: int
    chunk_total: int
    text: str
    covered_section_ids: List[str]


class CopyeditMapState(TypedDict):
    report_state: Any
    chunks: List[CopyeditChunk]
    issues: Annotated[List[Dict[str, Any]], operator.add]

    # worker payload (via Send)
    chunk: NotRequired[CopyeditChunk]
    report_title: NotRequired[str]
    language: NotRequired[str]
    cfg: NotRequired[Dict[str, Any]]


class CopyeditApplyState(TypedDict):
    report_state: Any
    target_section_ids: List[str]
    issues_by_section: Dict[str, List[Dict[str, Any]]]
    updated_sections: Annotated[Dict[str, Any], merge_dicts]
    apply_failures: Annotated[List[Dict[str, Any]], operator.add]

    # worker payload (via Send)
    section_id: NotRequired[str]
    section_markdown: NotRequired[str]
    issues: NotRequired[List[Dict[str, Any]]]
    language: NotRequired[str]
    cfg: NotRequired[Dict[str, Any]]
