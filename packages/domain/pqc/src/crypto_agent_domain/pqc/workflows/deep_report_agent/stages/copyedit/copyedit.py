from __future__ import annotations

from typing import Any, Dict, List, Optional

from ...core.config import DEFAULT_CONFIG
from ...core.models import default_model
from ...core.prompts import COPYEDIT_PROMPT
from .states import CopyeditChunk
from pydantic import BaseModel, Field

from ...utils.structured_output import invoke_structured


class _IssuesEnvelope(BaseModel):
    issues: List[Dict[str, Any]] = Field(default_factory=list)


def _split_text_by_chars(text: str, *, max_chars: int) -> List[str]:
    if max_chars <= 0:
        return [text]
    out: List[str] = []
    i = 0
    n = len(text)
    while i < n:
        j = min(n, i + max_chars)
        out.append(text[i:j].rstrip())
        i = j
    return [x for x in out if x.strip()]


def _join_parts(parts: List[str]) -> str:
    return "\n\n---\n\n".join([p for p in parts if str(p).strip()])


def _split_markdown_into_section_units(report_markdown: str) -> List[Dict[str, str]]:
    """Split by `<!-- section_id: ... -->` markers.

    Returns units in order:
      {"section_id": "...", "text": "..."}
    """
    lines = (report_markdown or "").splitlines()

    units: List[Dict[str, str]] = []
    cur_sid = ""
    cur: List[str] = []

    def flush() -> None:
        nonlocal cur_sid, cur
        if cur_sid and any(ln.strip() for ln in cur):
            units.append({"section_id": cur_sid, "text": "\n".join(cur).strip()})
        cur_sid = ""
        cur = []

    for ln in lines:
        s = ln.strip()
        if s.startswith("<!--") and "section_id:" in s:
            # new section start
            flush()
            # naive parse; robust enough for our own wrapper
            cur_sid = s.split("section_id:", 1)[1].split("-->", 1)[0].strip()
            cur.append(ln)
            continue
        cur.append(ln)

    flush()
    return units


def build_copyedit_chunks(
    report_markdown: str,
    *,
    report_title: str,
    language: str = "zh",
    cfg_overrides: Optional[Dict[str, Any]] = None,
) -> List[CopyeditChunk]:
    cfg = {**DEFAULT_CONFIG.__dict__, **(cfg_overrides or {})}
    max_chars = int(cfg.get("copyedit_max_chunk_chars", 48000))
    budget = max(16000, int(max_chars * 0.9))

    header = "\n".join(
        [
            f"Title: {report_title}",
            "Note: Sections are identified by `<!-- section_id: ... -->`.",
            f"Language: {language}",
        ]
    ).strip()

    units = _split_markdown_into_section_units(report_markdown)
    if not units:
        return []

    out: List[CopyeditChunk] = []
    cur_parts: List[str] = []
    cur_sids: List[str] = []
    cur_chars = len(header)

    def flush() -> None:
        nonlocal cur_parts, cur_sids, cur_chars
        if not cur_parts:
            return
        out.append(
            {
                "chunk_idx": len(out) + 1,
                "chunk_total": 0,
                "text": header + "\n\n" + _join_parts(cur_parts),
                "covered_section_ids": list(cur_sids),
            }
        )
        cur_parts = []
        cur_sids = []
        cur_chars = len(header)

    for u in units:
        sid = str(u.get("section_id") or "").strip()
        text = str(u.get("text") or "").strip()
        if not sid or not text:
            continue

        text_len = len(text)
        if text_len > budget:
            # section too large: split by chars
            flush()
            piece_max_chars = max(16000, budget - cur_chars)
            for piece in _split_text_by_chars(text, max_chars=piece_max_chars):
                out.append(
                    {
                        "chunk_idx": len(out) + 1,
                        "chunk_total": 0,
                        "text": header + "\n\n" + piece,
                        "covered_section_ids": [sid],
                    }
                )
                print(f"[WARN]section too large{sid} ")
            continue

        if cur_parts and cur_chars + text_len > budget:
            flush()

        cur_parts.append(text)
        cur_sids.append(sid)
        cur_chars += text_len

    flush()

    total = len(out)
    for i in range(total):
        out[i]["chunk_total"] = total
    return out


def copyedit_single_chunk(
    *,
    report_title: str,
    chunk_text: str,
    language: str = "zh",
    cfg_overrides: Optional[Dict[str, Any]] = None,
) -> List[Dict[str, Any]]:
    payload = {
        "report_title": report_title,
        "chunk": chunk_text,
    }

    out = invoke_structured(
        default_model,
        schema=_IssuesEnvelope,
        prompt=COPYEDIT_PROMPT + "\n\n" + f"Language: {language}\n\n" + str(payload),
    )
    return list(out.issues or [])
