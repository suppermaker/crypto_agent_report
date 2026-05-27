from __future__ import annotations

import os
import platform
from contextlib import AbstractContextManager
from pathlib import Path
from types import TracebackType
from typing import Protocol


class LifecycleLock(Protocol):
    def acquire(self, thread_key: str) -> AbstractContextManager[None]:
        raise NotImplementedError


class PosixFileLifecycleLock:
    def __init__(self, root_dir: str | Path) -> None:
        if os.name != "posix" or platform.system() != "Linux":
            raise RuntimeError("PosixFileLifecycleLock requires Linux/POSIX file locking semantics.")
        self.root_dir = Path(root_dir).expanduser().resolve()
        self.root_dir.mkdir(parents=True, exist_ok=True)

    def acquire(self, thread_key: str) -> AbstractContextManager[None]:
        return _HeldPosixFileLock(self.root_dir / f"{thread_key}.lock")


class _HeldPosixFileLock(AbstractContextManager[None]):
    def __init__(self, path: Path) -> None:
        self.path = path
        self._handle = None

    def __enter__(self) -> None:
        import fcntl

        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._handle = self.path.open("a+", encoding="utf-8")
        try:
            fcntl.flock(self._handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BaseException:
            if self._handle is not None:
                self._handle.close()
                self._handle = None
            raise
        return None

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> bool | None:
        import fcntl

        if self._handle is not None:
            fcntl.flock(self._handle.fileno(), fcntl.LOCK_UN)
            self._handle.close()
            self._handle = None
        return None
