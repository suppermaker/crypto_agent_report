from __future__ import annotations

import argparse
import json
from pathlib import Path

from crypto_agent_domain.report.domain.report_memory import MemoryNamespace


def migrate(root: Path, *, tenant_id: str, dry_run: bool) -> int:
    migrated = 0
    lifecycle = root / "report_lifecycle"
    if not lifecycle.is_dir():
        raise FileNotFoundError(f"legacy lifecycle root does not exist: {lifecycle}")
    for session_path in sorted(lifecycle.glob("*/session.json")):
        payload = json.loads(session_path.read_text(encoding="utf-8"))
        thread_id = str(payload.get("thread_id") or session_path.parent.name)
        user_id = str(payload.get("owner_user_id") or "")
        namespace = MemoryNamespace(
            tenant_id=tenant_id,
            owner_user_id=user_id,
            thread_id=thread_id,
            report_id=payload.get("active_report_id"),
            version_id=payload.get("active_version_id"),
        )
        marker = root / "report_memory" / namespace.namespace_id / "legacy_session.json"
        if marker.exists():
            existing = json.loads(marker.read_text(encoding="utf-8"))
            if existing != payload:
                raise ValueError(f"migration target differs from source: {marker}")
            continue
        print(f"MIGRATE {session_path} -> {marker}")
        if not dry_run:
            marker.parent.mkdir(parents=True, exist_ok=True)
            temp = marker.with_suffix(".tmp")
            temp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
            temp.replace(marker)
        migrated += 1
    return migrated


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--tenant-id", required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    count = migrate(args.root.expanduser().resolve(), tenant_id=args.tenant_id, dry_run=not args.apply)
    print(f"migrated_sessions={count} dry_run={not args.apply}")
