from __future__ import annotations

import asyncio
import concurrent.futures
import threading
from pathlib import Path

import pytest

from crypto_agent_domain.report.tools import (
    ChatModelSpec,
    DASHSCOPE_OPENAI_CLIENT,
    DASHSCOPE_EMBEDDING_MODEL,
    EmbeddingModelSpec,
    OpenAICompatibleSpec,
    PREPROCESSOR_CHAT_MODEL,
    REPORT_MILVUS_VECTOR_STORE,
    WRITER_CHAT_MODEL,
    ReportClientProvider,
    ReportHttpClient,
    ReportVectorStoreRuntime,
)


def test_report_client_provider_uses_named_chat_specs() -> None:
    captured: list[ChatModelSpec] = []

    def fake_chat_factory(spec: ChatModelSpec) -> dict[str, object]:
        captured.append(spec)
        return {"model": spec.model, "temperature": spec.temperature}

    provider = ReportClientProvider(chat_model_factory=fake_chat_factory)

    assert provider.build_preprocessor_llm() == {"model": "qwen3.7-max", "temperature": 0}
    assert provider.build_writer_llm() == {"model": "qwen3.7-max", "temperature": 0.1}
    assert captured == [PREPROCESSOR_CHAT_MODEL, WRITER_CHAT_MODEL]


def test_report_client_provider_uses_named_openai_compatible_specs() -> None:
    captured: list[OpenAICompatibleSpec] = []

    def fake_openai_factory(spec: OpenAICompatibleSpec) -> dict[str, object]:
        captured.append(spec)
        return {"base_url": spec.base_url, "api_key_env": spec.api_key_env}

    provider = ReportClientProvider(openai_client_factory=fake_openai_factory)

    assert provider.build_dashscope_openai_client() == {
        "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "api_key_env": "DASHSCOPE_API_KEY",
    }
    assert captured == [DASHSCOPE_OPENAI_CLIENT]


def test_default_openai_compatible_client_allows_base_url_env_override(monkeypatch) -> None:
    captured: dict[str, object] = {}

    class FakeOpenAI:
        def __init__(self, **kwargs: object) -> None:
            captured.update(kwargs)

    monkeypatch.setenv("DASHSCOPE_API_KEY", "test-key")
    monkeypatch.setenv("DASHSCOPE_BASE_URL", "https://dashscope-proxy.example/v1")
    monkeypatch.setenv("REPORT_OPENAI_CLIENT_TIMEOUT_SECONDS", "22.5")
    monkeypatch.setenv("REPORT_OPENAI_CLIENT_MAX_RETRIES", "0")
    monkeypatch.setattr("openai.OpenAI", FakeOpenAI)

    provider = ReportClientProvider()
    provider.build_dashscope_openai_client()

    assert captured == {
        "api_key": "test-key",
        "base_url": "https://dashscope-proxy.example/v1",
        "timeout": 22.5,
        "max_retries": 0,
    }


def test_default_chat_model_uses_bounded_timeout_and_retries(monkeypatch) -> None:
    captured: dict[str, object] = {}

    class FakeChatOpenAI:
        def __init__(self, **kwargs: object) -> None:
            captured.update(kwargs)

    monkeypatch.setenv("QWEN_API_KEY", "test-key")
    monkeypatch.setenv("QWEN_BASE_URL", "https://qwen-proxy.example/v1")
    monkeypatch.setenv("REPORT_WRITER_LLM_TIMEOUT_SECONDS", "15.5")
    monkeypatch.setenv("REPORT_WRITER_LLM_MAX_RETRIES", "0")
    monkeypatch.setenv("REPORT_WRITER_LLM_MAX_TOKENS", "1234")
    monkeypatch.setattr("langchain_openai.ChatOpenAI", FakeChatOpenAI)

    provider = ReportClientProvider()
    provider.build_writer_llm()

    assert captured == {
        "model": "qwen3.7-max",
        "temperature": 0.1,
        "api_key": "test-key",
        "base_url": "https://qwen-proxy.example/v1",
        "timeout": 15.5,
        "max_retries": 0,
        "max_tokens": 1234,
        "extra_body": {"enable_thinking": False},
        "model_kwargs": {
            "response_format": {"type": "json_object"},
        },
    }


