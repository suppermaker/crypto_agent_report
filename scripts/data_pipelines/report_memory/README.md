# Report memory operations

The authoritative report memory is stored by `FileSessionStore` under
`<lifecycle_root>/report_memory/<namespace_id>/state.json`. Milvus-Lite indexes
are derived and may be rebuilt; MinIO objects are immutable artifacts only.

Deployment requires Linux/POSIX and a persistent filesystem shared by every
worker that may serve the same conversation. Missing real user/thread IDs are
fatal. Run validation before and after migration:

```bash
.venv/bin/python scripts/data_pipelines/report_memory/validate_memory_store.py <lifecycle_root>
```

Never edit state JSON manually. Conflict resolution and invalidation must go
through `ReportMemoryService` so sequence numbers and revisions remain auditable.
