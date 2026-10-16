from __future__ import annotations

import asyncio
from pathlib import Path

from crypto_agent_domain.report.domain.report_memory import (
    MemoryArtifactManifest,
    MemoryNamespace,
    ReportMemoryArtifactStore,
    ReportMemoryService,
    ReportMemoryVectorIndex,
)
from crypto_agent_domain.report.tools.base import ToolResult
from crypto_agent_domain.report.tools.core.base import BaseTool
from crypto_agent_domain.report.tools.core.context import ToolExecutionContext
from crypto_agent_domain.report.tools.core.enums import ToolExposure
from crypto_agent_domain.report.tools.sessions import FileSessionStore

from .types import (
    ArtifactReadInput,
    ArtifactReadOutput,
    MemoryReadInput,
    MemoryRecordOutput,
    MemorySearchInput,
    MemorySearchOutput,
    MemoryWriteInput,
)


class _MemoryToolMixin:
    @staticmethod
    def _runtime(context: ToolExecutionContext) -> tuple[ReportMemoryService, MemoryNamespace]:
        cfg = context.configurable
        tenant_id = context.tenant_id or cfg.get("tenant_id")
        user_id = context.user_id
        thread_id = context.thread_id
        root = cfg.get("lifecycle_root")
        roots = cfg.get("lifecycle_root_roots") or []
        if not tenant_id or not user_id or not thread_id or not root or not roots:
            raise ValueError("trusted tenant_id, user_id, thread_id and lifecycle_root are required")
        root_path = Path(root).expanduser().resolve()
        if any(candidate.exists() and candidate.is_symlink() for candidate in [root_path, *root_path.parents]):
            raise ValueError("lifecycle_root cannot contain symlink components")
        allowed = [Path(item).expanduser().resolve() for item in roots]
        if not any(root_path == item or item in root_path.parents for item in allowed):
            raise PermissionError("lifecycle_root is outside allowed roots")
        namespace = MemoryNamespace(
            tenant_id=tenant_id, owner_user_id=user_id, thread_id=thread_id,
            report_id=context.report_id, version_id=context.version_id,
        )
        if cfg.get("lifecycle_physical_namespace") is True:
            from crypto_agent_domain.report.workflows.report_lifecycle.runtime_config import _build_lifecycle_store
            # Execution identity is authoritative; callers need not duplicate it
            # inside configurable merely to select the physical store.
            scoped_cfg = {
                **cfg,
                "tenant_id": tenant_id,
                "user_id": user_id,
                "thread_id": thread_id,
            }
            scoped_store = _build_lifecycle_store({"configurable": scoped_cfg}).session_store
        else:
            scoped_store = FileSessionStore(root_path)
        return ReportMemoryService(scoped_store), namespace

    @staticmethod
    def _vector_index(context: ToolExecutionContext, namespace: MemoryNamespace, root: Path) -> ReportMemoryVectorIndex | None:
        provider = context.runtime
        if provider is None or not hasattr(provider, "build_memory_vector_store_runtime"):
            return None
        runtime = provider.build_memory_vector_store_runtime()
        return ReportMemoryVectorIndex(runtime, root / "vectors" / "memory")


class MemoryReadToolImpl(_MemoryToolMixin, BaseTool[MemoryReadInput, MemoryRecordOutput]):
    name = "memory_read"
    input_model = MemoryReadInput
    output_model = MemoryRecordOutput
    exposure = ToolExposure.INTERNAL_ONLY
    is_read_only = True
    is_concurrency_safe = True

    async def execute(self, args, context):
        service, namespace = self._runtime(context)
        record = await service.read(namespace, args.memory_id)
        return ToolResult(data=MemoryRecordOutput(record=record.model_dump(mode="json")))


