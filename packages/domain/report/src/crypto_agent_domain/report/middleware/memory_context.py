from __future__ import annotations

from ..domain.report_memory import MemoryRecord, MemoryStatus
from ..token_budget import estimate_tokens


def build_memory_context(records: list[MemoryRecord], *, max_tokens: int = 1000) -> str:
    """Render complete active records within a token budget; facts are never truncated."""
    if max_tokens < 0:
        raise ValueError("memory token budget must be non-negative")
    heading = "\u0023\u0023 \u5df2\u786e\u8ba4\u4f1a\u8bdd\u8bb0\u5fc6"
    selected = [heading]
    consumed = estimate_tokens(heading)
    omitted_ids: list[str] = []
    for record in records:
        if record.status != MemoryStatus.ACTIVE:
            continue
        refs = ",".join([*record.evidence_ids, *record.source_refs])
        if not refs:
            raise ValueError(f"memory record has no provenance: {record.memory_id}")
        line = (
            f"[MEMORY:{record.memory_id}] {record.subject}.{record.predicate}={record.value}"
            f"\uff1b\u6765\u6e90={refs}"
        )
        line_tokens = estimate_tokens("\n" + line)
        if consumed + line_tokens > max_tokens:
            omitted_ids.append(record.memory_id)
            continue
        selected.append(line)
        consumed += line_tokens
    if omitted_ids:
        marker = f"[MEMORY_OMITTED count={len(omitted_ids)} ids={','.join(omitted_ids)}]"
        if consumed + estimate_tokens("\n" + marker) <= max_tokens:
            selected.append(marker)
    return "\n".join(selected) if len(selected) > 1 else ""
