from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from .snapshot import compare_pipeline_snapshots
from .types import PipelineSnapshot


def _load_snapshot(path: Path) -> PipelineSnapshot:
    payload: Any = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(payload, dict) and "pipeline_snapshot" in payload:
        payload = payload["pipeline_snapshot"]
    if isinstance(payload, dict) and isinstance(payload.get("revision"), dict):
        payload = payload["revision"].get("pipeline_snapshot")
    return PipelineSnapshot.model_validate(payload)


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify or compare immutable report pipeline snapshots.")
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("--compare", type=Path)
    args = parser.parse_args()

    snapshot = _load_snapshot(args.snapshot)
    if args.compare is None:
        output = snapshot.model_dump(mode="json")
    else:
        output = compare_pipeline_snapshots(snapshot, _load_snapshot(args.compare)).model_dump(mode="json")
    print(json.dumps(output, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
