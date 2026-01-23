import types

import pytest
from crypto_agent_pqc import retrieval as rag_retrieval
from crypto_agent_pqc import tools as rag_tools
from langchain_core.documents import Document


@pytest.fixture(autouse=True)
def reset_grade_doc(monkeypatch):
    # Ensure each test starts with a predictable grade_doc implementation
    monkeypatch.setattr(rag_retrieval, "grade_doc", lambda keywords, doc: 0.5)


def test_rerank_orders_documents_by_score(monkeypatch):
    docs = [
        Document(page_content="Doc A"),
        Document(page_content="Doc B"),
        Document(page_content="Doc C"),
    ]

    scores = {"Doc A": 0.1, "Doc B": 0.9, "Doc C": 0.5}

    def fake_grade_doc(keywords, doc):
        return scores[doc.page_content]

    monkeypatch.setattr(rag_retrieval, "grade_doc", fake_grade_doc)

    ranked_docs = rag_retrieval.rerank({"keywords": "test", "docs": docs, "k": 2})

    assert [doc.page_content for doc in ranked_docs] == ["Doc B", "Doc C"]


def test_rerank_returns_top_docs_when_exception(monkeypatch):
    docs = [Document(page_content=f"Doc {idx}") for idx in range(3)]

    def exploding_grade_doc(*_args, **_kwargs):
        raise RuntimeError("boom")

    monkeypatch.setattr(rag_retrieval, "grade_doc", exploding_grade_doc)

    ranked_docs = rag_retrieval.rerank({"keywords": "test", "docs": docs, "k": 2})

    assert ranked_docs == docs[:2]


def test_format_docs_includes_headers_and_content():
    docs = [
        Document(
            page_content="Important details",
            metadata={
                "source": "repo/docs/source.md",
                "Header1": "Intro",
                "Header2": "Overview",
            },
        ),
        Document(page_content="", metadata={"source": "repo/readme.md"}),
    ]

    formatted = rag_tools.format_docs(docs)

    assert "## docs : Intro : Overview" in formatted
    assert "Important details" in formatted
    assert formatted.count("---") == 1


def test_retrieve_documents_runs_pipeline(monkeypatch):
    output_docs = [
        Document(
            page_content="Content",
            metadata={"source": "repo/file.md", "Header1": "H1", "Header2": "H2"},
        )
    ]

    class DummyRetriever:
        def with_fallbacks(self, _fallbacks):
            return self

        def __ror__(self, selector):
            class Pipeline:
                def __init__(self, docs, selector):
                    self._docs = docs
                    self._selector = selector

                def invoke(self, inputs):
                    # Ensure the selector can pull the keywords without raising
                    _ = self._selector(inputs)
                    return self._docs

            return Pipeline(output_docs, selector)

    class DummyChain:
        def __init__(self, docs_pipeline):
            self._docs_pipeline = docs_pipeline
            self._steps = []

        def __or__(self, step):
            self._steps.append(step)
            return self

        def invoke(self, inputs):
            payload = dict(inputs)
            payload["docs"] = self._docs_pipeline.invoke(inputs)
            result = payload
            for step in self._steps:
                result = step(result)
            return result

    fake_passthrough = types.SimpleNamespace(
        assign=lambda **kwargs: DummyChain(kwargs["docs"])
    )

    monkeypatch.setattr(rag_tools, "milvus_retriever", DummyRetriever())
    monkeypatch.setattr(rag_tools, "RunnablePassthrough", fake_passthrough)
    monkeypatch.setattr(rag_retrieval, "grade_doc", lambda *args, **kwargs: 1.0)

    result = rag_tools.retrieve_documents.invoke({"keywords": "keyword"})

    assert "Content" in result