def test_default_chat_model_uses_dashscope_endpoint(monkeypatch) -> None:
    captured: dict[str, object] = {}

    class FakeChatOpenAI:
        def __init__(self, **kwargs: object) -> None:
            captured.update(kwargs)

    monkeypatch.setenv("QWEN_API_KEY", "test-key")
    monkeypatch.delenv("QWEN_BASE_URL", raising=False)
    monkeypatch.setattr("langchain_openai.ChatOpenAI", FakeChatOpenAI)

    ReportClientProvider().build_writer_llm()

    assert captured["base_url"] == "https://dashscope.aliyuncs.com/compatible-mode/v1"


def test_report_client_provider_uses_named_embedding_specs() -> None:
    captured: list[EmbeddingModelSpec] = []

    def fake_embedding_factory(spec: EmbeddingModelSpec) -> dict[str, object]:
        captured.append(spec)
        return {"model": spec.model, "api_key_env": spec.api_key_env}

    provider = ReportClientProvider(embedding_model_factory=fake_embedding_factory)

    assert provider.build_dashscope_embedding_model() == {
        "model": "text-embedding-v3",
        "api_key_env": "DASHSCOPE_API_KEY",
    }
    assert captured == [DASHSCOPE_EMBEDDING_MODEL]


def test_report_vector_store_runtime_embeds_and_queries_with_configured_clients() -> None:
    calls: list[tuple[str, dict[str, object]]] = []

    class FakeSplitter:
        def __init__(self, **kwargs: object) -> None:
            calls.append(("splitter", kwargs))

        def split_text(self, content: str) -> list[str]:
            assert content == "甲。乙"
            return ["甲", "乙"]

    class FakeMilvus:
        def __init__(self, **kwargs: object) -> None:
            calls.append(("milvus_init", kwargs))

        @classmethod
        def from_texts(cls, **kwargs: object) -> object:
            calls.append(("from_texts", kwargs))
            return cls()

        def similarity_search_with_score_by_vector(self, vector: list[float], k: int) -> list[tuple[str, float]]:
            calls.append(("query", {"vector": vector, "k": k}))
            return [("doc", 0.1)]

    class FakeEmbedding:
        def embed_query(self, query: str) -> list[float]:
            calls.append(("embed_query", {"query": query}))
            return [0.1, 0.2]

    runtime = ReportVectorStoreRuntime(
        spec=REPORT_MILVUS_VECTOR_STORE,
        embedding_model=FakeEmbedding(),
        milvus_cls=FakeMilvus,
        text_splitter_factory=FakeSplitter,
    )

    assert runtime.embed("/tmp/vector-a", "甲。乙") == "/tmp/vector-a.db"
    assert runtime.query("/tmp/vector-a.db", "甲", 1) == [("doc", 0.1)]
    assert runtime.query("/tmp/vector-a.db", "乙", 1) == [("doc", 0.1)]
    assert len([call for call in calls if call[0] == "milvus_init"]) == 2
    assert calls[0][0] == "splitter"
    assert calls[1] == (
        "from_texts",
        {
            "texts": ["甲", "乙"],
            "metadatas": [{"chunk_index": 0}, {"chunk_index": 1}],
            "embedding": runtime.embedding_model,
            "connection_args": {"uri": "/tmp/vector-a.db"},
            "collection_name": "security_knowledge",
            "index_params": {"index_type": "AUTOINDEX", "metric_type": "COSINE", "params": {}},
            "search_params": {"metric_type": "COSINE", "params": {}},
            "drop_old": True,
        },
    )


