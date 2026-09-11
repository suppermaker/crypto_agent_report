from __future__ import annotations

import hashlib
import json
from typing import Any

from .types import ChapterEvidenceBundle, EvidenceRequirement


def build_material_corpus_id(
    *, owner_user_id: str, thread_id: str, files: list[dict[str, Any]], index_version: str
) -> str:
    materials = []
    for item in files:
        data = item.get("data") if isinstance(item, dict) else None
        content = data.get("content") if isinstance(data, dict) else None
        if content is None and isinstance(item, dict):
            content = item.get("content")
        materials.append(
            {
                "file_id": str(item.get("id") or ""),
                "filename": str(item.get("filename") or item.get("name") or ""),
                "content_hash": hashlib.sha256(str(content or "").encode("utf-8")).hexdigest(),
            }
        )
    payload = json.dumps(
        {
            "owner_user_id": owner_user_id,
            "thread_id": thread_id,
            "index_version": index_version,
            "materials": sorted(materials, key=lambda item: (item["file_id"], item["filename"])),
        },
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()
    return f"corpus_{digest[:20]}"


def build_requirement_query(
    *,
    chapter_id: str,
    chapter_title: str,
    requirement: EvidenceRequirement,
    chapter_info: dict[str, Any],
) -> str:
    relevant_info = {
        str(key): value
        for key, value in sorted(chapter_info.items(), key=lambda item: str(item[0]))
        if value not in (None, "", [], {})
    }
    parts = [f"章节：{chapter_title}（{chapter_id}）", f"证据需求：{requirement.description}"]
    if relevant_info:
        parts.append("章节事实：" + json.dumps(relevant_info, ensure_ascii=False, sort_keys=True, separators=(",", ":")))
    return "\n".join(parts)


def build_query_fingerprint(
    *,
    chapter_id: str,
    chapter_title: str,
    chapter_info: dict[str, Any],
    requirements: list[EvidenceRequirement],
) -> str:
    payload = json.dumps(
        {
            "chapter_id": chapter_id,
            "chapter_title": chapter_title,
            "chapter_info": chapter_info,
            "requirements": [item.model_dump(mode="json") for item in requirements],
        },
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def format_evidence_bundle(bundle: ChapterEvidenceBundle) -> str:
    if not bundle.requirements:
        return ""
    evidence_payload = []
    for requirement in bundle.requirements:
        for chunk in requirement.chunks:
            evidence_payload.append(
                {
                    "requirement_id": requirement.requirement_id,
                    "evidence_id": chunk.evidence_id,
                    "source": chunk.source_name or chunk.source_ref,
                    "chunk_index": chunk.chunk_index,
                    "segment_id": chunk.segment_id,
                    "source_char_start": chunk.source_char_start,
                    "source_char_end": chunk.source_char_end,
                    "content": chunk.text,
                }
            )
    if not evidence_payload:
        return ""
    serialized_evidence = json.dumps(
        evidence_payload,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return (
        "【原始材料证据】\n<retrieved_evidence>\n"
        + serialized_evidence
        + "\n</retrieved_evidence>\n"
    )
