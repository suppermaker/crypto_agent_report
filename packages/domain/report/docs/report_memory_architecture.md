# Report Agent Memory Architecture

## Storage roles

- LangGraph checkpoint: transient execution recovery only.
- `ReportMemoryService` and the selected lifecycle session store: authoritative structured memory. Production can select `PostgresReportSessionStore` for session, revision, evidence and fact records.
- Report Writer PostgreSQL tables: generation runs, chapter status and results, and sealed pre-render snapshots.
- Milvus-Lite: rebuildable semantic index, never the source of truth.
- MinIO: content-addressed immutable large artifacts.

The isolation boundary is the SHA-256 namespace derived from canonical JSON
`[tenant_id, owner_user_id, thread_id]`. Placeholder or path-like identifiers
are rejected.

## Fact and event memory

- Fact memory is the current business authority. `MemoryRecord` stores typed values,
  provenance, evidence references, report/version scope, confidence and the
  `active/disputed/stale/superseded/deleted` lifecycle used by generation and
  publication gates.
- Event memory is an append-only audit timeline. `ReportEventStore` records fact
  upserts, conflicts, explicit resolutions, source invalidations, activated material
  revisions and published report versions. Event IDs and idempotency keys are
  deterministic so crash retries do not duplicate history.
- Event memory is not replayed to infer current facts and is not included in the
  Writer fact context. Current values always come from active fact memory.
- Message archive events preserve raw conversation envelopes for compaction. They are
  distinct from structured business events and cannot be used as report facts.
- Memory-sync and lifecycle journals are technical recovery state. Their
  `pending -> memory_committed -> indexed -> completed` transitions are not business
  events and remain separate from the audit timeline.
- Business event payloads contain identifiers, state transitions and references; they
  do not copy source documents, complete fact content or model chain-of-thought.

## Invariants

1. Every memory record carries the matching namespace and SHA-256 content hash.
2. PostgreSQL lifecycle updates commit as transactions. File-store writes use POSIX locks, temporary-file replacement, file fsync and directory fsync.
3. Conflicting values for one subject/predicate remain `disputed` until the full
   conflict group is resolved explicitly.
4. `disputed` or `stale` memories block publication for the target report.
5. Prompt injection includes only active, provenance-bearing records and stays
   inside the global context budget.
6. Missing identity, corrupt state, bad manifest or storage failure is fatal and
   must not be converted into an empty-memory response.

## Deployment boundary

Use a shared Linux/POSIX runtime filesystem for versioned DOCX snapshots,
lifecycle locks, download registrations, and the derived indexes. PostgreSQL
keeps the structured authority and Writer records durable across workers. In
file mode the runtime volume also contains the structured authority.

Memory is isolated per trusted `(tenant_id, owner_user_id, thread_id)` tuple. A
report/version is an optional record scope inside that conversation namespace;
it is not the physical isolation boundary. LangGraph receives the logical
thread ID while the checkpoint adapter derives a separate composite physical ID.

## Runtime flow

1. The authenticated gateway establishes tenant/user identity and the chat ID
   supplies the logical thread identity.
2. The lifecycle store writes a material revision and a `pending` memory-sync
   journal in the same authoritative session update.
3. The shared material-fact planner produces deterministic records; the sync
   coordinator commits authority, rebuilds Milvus Lite, validates the index and
   completes the journal under a renewable lease.
4. A new turn reads active records from the same physically scoped store,
   excludes stale/disputed/deleted records, and injects a bounded context.
5. Changed sources mark old records stale. The writer computes direct and
   reverse-dependent chapters, preserves unaffected generated sections and
   clears the pending invalidation only after successful publication.
6. Conversation events are archived before checkpoint compaction. MinIO upload,
   manifest persistence, immutable summary write and watermark CAS all complete
   before LangGraph receives `RemoveMessage` updates.

## Project structure

