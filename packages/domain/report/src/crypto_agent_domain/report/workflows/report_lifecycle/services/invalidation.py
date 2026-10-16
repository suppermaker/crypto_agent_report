from __future__ import annotations

from typing import Any


def compute_impacted_chapters(
    *,
    stale_records: list[Any],
    section_index: dict[str, Any],
    dependency_map: dict[str, list[str]],
) -> list[str]:
    """Return stale chapters plus all reverse dependents in stable order."""
    direct: set[str] = set()
    for record in stale_records:
        chapter_ids = set(getattr(record, "chapter_ids", []) or [])
        evidence_ids = set(getattr(record, "evidence_ids", []) or [])
        for chapter_id, section in section_index.items():
            section_evidence = set(getattr(section, "evidence_ids", []) or [])
            if evidence_ids.intersection(section_evidence):
                direct.add(chapter_id)
        direct.update(chapter_ids)
        if not chapter_ids and not evidence_ids:
            raise ValueError(
                f"stale memory is not mapped to a chapter or evidence: {getattr(record, 'memory_id', '')}"
            )
    reverse: dict[str, set[str]] = {}
    for chapter_id, dependencies in dependency_map.items():
        for dependency in dependencies:
            reverse.setdefault(dependency, set()).add(chapter_id)
    impacted = set(direct)
    queue = list(direct)
    while queue:
        current = queue.pop(0)
        for dependent in sorted(reverse.get(current, ())):
            if dependent not in impacted:
                impacted.add(dependent)
                queue.append(dependent)
    order = list(section_index) or list(dependency_map)
    ordered = [chapter_id for chapter_id in order if chapter_id in impacted]
    ordered.extend(
        chapter_id
        for chapter_id in dependency_map
        if chapter_id in impacted and chapter_id not in ordered
    )
    missing = sorted(impacted.difference(ordered))
    if missing:
        raise ValueError(f"impacted chapters are absent from section and dependency indexes: {missing}")
    return ordered
