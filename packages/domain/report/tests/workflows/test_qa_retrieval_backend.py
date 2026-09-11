from __future__ import annotations

import pytest

from crypto_agent_domain.report.workflows.qa_problem.rag import vector_store
from crypto_agent_domain.report.workflows.qa_problem import tools as qa_tools


def test_file_retrieval_is_used_only_when_explicitly_configured(monkeypatch) -> None:
    expected = [{"metadata": {"qid": "Q00001"}}]
    monkeypatch.setenv("REPORT_QA_RETRIEVAL_BACKEND", "files")
    monkeypatch.setattr(vector_store, "_search_files", lambda query, top_k: expected)
    monkeypatch.setattr(
        vector_store,
        "get_vector_store",
        lambda: pytest.fail("vector backend must not be initialized in files mode"),
    )

    assert vector_store.search_questions("密码测评") == expected


def test_vector_failure_does_not_switch_to_file_search(monkeypatch) -> None:
    monkeypatch.setenv("REPORT_QA_RETRIEVAL_BACKEND", "vector")
    monkeypatch.setattr(
        vector_store,
        "get_vector_store",
        lambda: (_ for _ in ()).throw(RuntimeError("vector unavailable")),
    )
    monkeypatch.setattr(
        vector_store,
        "_search_files",
        lambda query, top_k: pytest.fail("file backend must not be used implicitly"),
    )

    with pytest.raises(RuntimeError, match="vector unavailable"):
        vector_store.search_questions("密码测评")


def test_unknown_retrieval_backend_is_rejected(monkeypatch) -> None:
    monkeypatch.setenv("REPORT_QA_RETRIEVAL_BACKEND", "automatic")

    with pytest.raises(ValueError, match="must be `vector` or `files`"):
        vector_store.search_questions("密码测评")


def test_qa_tool_surfaces_backend_configuration_error(monkeypatch) -> None:
    monkeypatch.setattr(
        qa_tools,
        "search_questions",
        lambda **kwargs: (_ for _ in ()).throw(RuntimeError("collection unavailable")),
    )

    result = qa_tools._search_impl("密码测评", 5)

    assert "题库检索服务不可用" in result
    assert "REPORT_QA_RETRIEVAL_BACKEND" in result
