from __future__ import annotations

from pathlib import Path
from typing import Any, Optional

from docx import Document

from .constants import TABLE_ROW_SEPARATOR


def resolve_allowed_roots(context: dict[str, Any]) -> list[Path]:
    roots = context.get("allowed_paths") or context.get("allowed_roots") or []
    if not roots:
        return []
    resolved: list[Path] = []
    for item in roots:
        try:
            resolved.append(Path(str(item)).expanduser().resolve())
        except Exception:
            continue
    return resolved


def is_path_allowed(target: Path, roots: list[Path]) -> bool:
    if not roots:
        return True
    for root in roots:
        try:
            target.relative_to(root)
            return True
        except ValueError:
            continue
    return False


def slice_lines(lines: list[str], offset: Optional[int], limit: Optional[int]) -> tuple[list[str], int, int, bool]:
    total = len(lines)
    if total == 0:
        return [], 0, 0, False

    if offset is None:
        start_idx = 0
    elif offset > 0:
        start_idx = min(offset - 1, total)
    else:
        start_idx = max(total + offset, 0)

    if limit is None:
        end_idx = total
        truncated = False
    else:
        end_idx = min(start_idx + limit, total)
        truncated = end_idx < total

    sliced = lines[start_idx:end_idx]
    start_line = start_idx + 1 if sliced else 0
    end_line = end_idx if sliced else 0
    return sliced, start_line, end_line, truncated


def read_docx_lines(path: Path) -> list[str]:
    document = Document(str(path))
    lines: list[str] = []
    for paragraph in document.paragraphs:
        lines.append(paragraph.text)
    for table_idx, table in enumerate(document.tables, start=1):
        lines.append(f"[TABLE {table_idx}]")
        for row_idx, row in enumerate(table.rows, start=1):
            cell_texts = [cell.text.strip().replace("\n", " ") for cell in row.cells]
            lines.append(f"[TABLE {table_idx}][ROW {row_idx}] " + TABLE_ROW_SEPARATOR.join(cell_texts))
    return lines

