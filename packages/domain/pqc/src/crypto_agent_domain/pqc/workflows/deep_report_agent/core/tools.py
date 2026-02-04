"""Writing Agent 工具定义模块。

本模块定义了用于 ReAct Agent 写作的工具函数，包括学术/NIST 来源搜索等。
这些工具使用 @tool 装饰器，以便 LangGraph create_react_agent 能够正确识别和调用。
"""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional

from langchain_core.tools import tool

from .search import SearchClient, SearchItem


def _format_search_results_for_agent(items: List[SearchItem]) -> str:
    """将搜索结果格式化为可读字符串供 Agent 使用。

    Args:
        items: CuratedSearchItem 列表

    Returns:
        格式化后的字符串，包含每个来源的标题、URL、类型和内容摘要
    """
    if not items:
        return "No results found. Consider refining your search queries or using different keywords."

    lines: List[str] = []
    for i, item in enumerate(items, 1):
        lines.append(f"[Source {i}]")
        lines.append(f"  Title: {item.title}")
        lines.append(f"  URL: {item.url}")
        lines.append(f"  Type: {item.source_type} | Domain: {item.domain}")
        if item.snippet:
            snippet_preview = item.snippet[:600].strip()
            if len(item.snippet) > 600:
                snippet_preview += "..."
            lines.append(f"  Snippet: {snippet_preview}")
        if item.raw_content:
            content_preview = item.raw_content[:1500].strip()
            if len(item.raw_content) > 1500:
                content_preview += "..."
            lines.append(f"  Content: {content_preview}")
        lines.append("")  # 空行分隔

    return "\n".join(lines)


def create_search_tool_with_callback(
    *,
    search_client: SearchClient,
    on_results: Optional[Callable[[List[SearchItem], int], None]] = None,
    config: Optional[Dict[str, Any]] = None,
) -> Any:
    """Create a domain-agnostic search tool with a result callback.

    Args:
        on_results: 回调函数，接收 (搜索结果列表, 工具调用次数) 参数。
                   用于将搜索到的新来源同步到全局状态。
        config: 报告配置字典。

    Returns:
        带 @tool 装饰的搜索函数
    """

    @tool("search_sources")
    def search_sources(
        queries: List[str],
        topic: str,
        max_results_per_query: int = 3,
        max_keep: int = 5,
    ) -> str:
        """Search topic-relevant sources.

        Use this tool when you need additional evidence, citations, or technical details
        that are not sufficiently covered in the provided research sources.

        IMPORTANT:
        - Only search when existing sources are insufficient for the current section.
        - Prefer using provided sources first before searching for new ones.
        - Formulate precise, specific queries for better results.

        Args:
            queries: List of search query strings. Use 1-3 focused queries.
            topic: The main topic for relevance filtering.
            max_results_per_query: Maximum results per query (default 3, max 5).
            max_keep: Maximum total sources to keep after LLM filtering (default 5, max 10).

        Returns:
            Formatted search results with titles, URLs, types, and content snippets.
            Use the returned information to support your writing with proper citations.
        """
        # 参数边界检查
        max_results_per_query = max(1, min(5, int(max_results_per_query or 3)))
        max_keep = max(1, min(10, int(max_keep or 5)))

        # 执行搜索
        result = search_client.search(
            topic=topic,
            queries=queries,
            max_results_per_query=max_results_per_query,
            max_keep=max_keep,
            config=config,
        )

        # 触发回调，用于状态更新
        if on_results is not None:
            on_results(result.items, result.tool_calls_used)

        # 返回格式化结果供 Agent 使用
        return _format_search_results_for_agent(result.items)

    return search_sources


def create_writing_tools(
    *,
    search_client: SearchClient,
    on_search_results: Optional[Callable[[List[SearchItem], int], None]] = None,
    config: Optional[Dict[str, Any]] = None,
) -> List[Any]:
    """Create tools for the writing agent (search only by default)."""
    tools: List[Any] = [
        create_search_tool_with_callback(
            search_client=search_client,
            on_results=on_search_results,
            config=config,
        ),
    ]
    return tools
