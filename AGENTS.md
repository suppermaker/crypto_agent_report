# CryptoAgent Engineering Invariants

## Report memory

- LangGraph checkpoints recover execution; they are not business memory.
- `ReportMemoryService` and the selected lifecycle store are authoritative state. Use PostgreSQL lifecycle storage for production and the file store for compatibility.
- Fact memory is current business authority; append-only event memory is audit history only and must never be replayed as current report facts.
- Message archives are raw conversation history, while memory-sync journals are technical recovery state; neither may be merged into the business event timeline.
- Milvus-Lite is a derived, rebuildable semantic index.
- MinIO stores immutable content-addressed artifacts, never mutable session pointers.
- Production requires real tenant, user and thread identity. Placeholder IDs are forbidden.
- Memory writes require provenance and every generated report fact must reference evidence or a source event.
- Memory conflicts and stale facts block publication until explicitly resolved or superseded.
- Namespace removal must use `ReportMemoryDeletionCoordinator`; its durable journal
  is the retry authority for memory tombstones, lifecycle files, Milvus-Lite,
  MinIO artifacts, and identity-scoped checkpoints. Never bypass its path and
  namespace-containment checks.
- Material memory synchronization uses the lifecycle journal state machine:
  `pending -> memory_committed -> indexed -> completed`.
- Storage and model errors must propagate. Do not replace failures with empty results or local fallback.
- The shared Linux/POSIX runtime volume holds versioned DOCX, file locks, and derived material indexes. File-backed authority also requires this volume.
- Any change to memory schema, checkpoint semantics, artifact layout or deployment assumptions must update this file and `packages/domain/report/docs/report_memory_architecture.md`.

## Gateway identity and downloads

- Backend chat and report download routes are fail-closed unless `CRYPTO_AGENT_AUTH_SECRET` is configured.
- The gateway HMAC covers method, request target, timestamp, request ID, tenant, user, and the SHA-256 body digest; replay IDs are claimed atomically in `CRYPTO_AGENT_AUTH_REPLAY_ROOT`.
- Signed tenant/user identity is authoritative. Request metadata may assert the user but cannot select or override it.
- Published report downloads use owner-scoped opaque artifact IDs from `ReportDownloadRegistry`; callers may not submit filesystem paths or redirect URLs.
- `CRYPTO_AGENT_REPORT_RUNTIME_ROOT` must point at the same persistent runtime root used by report publication so all backend workers see the download registry.

- Report publication requires passed integrity, consistency and evidence-coverage gates; model/tool budget failures must remain explicit.

## Report chapter Skills

- Runtime chapter Skills live in the Report package's `assets/skills/<name>/SKILL.md`.
- The Writer discovers Skills from frontmatter and loads the selected body only when a `ChapterSchema.skill_name` matches the catalog. A missing or invalid configured Skill fails the chapter.
- Chapter dependencies, scoring, output contracts, and publication gates remain enforced in code.

## Report generation persistence

- Production Writer runs and chapter checkpoints use PostgreSQL when `CRYPTO_AGENT_REPORT_WRITER_STORAGE=postgres`.
- Persist successful chapter content and evidence together before marking the chapter succeeded. Keep the sealed pre-render snapshot immutable and use its run ID in report state and the published version index.
- Use the trusted tenant, owner, and thread for all writer lookups. Namespace deletion must delete writer runs and retain a PostgreSQL tombstone.
- Bump `CRYPTO_AGENT_REPORT_WRITER_REVISION` when generation rules change in a way that makes incomplete runs incompatible. Keep the Report runtime volume shared between workers for artifact snapshots and lifecycle locks.

## Debuggability

- Preserve traceable IDs for namespace, material revision, memory revision, operation and report version.
- Log writes, retrievals, conflicts, invalidations, index rebuilds and publication gates.
- Never catch broad exceptions without logging and re-raising or returning an explicit failed service result.
