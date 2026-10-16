from __future__ import annotations

import argparse
import json
from pathlib import Path

from crypto_agent_domain.report.domain.report_memory import MemoryState


def validate(root: Path) -> int:
    files = sorted(root.rglob("report_memory/*/state.json"))
    failures = []
    for path in files:
        try:
            MemoryState.model_validate(json.loads(path.read_text(encoding="utf-8")))
        except Exception as exc:
            failures.append((path, exc))
    if failures:
        for path, exc in failures:
            print(f"INVALID {path}: {type(exc).__name__}: {exc}")
        raise RuntimeError(f"{len(failures)} invalid memory state file(s)")
    print(f"validated_memory_states={len(files)}")
    return len(files)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    validate(args.root.expanduser().resolve())
