from __future__ import annotations

from typing import Dict, List

from .memory import EvidenceRecord
from .tools import source_tier


_KIND_RANK = {"spec": 0, "paper": 1, "benchmark": 2, "report": 3, "case": 4, "other": 5}


def compact_evidence_list(
    evidence: List[EvidenceRecord],
    *,
    max_items: int = 3,
    max_content_chars: int = 280,
) -> List[EvidenceRecord]:
    """
    Reduce evidence payload for LLM calls (adversary/verifier/synthesis) to speed up runs.

    - Prefer URL-backed evidence (citability).
    - Prefer higher-quality sources (lower source_tier).
    - Truncate content to a fixed budget.
    - Does not mutate the input list or dicts (returns shallow copies).
    """
    if not evidence:
        return []

    candidates: List[dict] = []
    seen_urls: set[str] = set()
    seen_snippets: set[str] = set()

    for ev in evidence:
        if not isinstance(ev, dict):
            continue

        url = (ev.get("url") or "").strip()
        source = (ev.get("source") or "").strip() or None
        kind = ev.get("kind") or "other"
        kind = str(kind) if isinstance(kind, str) else "other"
        if kind not in _KIND_RANK:
            kind = "other"

        year = ev.get("year")
        year_n = int(year) if isinstance(year, int) else None

        score = ev.get("score")
        score_n = int(score) if isinstance(score, int) else 0

        tier = ev.get("source_tier")
        if not isinstance(tier, int):
            tier = source_tier(url or None, source)

        content = (ev.get("content") or "").strip()
        if not content and not url:
            continue
        if content and len(content) > max_content_chars:
            content = content[: max_content_chars - 3].rstrip() + "..."

        # Dedup: URL first; otherwise by a short normalized snippet.
        if url:
            if url in seen_urls:
                continue
            seen_urls.add(url)
        else:
            key = content[:120].lower().strip()
            if key and key in seen_snippets:
                continue
            if key:
                seen_snippets.add(key)

        out_ev = dict(ev)
        out_ev["content"] = content
        out_ev["source"] = source
        out_ev["url"] = url or None
        out_ev["kind"] = kind
        out_ev["year"] = year_n
        out_ev["score"] = score_n
        out_ev["source_tier"] = tier

        candidates.append(out_ev)

    candidates.sort(
        key=lambda x: (
            int(x.get("source_tier", 3) or 3),
            _KIND_RANK.get(str(x.get("kind") or "other"), 9),
            -int(x.get("score", 0) or 0),
            -int(x.get("year") or 0),
        )
    )

    url_backed = [c for c in candidates if c.get("url")]
    others = [c for c in candidates if not c.get("url")]
    picked = url_backed[:max_items]
    if len(picked) < max_items:
        picked.extend(others[: max_items - len(picked)])
    return picked[:max_items]


def compact_evidence_map_for_snapshot(
    evidence_map: Dict[str, List[EvidenceRecord]],
    *,
    max_items_per_hypothesis: int = 3,
    max_content_chars: int = 280,
) -> Dict[str, List[dict]]:
    """
    Compact evidence map for synthesis snapshot payload (JSON-serializable dicts only).
    """
    out: Dict[str, List[dict]] = {}
    for hid, items in (evidence_map or {}).items():
        compacted = compact_evidence_list(
            items or [], max_items=max_items_per_hypothesis, max_content_chars=max_content_chars
        )
        out[str(hid)] = [
            {
                "content": (ev.get("content") or "").strip(),
                "source": ev.get("source"),
                "url": ev.get("url"),
                "year": ev.get("year"),
                "kind": ev.get("kind"),
                "score": ev.get("score"),
                "source_tier": ev.get("source_tier"),
            }
            for ev in compacted
        ]
    return out

