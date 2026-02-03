import os
import urllib.error
import urllib.request
from typing import Annotated, Literal

from langchain.tools import tool
from langgraph.prebuilt import InjectedState
from langgraph.types import Command

from crypto_agent_capabilities.vector_search import vector_search_with_format_output
from crypto_agent_domain.tc.rag.vector_store import get_vector_store
from crypto_agent_domain.tc.searching.prompts import prompt_answering

# ----------------- 初始化设置 -----------------
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com/'

# ----------------- 查询函数 -----------------
@tool
def search(keywords: str):
    """
    Search for relevant documents in the vector database and return the top k results.
    Args:
        keywords: The keywords to search for.
    Returns:
        A list of documents that are relevant to the query.
    """
    vector_store = get_vector_store()
    if vector_store is None:
        return "向量库不可用。"

    collection_name = os.environ.get(
        "TC_COLLECTION", os.environ.get("OE_AGENT_COLLECTION", "oe_agent_docs")
    )
    return vector_search_with_format_output(
        keywords,
        vector_store=vector_store,
        collection_name=collection_name,
        prompt_after=prompt_answering,
    )


@tool
def mirror_fetch(url: str, max_bytes: int = 200_000, timeout: int = 8):
    """
    Fetch a URL via China-friendly mirrors to avoid GitHub access issues.
    Args:
        url: The original URL (https://...).
        max_bytes: Maximum bytes to return.
        timeout: Request timeout seconds.
    Returns:
        A short text payload with the fetched content and the mirror used.
    """
    if not url or not url.startswith(("http://", "https://")):
        return "mirror_fetch: invalid url"

    mirror_prefixes = (
        os.environ.get("TC_MIRROR_PREFIXES")
        or os.environ.get(
            "OE_AGENT_MIRROR_PREFIXES",
            "https://ghproxy.com/,https://mirror.ghproxy.com/,https://ghproxy.net/",
        )
    )
    prefixes = [p.strip() for p in mirror_prefixes.split(",") if p.strip()]
    if not prefixes:
        prefixes = ["https://ghproxy.com/"]

    errors = []
    for prefix in prefixes:
        mirror_url = prefix.format(url=url)
        if "{url}" not in prefix:
            mirror_url = prefix + url
        try:
            req = urllib.request.Request(
                mirror_url,
                headers={
                    "User-Agent": "Mozilla/5.0 (OE-Agent Mirror Fetch)",
                    "Accept": "text/plain, text/html, */*",
                },
                method="GET",
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = resp.read(max_bytes)
                text = data.decode("utf-8", errors="ignore")
                return (
                    f"[mirror_fetch] mirror={mirror_url}\n"
                    f"[mirror_fetch] status={resp.status}\n"
                    f"{text}"
                )
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError) as exc:
            errors.append(f"{prefix}: {exc}")
            continue
        except Exception as exc:
            errors.append(f"{prefix}: {exc}")
            continue

    return "mirror_fetch failed. " + "; ".join(errors[:3])


@tool
def transfer_to_planning_agent(state: Annotated[dict, InjectedState]) -> Command[
    Literal["planning_agent"]]:
    """Transfer to planning_agent."""

    return Command(
        goto="planning_agent",
    )


@tool
def finish():
    """
    Finish the interaction when the task is complete OR if the assistant cannot proceed further with the task.
    """
    return "Task completed. No further action required."