```text
apps/backend/src/crypto_agent_backend/api/
  auth.py                         HMAC principal and replay protection
  endpoints.py                    authenticated chat and opaque downloads
packages/core/src/crypto_agent_core/runtime/context/
  context.py                      required execution identity
  file_checkpointer.py            durable checkpoint and physical ID adapter
packages/domain/report/src/crypto_agent_domain/report/
  domain/report_memory/
    models.py                     fact authority schemas and state invariants
    event_memory.py               append-only structured business-event timeline
    service.py                    transactional structured-memory operations
    material_facts.py             deterministic material fact planner
    vector_index.py               rebuildable Milvus Lite index
    artifacts.py                  content-addressed MinIO artifacts/manifests
    message_archive.py            event archive, summaries and watermark CAS
    deletion.py                   durable cascade-deletion coordinator
  capabilities/memory_tools/      internal read/search/write/artifact tools
  middleware/memory_context.py    bounded prompt-memory renderer
  tools/sessions/
    file_session_store.py         locked, atomic JSON authority
    identity.py                   trusted composite physical session keys
  workflows/report_lifecycle/
    downloads.py                  owner-scoped report download registry
    lifecycle/                    sessions, journals, leases and publish gates
    services/memory_sync.py       crash recovery/reconciliation coordinator
    services/invalidation.py      impacted-chapter closure
    nodes/                        runtime integration and context compaction
scripts/data_pipelines/report_memory/
  migrate_legacy_session.py       explicit legacy migration
  validate_memory_store.py        offline authority validator
```

## Operations

- `CRYPTO_AGENT_CHECKPOINT_ROOT` selects durable checkpoint storage.
- `CRYPTO_AGENT_REPORT_LIFECYCLE_STORAGE=postgres` and `CRYPTO_AGENT_REPORT_WRITER_STORAGE=postgres`
  select database storage. Apply the Report SQL migration and import existing scoped metadata before switching lifecycle storage.
- `CRYPTO_AGENT_REPORT_RUNTIME_ROOT` selects the shared report runtime and
  download-registry root.
- `CRYPTO_AGENT_AUTH_SECRET` is mandatory for chat/download API access and must
  contain at least 32 bytes.
- `REPORT_MEMORY_ARTIFACTS_ENABLED=true` enables MinIO artifact offload and then
  requires complete S3 credentials; there is no silent local fallback.
- Namespace removal must call `ReportMemoryDeletionCoordinator`. Its external
  deletion journal survives final authority purge and makes partial cleanup
  retryable. Lifecycle, vector, artifact, and checkpoint cleanup are required by
  default; deployments must explicitly disable a stage when that subsystem is
  disabled. The vector stage removes the complete namespace directory, including
  superseded generations. Final compaction retains a minimal authority tombstone
  so a concurrent or delayed writer cannot resurrect the namespace.

## Conversation archive and compaction

The message archive is append-only and keeps stable message IDs, sequence numbers,
content hashes, and previous-event links. Once the pending-event threshold is met,
an injectable structured-output model summarizes all pending events except the
configured recent tail. The commit order is strict: upload the content-addressed
summary to MinIO when enabled, persist its manifest and immutable local summary,
then atomically advance the archive watermark. LangGraph `RemoveMessage` updates
are emitted only after that watermark commit. Model, object-store, manifest, or
CAS failures propagate and leave checkpoint messages untouched for a safe retry.

## Context and execution budgets

- Prompt memory selection ranks active provenance-bearing records by task-token overlap, confidence and update time. Records are inserted atomically; no fact is partially truncated.
- The fallback token estimator is versioned as `utf8-bytes-ceil-div-3/v1`. Deployments may set `report_context_window_tokens` and `report_output_reserve_tokens`; records or summaries that cannot fit are omitted with an explicit prompt marker and warning; individual facts are never partially truncated.
- Tool deadlines, call budgets and executor-local deduplication are scoped by tenant, user, thread and version. Side-effect deduplication requires a caller-provided idempotency key.
- Writer model usage records provider tokens when supplied and separately marks estimates when usage metadata is absent. Model-call and token budgets fail closed; chapter model routes are explicit and never used as an error fallback.
- Hybrid chapter retrieval stores immutable segment text in the material-index manifest so BM25 and vector rankings can be fused without treating generated text as evidence. Legacy indexes must be re-ingested.