def test_report_client_provider_builds_vector_store_runtime_from_factories() -> None:
    captured: list[object] = []

    def fake_embedding_factory(spec: EmbeddingModelSpec) -> dict[str, str]:
        captured.append(spec)
        return {"embedding": spec.model}

    def fake_runtime_factory(spec: object, embedding_model: object) -> dict[str, object]:
        captured.extend([spec, embedding_model])
        return {"spec": spec, "embedding_model": embedding_model}

    provider = ReportClientProvider(
        embedding_model_factory=fake_embedding_factory,
        vector_store_runtime_factory=fake_runtime_factory,
    )

    runtime = provider.build_document_vector_store_runtime()

    assert runtime == {
        "spec": REPORT_MILVUS_VECTOR_STORE,
        "embedding_model": {"embedding": "text-embedding-v3"},
    }
    assert captured == [DASHSCOPE_EMBEDDING_MODEL, REPORT_MILVUS_VECTOR_STORE, {"embedding": "text-embedding-v3"}]


def test_report_vector_runtime_indexes_segment_metadata_and_caches_query_embeddings(tmp_path) -> None:
    calls: list[tuple[str, object]] = []

    class FakeMilvus:
        @classmethod
        def from_texts(cls, **kwargs: object) -> object:
            calls.append(("from_texts", kwargs))
            Path(kwargs["connection_args"]["uri"]).write_text("index", encoding="utf-8")
            return cls()

    class FakeEmbedding:
        def embed_queries(self, queries: list[str]) -> list[list[float]]:
            calls.append(("embed_queries", list(queries)))
            return [[float(index)] for index, _ in enumerate(queries, start=1)]

    runtime = ReportVectorStoreRuntime(
        spec=REPORT_MILVUS_VECTOR_STORE,
        embedding_model=FakeEmbedding(),
        milvus_cls=FakeMilvus,
        text_splitter_factory=lambda **_: None,
    )
    segments = [
        {
            "segment_id": "seg-a",
            "source_id": "source-a",
            "source_name": "a.txt",
            "char_start": 0,
            "char_end": 2,
            "token_count": 2,
            "text": "正文",
            "retrieval_text": "章节路径：第一章\n正文",
            "chapter_path": ["第一章"],
            "section_title": "第一章",
            "segment_kind": "section",
        },
        {
            "segment_id": "seg-b",
            "source_id": "source-b",
            "source_name": "b.txt",
            "char_start": 0,
            "char_end": 2,
            "token_count": 2,
            "text": "补充",
        },
    ]

    assert runtime.index_segments(str(tmp_path / "corpus"), segments) == str(tmp_path / "corpus.db")
    assert runtime.embed_queries(["系统名称", "证书编号"]) == [[1.0], [2.0]]
    assert runtime.embed_queries(["系统名称"]) == [[1.0]]
    assert len([call for call in calls if call[0] == "embed_queries"]) == 1
    metadata = next(call[1]["metadatas"] for call in calls if call[0] == "from_texts")
    assert metadata[0]["segment_id"] == "seg-a"
    assert metadata[0]["evidence_text"] == "正文"
    assert metadata[0]["chapter_path"] == "第一章"
    assert metadata[0]["section_title"] == "第一章"
    assert metadata[1]["chapter_path"] == ""
    assert metadata[1]["section_title"] == ""
    assert all(
        not isinstance(value, (list, tuple)) and value is not None
        for item in metadata
        for value in item.values()
    )
    indexed = next(call[1]["texts"] for call in calls if call[0] == "from_texts")
    assert indexed == ["章节路径：第一章\n正文", "补充"]
    manifest = __import__("json").loads((tmp_path / "corpus.db.manifest.json").read_text(encoding="utf-8"))
    assert manifest["segments"][0]["text"] == "正文"
    assert manifest["segments"][0]["retrieval_text"] == "章节路径：第一章\n正文"


def test_segment_index_is_order_independent_and_recovers_uncommitted_database(tmp_path) -> None:
    calls = 0

    class FakeMilvus:
        @classmethod
        def from_texts(cls, **kwargs: object) -> object:
            nonlocal calls
            calls += 1
            Path(kwargs["connection_args"]["uri"]).write_text("index", encoding="utf-8")
            return cls()

    runtime = ReportVectorStoreRuntime(
        spec=REPORT_MILVUS_VECTOR_STORE,
        embedding_model=object(),
        milvus_cls=FakeMilvus,
        text_splitter_factory=lambda **_: None,
    )

    def segment(segment_id: str) -> dict[str, object]:
        return {
            "segment_id": segment_id,
            "source_id": segment_id,
            "source_name": segment_id,
            "char_start": 0,
            "char_end": 1,
            "token_count": 1,
            "text": "甲",
        }

    uri = str(tmp_path / "corpus")
    target = Path(f"{uri}.db")
    target.write_text("partial", encoding="utf-8")
    assert runtime.index_segments(uri, [segment("a"), segment("b")]) == str(target)
    assert runtime.index_segments(uri, [segment("b"), segment("a")]) == str(target)
    assert calls == 1


