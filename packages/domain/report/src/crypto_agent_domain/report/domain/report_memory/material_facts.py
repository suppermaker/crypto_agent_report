from __future__ import annotations

import hashlib
import json
from typing import Any

from .models import MemoryNamespace, MemoryRecord
from .service import ReportMemoryService


def derive_field_provenance(
    roots: dict[str, Any],
    structured_snapshot: dict[str, Any] | None,
    sources: list[Any],
    evidence_items: list[Any],
) -> dict[str, tuple[list[str], list[str]]]:
    """Map projected fact paths back to the source anchors that support them."""
    if not structured_snapshot:
        return {}
    source_ref_by_id = {
        str(item.get("source_id") if isinstance(item, dict) else item.source_id):
        str(item.get("source_ref") if isinstance(item, dict) else item.source_ref)
        for item in sources
    }
    evidence_by_source: dict[str, list[str]] = {}
    for item in evidence_items:
        source_id = item.get("source_id") if isinstance(item, dict) else item.source_id
        evidence_id = item.get("evidence_id") if isinstance(item, dict) else item.evidence_id
        if source_id and evidence_id:
            evidence_by_source.setdefault(str(source_id), []).append(str(evidence_id))
    claims = structured_snapshot.get("claims") or []
    facts = [path for path, _value in flatten_facts("", roots)]
    result: dict[str, tuple[list[str], list[str]]] = {}
    for path in facts:
        leaf = path.rsplit(".", 1)[-1]
        matched_source_ids: set[str] = set()
        for claim in claims:
            if not isinstance(claim, dict) or claim.get("status") != "accepted":
                continue
            claim_path = str(claim.get("field_path") or "")
            if claim_path not in {path, leaf} and not claim_path.endswith(f"-{leaf}"):
                continue
            for anchor in claim.get("anchors") or []:
                if isinstance(anchor, dict) and anchor.get("source_id"):
                    matched_source_ids.add(str(anchor["source_id"]))
        if matched_source_ids:
            result[path] = (
                sorted({source_ref_by_id[source_id] for source_id in matched_source_ids if source_id in source_ref_by_id}),
                sorted({evidence_id for source_id in matched_source_ids for evidence_id in evidence_by_source.get(source_id, [])}),
            )
    return result


def flatten_facts(prefix: str, value: Any) -> list[tuple[str, Any]]:
    if isinstance(value, dict):
        output: list[tuple[str, Any]] = []
        for key in sorted(value):
            output.extend(flatten_facts(f"{prefix}.{key}" if prefix else str(key), value[key]))
        return output
    if isinstance(value, list):
        return [(prefix, value)] if value else []
    if value is None or value == "":
        return []
    return [(prefix, value)]


def plan_material_records(
    service: ReportMemoryService,
    namespace: MemoryNamespace,
    roots: dict[str, Any],
    *,
    source_refs: list[str],
    evidence_ids: list[str],
    field_provenance: dict[str, tuple[list[str], list[str]]] | None = None,
) -> list[MemoryRecord]:
    records = []
    for path, value in flatten_facts("", roots):
        serialized = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        memory_id = "fact-" + hashlib.sha256(
            f"{namespace.namespace_id}:{namespace.report_id or 'global'}:"
            f"{namespace.version_id or 'current'}:{path}:{serialized}".encode("utf-8")
        ).hexdigest()[:24]
        fact_sources, fact_evidence = (field_provenance or {}).get(path, (source_refs, evidence_ids))
        if not fact_sources and not fact_evidence:
            raise ValueError(f"material fact has no provenance: {path}")
        records.append(service.make_record(
            namespace,
            memory_id=memory_id,
            memory_type="fact",
            subject="report_material",
            predicate=path,
            value=value,
            content=f"{path}={serialized}",
            source_refs=fact_sources,
            evidence_ids=fact_evidence,
            confidence=1.0,
        ))
    return records
