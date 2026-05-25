from __future__ import annotations

import logging
import shutil
from pathlib import Path


LOGGER = logging.getLogger("crypto_agent.report.orchestrator")
DEFAULT_OUTPUT_RETENTION_LIMIT = 5


def cleanup_output_retention(output_root: str | Path, *, keep: int = DEFAULT_OUTPUT_RETENTION_LIMIT) -> dict[str, int]:
    """Keep only the newest files/directories in each orchestrator output bucket."""
    root = Path(output_root).expanduser().resolve()
    if keep < 1 or not root.exists() or not root.is_dir():
        return {}

    deleted: dict[str, int] = {}
    for bucket in _retention_buckets(root):
        count = _cleanup_bucket(bucket, keep=keep)
        if count:
            deleted[str(bucket.relative_to(root))] = count
    if deleted:
        LOGGER.info("[report_orchestrator] output retention cleanup completed: %s", deleted)
    return deleted


def _retention_buckets(root: Path) -> list[Path]:
    buckets = [child for child in root.iterdir() if child.is_dir() and not child.name.startswith(".")]
    lifecycle_sessions = root / "lifecycle" / "report_lifecycle"
    if lifecycle_sessions.is_dir():
        buckets = [bucket for bucket in buckets if bucket != root / "lifecycle"]
        buckets.append(lifecycle_sessions)
    return sorted(buckets)


def _cleanup_bucket(bucket: Path, *, keep: int) -> int:
    candidates = [child for child in bucket.iterdir() if _is_retention_candidate(child)]
    stale = sorted(candidates, key=_sort_key, reverse=True)[keep:]
    deleted = 0
    for path in stale:
        try:
            if path.is_dir():
                shutil.rmtree(path)
            else:
                path.unlink()
            deleted += 1
        except FileNotFoundError:
            continue
        except OSError:
            LOGGER.exception("[report_orchestrator] failed to remove old output artifact: %s", path)
    return deleted


def _is_retention_candidate(path: Path) -> bool:
    if path.name.startswith(".") or path.name.startswith("~") or path.suffix in {".tmp", ".lock"}:
        return False
    return path.is_file() or path.is_dir()


def _sort_key(path: Path) -> tuple[float, str]:
    try:
        stat = path.stat()
    except FileNotFoundError:
        return (0.0, path.name)
    return (stat.st_mtime, path.name)