def test_segment_index_rebuilds_inconsistent_database_manifest_pair(tmp_path) -> None:
    calls = 0

    class FakeMilvus:
        @classmethod
        def from_texts(cls, **kwargs: object) -> object:
            nonlocal calls
            calls += 1
            Path(kwargs["connection_args"]["uri"]).write_text("rebuilt", encoding="utf-8")
            return cls()

    runtime = ReportVectorStoreRuntime(
        spec=REPORT_MILVUS_VECTOR_STORE,
        embedding_model=object(),
        milvus_cls=FakeMilvus,
        text_splitter_factory=lambda **_: None,
    )
    uri = str(tmp_path / "corpus")
    Path(f"{uri}.db").write_text("new-database-from-interrupted-commit", encoding="utf-8")
    Path(f"{uri}.db.manifest.json").write_text('{"segment_ids":["old"]}', encoding="utf-8")
    segments = [{
        "segment_id": "seg-new",
        "source_id": "source-new",
        "source_name": "new.txt",
        "char_start": 0,
        "char_end": 1,
        "token_count": 1,
        "text": "新",
    }]

    assert runtime.index_segments(uri, segments) == f"{uri}.db"
    assert calls == 1
    assert Path(f"{uri}.db").read_text(encoding="utf-8") == "rebuilt"


def test_segment_index_failed_rebuild_preserves_last_committed_pair(tmp_path) -> None:
    class FailingMilvus:
        @classmethod
        def from_texts(cls, **_kwargs: object) -> object:
            raise RuntimeError("injected build failure")

    runtime = ReportVectorStoreRuntime(
        spec=REPORT_MILVUS_VECTOR_STORE,
        embedding_model=object(),
        milvus_cls=FailingMilvus,
        text_splitter_factory=lambda **_: None,
    )
    uri = str(tmp_path / "corpus")
    database = Path(f"{uri}.db")
    manifest = Path(f"{uri}.db.manifest.json")
    database.write_text("last-committed-database", encoding="utf-8")
    manifest.write_text('{"segment_ids":["old"]}', encoding="utf-8")
    segments = [{
        "segment_id": "new",
        "source_id": "source-new",
        "source_name": "new.txt",
        "char_start": 0,
        "char_end": 1,
        "token_count": 1,
        "text": "new",
    }]

    with pytest.raises(RuntimeError, match="injected build failure"):
        runtime.index_segments(uri, segments)

    assert database.read_text(encoding="utf-8") == "last-committed-database"
    assert manifest.read_text(encoding="utf-8") == '{"segment_ids":["old"]}'


def test_segment_index_serializes_concurrent_builds(tmp_path) -> None:
    calls = 0
    call_lock = threading.Lock()

    class FakeMilvus:
        @classmethod
        def from_texts(cls, **kwargs: object) -> object:
            nonlocal calls
            with call_lock:
                calls += 1
            Path(kwargs["connection_args"]["uri"]).write_text("index", encoding="utf-8")
            return cls()

    runtime = ReportVectorStoreRuntime(
        spec=REPORT_MILVUS_VECTOR_STORE,
        embedding_model=object(),
        milvus_cls=FakeMilvus,
        text_splitter_factory=lambda **_: None,
    )
    segments = [{
        "segment_id": "seg-a",
        "source_id": "source-a",
        "source_name": "a",
        "char_start": 0,
        "char_end": 1,
        "token_count": 1,
        "text": "甲",
    }]
    uri = str(tmp_path / "corpus")
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(lambda _: runtime.index_segments(uri, segments), range(2)))
    assert results == [f"{uri}.db", f"{uri}.db"]
    assert calls == 1


