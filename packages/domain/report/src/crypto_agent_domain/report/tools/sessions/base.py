from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from collections.abc import Callable
from typing import Any


class ToolSessionStore(ABC):
    @abstractmethod
    async def load(self, key: str) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    async def save(self, key: str, data: dict[str, Any]) -> None:
        raise NotImplementedError

    @abstractmethod
    async def update(
        self,
        key: str,
        updater: Callable[[dict[str, Any]], dict[str, Any]],
    ) -> dict[str, Any]:
        """Atomically load, transform, and save one session value."""
        raise NotImplementedError

    @abstractmethod
    async def exists(self, key: str) -> bool:
        raise NotImplementedError

    @abstractmethod
    def path_for(self, key: str) -> Path:
        raise NotImplementedError
