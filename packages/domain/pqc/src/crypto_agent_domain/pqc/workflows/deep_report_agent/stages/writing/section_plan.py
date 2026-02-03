from __future__ import annotations

from typing import List, Sequence

from ...core.states import OutlineNode
from ...utils.markdown_sections import flatten_outline, flatten_outline_ids


def _title_contains_any(title: str, keywords: Sequence[str]) -> bool:
    t = str(title or "").strip().lower()
    if not t:
        return False
    return any(k in t for k in keywords)


def _is_deferred_section_title(title: str) -> bool:
    # "Deferred" means: write after the main body so it can summarize/preview.
    # Keep both English and Chinese keywords to ensure a stable fallback.
    return _title_contains_any(
        title,
        [
            "abstract",
            "executive",
            "summary",
            "conclusion",
            "acknowledg",
            "reference",
            "bibliograph",
            "appendix",
            "preface",
            "introduction",
            "overview",
            "摘要",
            "执行摘要",
            "概述",
            "引言",
            "绪论",
            "前言",
            "序言",
            "总结",
            "结论",
            "致谢",
            "参考文献",
            "附录",
        ],
    )


def plan_writing_order_fine(tree: List[OutlineNode]) -> List[str]:
    """Deterministic writing order with 2-level outline in mind.

    Priority:
    1) Level-2 main body sections (excluding intro/overview/abstract/summary/conclusion)
    2) Level-1 leaf sections (main body)
    3) Deferred sections (intro/overview/abstract/summary/conclusion, etc.)
    4) Level-1 container transitions (written last)
    """

    valid_ids = flatten_outline_ids(list(tree or []))
    if not valid_ids:
        return []

    rank = {sid: i for i, sid in enumerate(valid_ids)}
    nodes = flatten_outline(list(tree or []))

    body_lvl2: List[str] = []
    body_lvl1: List[str] = []
    deferred_lvl2: List[str] = []
    deferred_lvl1: List[str] = []
    transitions_lvl1: List[str] = []

    for n in nodes:
        sid = str(getattr(n, "section_id", "") or "").strip()
        if not sid or sid not in rank:
            continue

        lvl = int(getattr(n, "level", 1) or 1)
        has_children = bool(getattr(n, "children", []) or [])

        if lvl == 1 and has_children:
            transitions_lvl1.append(sid)
            continue

        deferred = _is_deferred_section_title(str(getattr(n, "title", "") or ""))

        if lvl >= 2:
            (deferred_lvl2 if deferred else body_lvl2).append(sid)
        else:
            (deferred_lvl1 if deferred else body_lvl1).append(sid)

    def _sort(items: List[str]) -> List[str]:
        return sorted(items, key=lambda s: rank.get(s, 10**9))

    proposed = (
        _sort(body_lvl2)
        + _sort(body_lvl1)
        + _sort(deferred_lvl2)
        + _sort(deferred_lvl1)
        + _sort(transitions_lvl1)
    )
    proposed = _dedupe_preserve_order(proposed)

    # Safety: ensure all ids are present exactly once.
    missing = [sid for sid in valid_ids if sid not in set(proposed)]
    if missing:
        proposed.extend(missing)
        proposed = _dedupe_preserve_order(proposed)

    if set(proposed) != set(valid_ids) or len(proposed) != len(valid_ids):
        return valid_ids

    return proposed


def plan_writing_order_by_unit(
    tree: List[OutlineNode], *, unit_level: int = 2
) -> List[str]:
    """Plan generation order by configurable outline level unit.

    - unit_level=2: use the fine-grained (level-2 first, then summaries, then level-1 transitions) plan.
    - unit_level=1: write level-1 sections only (suitable for coarse drafts).
    """

    try:
        lvl = int(unit_level or 2)
    except Exception:
        lvl = 2
    lvl = 1 if lvl <= 1 else 2

    if lvl == 1:
        top_nodes = list(tree or [])
        early = [
            n.section_id
            for n in top_nodes
            if not _is_deferred_section_title(str(getattr(n, "title", "") or ""))
        ]
        late = [
            n.section_id
            for n in top_nodes
            if _is_deferred_section_title(str(getattr(n, "title", "") or ""))
        ]
        return _dedupe_preserve_order(early + late)

    return plan_writing_order_fine(tree)


def _dedupe_preserve_order(items: Sequence[str]) -> List[str]:
    seen: set[str] = set()
    out: List[str] = []
    for x in items:
        s = str(x or "").strip()
        if not s or s in seen:
            continue
        seen.add(s)
        out.append(s)
    return out
