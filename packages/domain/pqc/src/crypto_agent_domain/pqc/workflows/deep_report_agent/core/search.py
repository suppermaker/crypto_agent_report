from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Protocol, Sequence


@dataclass(frozen=True)
class SearchItem:
    """A normalized search result item.

    Domain-specific search implementations MUST adapt their outputs to this schema
    so the rest of the pipeline can remain domain-agnostic.
    """

    url: str
    title: str
    snippet: str = ""
    raw_content: Optional[str] = None
    domain: str = ""
    source_type: str = "web"
    score: float = 0.0


@dataclass
class SearchResult:
    items: List[SearchItem] = field(default_factory=list)
    tool_calls_used: int = 0
    issues: List[Dict[str, Any]] = field(default_factory=list)
    debug: Dict[str, Any] = field(default_factory=dict)
    schema_version: str = "v1"


class SearchClient(Protocol):
    """Domain-specific search client.

    Implementations can use any combination of web search / vector retrieval /
    internal databases, but must return SearchResult with normalized items.
    """

    def search(
        self,
        *,
        topic: str,
        queries: Sequence[str],
        max_results_per_query: int,
        max_keep: int,
        config: Dict[str, Any] | None = None,
        debug: bool = False,
    ) -> SearchResult:  # pragma: no cover
        ...
