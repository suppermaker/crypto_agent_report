from __future__ import annotations

import inspect
import logging
from typing import Any

from crypto_agent_domain.report.tools.report_tools.report_manifest import frontend_milestone_for

LOGGER = logging.getLogger("crypto_agent.report.writer")
LOGGER.setLevel(logging.INFO)


async def notify(progress_callback: Any, message: str, *, frontend: bool = False) -> None:
    LOGGER.info("[report_writer] %s", message)
    if progress_callback is None or not frontend:
        return
    result = progress_callback(message)
    if inspect.isawaitable(result):
        await result


def milestone_for(chapter_id: str) -> str | None:
    return frontend_milestone_for(chapter_id)