def test_default_embedding_client_passes_query_role_and_timeout(monkeypatch) -> None:
    calls: list[dict[str, object]] = []

    class Response:
        status_code = 200
        output = {"embeddings": [{"embedding": [0.1]}]}
        code = None
        message = None

    class FakeTextEmbedding:
        @classmethod
        def call(cls, **kwargs: object) -> Response:
            calls.append(kwargs)
            return Response()

    monkeypatch.setenv("DASHSCOPE_API_KEY", "test-key")
    monkeypatch.setenv("REPORT_EMBEDDING_TIMEOUT_SECONDS", "12.5")
    monkeypatch.setattr("dashscope.TextEmbedding", FakeTextEmbedding)
    model = ReportClientProvider().build_dashscope_embedding_model()

    assert model.embed_query("系统名称") == [0.1]
    assert calls == [{
        "model": "text-embedding-v3",
        "input": ["系统名称"],
        "text_type": "query",
        "api_key": "test-key",
        "request_timeout": 12.5,
    }]


def test_embedding_client_batches_queries_and_retries_transient_status(monkeypatch) -> None:
    calls: list[dict[str, object]] = []

    class Response:
        code = None
        message = None

        def __init__(self, status_code: int, count: int = 0) -> None:
            self.status_code = status_code
            self.output = {"embeddings": [{"embedding": [float(index)]} for index in range(count)]}

    class FakeTextEmbedding:
        @classmethod
        def call(cls, **kwargs: object) -> Response:
            calls.append(kwargs)
            if len(calls) == 1:
                return Response(429)
            return Response(200, len(kwargs["input"]))

    monkeypatch.setattr("time.sleep", lambda _seconds: None)
    monkeypatch.setenv("DASHSCOPE_API_KEY", "test-key")
    monkeypatch.setattr("dashscope.TextEmbedding", FakeTextEmbedding)
    model = ReportClientProvider().build_dashscope_embedding_model()

    vectors = model.embed_queries([f"query-{index}" for index in range(11)])

    assert len(vectors) == 11
    assert [len(call["input"]) for call in calls] == [10, 10, 1]
    assert {call["text_type"] for call in calls} == {"query"}
    assert {call["request_timeout"] for call in calls} == {60.0}


def test_embedding_client_does_not_retry_non_transient_status(monkeypatch) -> None:
    calls = 0

    class Response:
        status_code = 400
        output = {}
        code = "InvalidParameter"
        message = "bad request"

    class FakeTextEmbedding:
        @classmethod
        def call(cls, **_kwargs: object) -> Response:
            nonlocal calls
            calls += 1
            return Response()

    monkeypatch.setenv("DASHSCOPE_API_KEY", "test-key")
    monkeypatch.setattr("dashscope.TextEmbedding", FakeTextEmbedding)
    model = ReportClientProvider().build_dashscope_embedding_model()

    with pytest.raises(RuntimeError, match="status=400"):
        model.embed_query("query")
    assert calls == 1


def test_default_embedding_model_requires_api_key(monkeypatch) -> None:
    monkeypatch.delenv("DASHSCOPE_API_KEY", raising=False)
    provider = ReportClientProvider()

    try:
        provider.build_dashscope_embedding_model()
    except ValueError as exc:
        assert "DASHSCOPE_API_KEY is required" in str(exc)
    else:
        raise AssertionError("expected missing DASHSCOPE_API_KEY to raise ValueError")


def test_report_http_client_runs_requests_through_single_async_boundary() -> None:
    calls: list[tuple[str, str, dict[str, object]]] = []

    def fake_request(method: str, url: str, **kwargs: object) -> dict[str, object]:
        calls.append((method, url, kwargs))
        return {"ok": True, "method": method, "url": url}

    async def run() -> None:
        client = ReportHttpClient(request_func=fake_request)
        response = await client.post("https://example.test/api", json={"a": 1})

        assert response == {"ok": True, "method": "POST", "url": "https://example.test/api"}
        assert calls == [("POST", "https://example.test/api", {"json": {"a": 1}, "timeout": 60})]

    asyncio.run(run())