class MemorySearchToolImpl(_MemoryToolMixin, BaseTool[MemorySearchInput, MemorySearchOutput]):
    name = "memory_search"
    input_model = MemorySearchInput
    output_model = MemorySearchOutput
    exposure = ToolExposure.INTERNAL_ONLY
    is_read_only = True
    is_concurrency_safe = True

    async def execute(self, args, context):
        service, namespace = self._runtime(context)
        query = args.query.casefold().strip()
        if not query:
            raise ValueError("memory_search query must not be blank")
        ranked = []
        for attempt in range(2):
            before = await service.load_state(namespace)
            records = await service.list_active(namespace, report_id=namespace.report_id)
            authority_root = getattr(service.store, "root_dir", None)
            if authority_root is None:
                raise TypeError("memory search requires a file-backed authoritative store")
            vector_index = self._vector_index(context, namespace, Path(authority_root))
            if vector_index is not None and records:
                revision_id = sorted(before.revisions)[-1] if before.revisions else "current"
                uri = await asyncio.to_thread(vector_index.rebuild, namespace, records, revision_id)
                hits = await asyncio.to_thread(vector_index.search, namespace, uri, args.query, k=args.limit)
                by_id = {item.memory_id: item for item in records}
                ranked = []
                seen = set()
                for hit in hits:
                    metadata = getattr(hit[0], "metadata", {}) if isinstance(hit, tuple) and len(hit) == 2 else {}
                    memory_id = metadata.get("segment_id")
                    if not memory_id or memory_id in seen or memory_id not in by_id:
                        raise ValueError("memory vector index returned an invalid segment_id")
                    seen.add(memory_id)
                    ranked.append(by_id[memory_id])
            else:
                ranked = [
                    item for item in records
                    if query in item.content.casefold()
                    or query in item.subject.casefold()
                    or query in item.predicate.casefold()
                ]
                ranked.sort(key=lambda item: item.confidence, reverse=True)
            after = await service.load_state(namespace)
            if after.sequence_number == before.sequence_number:
                break
            if attempt == 1:
                raise RuntimeError("memory state changed during retrieval")
        return ToolResult(data=MemorySearchOutput(records=[item.model_dump(mode="json") for item in ranked[:args.limit]]))


class MemoryWriteToolImpl(_MemoryToolMixin, BaseTool[MemoryWriteInput, MemoryRecordOutput]):
    name = "memory_write"
    input_model = MemoryWriteInput
    output_model = MemoryRecordOutput
    exposure = ToolExposure.INTERNAL_ONLY
    is_read_only = False
    is_concurrency_safe = True

    async def execute(self, args, context):
        if not args.source_refs and not args.evidence_ids:
            raise ValueError("memory_write requires source_refs or evidence_ids")
        service, namespace = self._runtime(context)
        record = await service.write(
            namespace, memory_id=args.memory_id, memory_type=args.memory_type,
            subject=args.subject, predicate=args.predicate, value=args.value,
            content=args.content, source_refs=args.source_refs, evidence_ids=args.evidence_ids,
            confidence=args.confidence, report_id=namespace.report_id,
            version_id=namespace.version_id, source_event_ids=args.source_event_ids,
        )
        return ToolResult(data=MemoryRecordOutput(record=record.model_dump(mode="json")))


class ArtifactReadToolImpl(_MemoryToolMixin, BaseTool[ArtifactReadInput, ArtifactReadOutput]):
    name = "artifact_read"
    input_model = ArtifactReadInput
    output_model = ArtifactReadOutput
    exposure = ToolExposure.INTERNAL_ONLY
    is_read_only = True
    is_concurrency_safe = True

    async def execute(self, args, context):
        service, namespace = self._runtime(context)
        cfg = context.configurable
        # Reuse the authority store selected by _runtime so manifests cannot drift
        # into a different tenant/user physical scope.
        session_store = service.store
        manifest_payload = await session_store.load(
            f"report_memory/{namespace.namespace_id}/artifacts/{args.artifact_id}"
        )
        if not manifest_payload:
            raise FileNotFoundError(f"artifact manifest not found: {args.artifact_id}")
        manifest = MemoryArtifactManifest.from_dict(manifest_payload)
        if manifest.artifact_id != args.artifact_id:
            raise ValueError("artifact manifest id does not match lookup id")
        object_store = cfg.get("memory_artifact_object_store")
        if object_store is None:
            from crypto_agent_domain.report.workflows.report_lifecycle.runtime_config import (
                _build_memory_artifact_object_store,
            )
            object_store = _build_memory_artifact_object_store(cfg)
        if object_store is None:
            raise RuntimeError("memory artifact object store is not configured")
        payload = await asyncio.to_thread(
            ReportMemoryArtifactStore(object_store).get_json_from_manifest,
            namespace,
            manifest,
        )
        return ToolResult(data=ArtifactReadOutput(artifact_id=args.artifact_id, payload=payload))


MemoryReadTool = MemoryReadToolImpl()
MemorySearchTool = MemorySearchToolImpl()
MemoryWriteTool = MemoryWriteToolImpl()
ArtifactReadTool = ArtifactReadToolImpl()
