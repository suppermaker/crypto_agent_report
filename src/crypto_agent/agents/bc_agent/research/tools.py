from pathlib import Path
from langchain.tools import tool
from langchain_core.documents import Document
from langsmith import traceable

from crypto_agent.agents.bc_agent.research.RAG.retrieval import milvus_retriever, rerank

@traceable(run_type="parser", name="Format Retrieved Documents")
def format_docs(docs: list[Document]) -> str:
    """Render retrieved documents into markdown with section headers and separators."""
    sections: list[str] = []

    for doc in docs:
        metadata = doc.metadata or {}
        source_value = metadata.get("source")
        if source_value:
            source_path = Path(source_value)
            parent_name = source_path.parent.name
            source_name = parent_name or source_path.stem or "Unknown Source"
        else:
            source_name = "Unknown Source"

        header1 = metadata.get("Header1") or "N/A"
        header2 = metadata.get("Header2") or "N/A"
        title = f"## {source_name} : {header1} : {header2}"

        content = (doc.page_content or "").strip()
        section = f"{title}\n\n{content}".strip()
        sections.append(section)

    return "\n\n---\n\n".join([section for section in sections if section])


@tool(parse_docstring=True)
def retrieve_documents(query: str) -> str:
    """Retrieve and format markdown passages relevant to the supplied keywords.

    Args:
        query: Query string used to search the Milvus markdown collection.

    Returns:
        Markdown string combining the top matches separated by `---`, with headings that
        expose the source folder and markdown headers captured during ingestion.
    """
    retriever = milvus_retriever.with_fallbacks([])
    documents = retriever.invoke(query)
    reranked_docs = rerank(query=query, documents=documents, k=5)
    return format_docs(reranked_docs)


if __name__ == "__main__":
    result = retrieve_documents("ERC20")
    print(result)