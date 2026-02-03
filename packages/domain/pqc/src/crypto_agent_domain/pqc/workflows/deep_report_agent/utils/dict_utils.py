from __future__ import annotations

from typing import Any, Dict


def merge_dicts(a: Dict[str, Any] | None, b: Dict[str, Any] | None) -> Dict[str, Any]:
    """Merge two dictionaries, with b taking precedence over a.

    Used as a reducer for LangGraph state annotations.
    """
    out: Dict[str, Any] = {}
    if isinstance(a, dict):
        out.update(a)
    if isinstance(b, dict):
        out.update(b)
    return out
