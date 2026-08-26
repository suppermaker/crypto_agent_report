from __future__ import annotations

from typing import Any


class ChapterWritingError(RuntimeError):
    def __init__(
        self,
        section_id: str,
        message: str,
        *,
        chapter_title: str | None = None,
        prompt_name: str | None = None,
    ) -> None:
        super().__init__(message)
        self.section_id = section_id
        self.chapter_title = chapter_title
        self.prompt_name = prompt_name


class ChapterEvidenceMissingError(ChapterWritingError):
    pass


def chapter_failure_detail(exc: BaseException, chapter_titles: dict[str, str]) -> dict[str, Any]:
    section_id = str(getattr(exc, "section_id", "") or "")
    chapter_title = str(getattr(exc, "chapter_title", "") or chapter_titles.get(section_id, section_id) or "")
    detail: dict[str, Any] = {
        "section_id": section_id,
        "chapter_title": chapter_title,
        "error_class": type(exc).__name__,
        "message": str(exc),
    }
    prompt_name = getattr(exc, "prompt_name", None)
    if isinstance(prompt_name, str) and prompt_name:
        detail["prompt_name"] = prompt_name
    return detail
