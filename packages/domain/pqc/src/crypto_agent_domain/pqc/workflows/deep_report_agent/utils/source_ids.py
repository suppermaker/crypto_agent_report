from __future__ import annotations

from datetime import datetime, timezone


def make_source_id(*, prefix: str = "src_") -> str:
    """Generate a citekey/source id used across the pipeline.

    Best practice:
    - Stable prefix to avoid numeric-only keys.
    - Timestamp + microseconds for low collision risk.
    """

    p = str(prefix or "").strip()
    if p and not p.endswith("_"):
        p = p + "_"
    ts = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S%f")
    return f"{p}{ts}" if p else ts
