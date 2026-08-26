from __future__ import annotations

import asyncio
import hashlib
import json
import os
import threading
from dataclasses import dataclass
from typing import Any, Callable

import requests


@dataclass(frozen=True)
class ChatModelSpec:
    """Report workflow chat model wiring sourced from environment variables."""

    model: str
    temperature: float
    api_key_env: str = "QWEN_API_KEY"
    base_url_env: str = "QWEN_BASE_URL"
    timeout_seconds: float = 120.0
    max_retries: int = 1
    max_tokens: int | None = None
    timeout_env: str | None = None
    max_retries_env: str | None = None
    max_tokens_env: str | None = None


@dataclass(frozen=True)
class OpenAICompatibleSpec:
    """OpenAI-compatible client wiring sourced from environment variables."""

    api_key_env: str
    base_url: str
    base_url_env: str | None = None


@dataclass(frozen=True)
class EmbeddingModelSpec:
    """Embedding model wiring sourced from environment variables."""

    model: str
    api_key_env: str = "DASHSCOPE_API_KEY"


@dataclass(frozen=True)
class MilvusVectorStoreSpec:
    """Local Milvus vector store settings for report document embedding."""

    collection_name: str = "security_knowledge"
    chunk_size: int = 800
    chunk_overlap: int = 120
    separators: tuple[str, ...] = ("\n\n", "\n", "。", "！", "，", "")
    metric_type: str = "COSINE"
    schema_version: str = "report-material-v1"


PREPROCESSOR_CHAT_MODEL = ChatModelSpec(
    model="qwen3-max",
    temperature=0,
    timeout_seconds=300.0,
    max_retries=1,
    max_tokens=4096,
    timeout_env="REPORT_PREPROCESSOR_LLM_TIMEOUT_SECONDS",
    max_retries_env="REPORT_PREPROCESSOR_LLM_MAX_RETRIES",
    max_tokens_env="REPORT_PREPROCESSOR_LLM_MAX_TOKENS",
)
WRITER_CHAT_MODEL = ChatModelSpec(
    model="qwen3.7-max",
    temperature=0.1,
    timeout_seconds=300.0,
    max_retries=1,
    max_tokens=18192,
    timeout_env="REPORT_WRITER_LLM_TIMEOUT_SECONDS",
    max_retries_env="REPORT_WRITER_LLM_MAX_RETRIES",
    max_tokens_env="REPORT_WRITER_LLM_MAX_TOKENS",
)
DASHSCOPE_OPENAI_CLIENT = OpenAICompatibleSpec(
    api_key_env="DASHSCOPE_API_KEY",
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    base_url_env="DASHSCOPE_BASE_URL",
)
DASHSCOPE_EMBEDDING_MODEL = EmbeddingModelSpec(model="text-embedding-v3")
REPORT_MILVUS_VECTOR_STORE = MilvusVectorStoreSpec()


def report_vector_index_version(
    spec: MilvusVectorStoreSpec = REPORT_MILVUS_VECTOR_STORE,
    embedding_model: EmbeddingModelSpec = DASHSCOPE_EMBEDDING_MODEL,
) -> str:
    payload = json.dumps(
        {
            "embedding_model": embedding_model.model,
            "chunk_size": spec.chunk_size,
            "chunk_overlap": spec.chunk_overlap,
            "separators": spec.separators,
            "metric_type": spec.metric_type,
            "schema_version": spec.schema_version,
        },
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(payload.encode("ascii")).hexdigest()[:12]

ChatModelFactory = Callable[[ChatModelSpec], Any]
OpenAICompatibleClientFactory = Callable[[OpenAICompatibleSpec], Any]
EmbeddingModelFactory = Callable[[EmbeddingModelSpec], Any]
VectorStoreRuntimeFactory = Callable[[MilvusVectorStoreSpec, Any], "ReportVectorStoreRuntime"]
HttpRequestFunc = Callable[..., Any]


class ReportHttpClient:
    """Async boundary for report workflow HTTP calls.

    The implementation intentionally preserves the existing synchronous
    requests client semantics and moves thread offloading into one reusable
    runtime component.
    """

    def __init__(self, request_func: HttpRequestFunc | None = None) -> None:
        self._request_func = request_func or requests.request

    def request_sync(self, method: str, url: str, **kwargs: Any) -> Any:
        return self._request_func(method, url, **kwargs)

    async def request(self, method: str, url: str, **kwargs: Any) -> Any:
        return await asyncio.to_thread(self.request_sync, method, url, **kwargs)

    async def get(self, url: str, **kwargs: Any) -> Any:
        return await self.request("GET", url, **kwargs)

    async def post(self, url: str, **kwargs: Any) -> Any:
        return await self.request("POST", url, **kwargs)


class ReportVectorStoreRuntime:
    """Runtime wrapper for document embedding and local Milvus query."""

    def __init__(
        self,
        *,
        spec: MilvusVectorStoreSpec,
        embedding_model: Any,
        milvus_cls: Any,
        text_splitter_factory: Callable[..., Any],
    ) -> None:
        self.spec = spec
        self.embedding_model = embedding_model
        self._milvus_cls = milvus_cls
        self._text_splitter_factory = text_splitter_factory
        self._vector_stores: dict[str, Any] = {}
        self._vector_store_lock = threading.Lock()

    def _index_params(self) -> dict[str, Any]:
        return {"index_type": "AUTOINDEX", "metric_type": self.spec.metric_type, "params": {}}

    def _search_params(self) -> dict[str, Any]:
        return {"metric_type": self.spec.metric_type, "params": {}}

    def embed(self, uri: str, content: str) -> str:
        splitter = self._text_splitter_factory(
            chunk_size=self.spec.chunk_size,
            chunk_overlap=self.spec.chunk_overlap,
            separators=list(self.spec.separators),
        )
        chunks = splitter.split_text(content)
        self._milvus_cls.from_texts(
            texts=chunks,
            metadatas=[{"chunk_index": index} for index in range(len(chunks))],
            embedding=self.embedding_model,
            connection_args={"uri": f"{uri}.db"},
            collection_name=self.spec.collection_name,
            index_params=self._index_params(),
            search_params=self._search_params(),
            drop_old=True,
        )
        return f"{uri}.db"

    def query(self, uri: str, query: str, k: int = 3) -> Any:
        return self.query_by_vector(uri, self.embed_query(query), k)

    def embed_query(self, query: str) -> list[float]:
        return list(self.embedding_model.embed_query(query))

    def query_by_vector(self, uri: str, query_vector: list[float], k: int = 3) -> Any:
        vector_db = self._vector_store(uri)
        return vector_db.similarity_search_with_score_by_vector(query_vector, k=k)

    def _vector_store(self, uri: str) -> Any:
        with self._vector_store_lock:
            vector_db = self._vector_stores.get(uri)
            if vector_db is None:
                vector_db = self._milvus_cls(
                    embedding_function=self.embedding_model,
                    connection_args={"uri": uri},
                    collection_name=self.spec.collection_name,
                    index_params=self._index_params(),
                    search_params=self._search_params(),
                )
                self._vector_stores[uri] = vector_db
            return vector_db


class ReportClientProvider:
    """Factory and holder for external clients used by report workflows."""

    def __init__(
        self,
        *,
        chat_model_factory: ChatModelFactory | None = None,
        openai_client_factory: OpenAICompatibleClientFactory | None = None,
        embedding_model_factory: EmbeddingModelFactory | None = None,
        vector_store_runtime_factory: VectorStoreRuntimeFactory | None = None,
        http_client: ReportHttpClient | None = None,
    ) -> None:
        self._chat_model_factory = chat_model_factory or _build_chat_model
        self._openai_client_factory = openai_client_factory or _build_openai_compatible_client
        self._embedding_model_factory = embedding_model_factory or _build_embedding_model
        self._vector_store_runtime_factory = vector_store_runtime_factory or _build_vector_store_runtime
        self.http = http_client or ReportHttpClient()

    def build_chat_model(self, spec: ChatModelSpec) -> Any:
        return self._chat_model_factory(spec)

    def build_preprocessor_llm(self) -> Any:
        return self.build_chat_model(PREPROCESSOR_CHAT_MODEL)

    def build_writer_llm(self) -> Any:
        return self.build_chat_model(WRITER_CHAT_MODEL)

    def build_openai_compatible_client(self, spec: OpenAICompatibleSpec) -> Any:
        return self._openai_client_factory(spec)

    def build_dashscope_openai_client(self) -> Any:
        return self.build_openai_compatible_client(DASHSCOPE_OPENAI_CLIENT)

    def build_embedding_model(self, spec: EmbeddingModelSpec) -> Any:
        return self._embedding_model_factory(spec)

    def build_dashscope_embedding_model(self) -> Any:
        return self.build_embedding_model(DASHSCOPE_EMBEDDING_MODEL)

    def build_vector_store_runtime(
        self,
        spec: MilvusVectorStoreSpec,
        embedding_model: Any | None = None,
    ) -> ReportVectorStoreRuntime:
        model = embedding_model if embedding_model is not None else self.build_dashscope_embedding_model()
        return self._vector_store_runtime_factory(spec, model)

    def build_document_vector_store_runtime(self) -> ReportVectorStoreRuntime:
        return self.build_vector_store_runtime(REPORT_MILVUS_VECTOR_STORE)


def build_default_report_client_provider() -> ReportClientProvider:
    return ReportClientProvider()


def _build_chat_model(spec: ChatModelSpec) -> Any:
    from langchain_openai import ChatOpenAI

    return ChatOpenAI(
        model=spec.model,
        temperature=spec.temperature,
        api_key=os.getenv(spec.api_key_env),
        base_url=os.getenv(spec.base_url_env),
        timeout=_env_float(spec.timeout_env, spec.timeout_seconds),
        max_retries=_env_int(spec.max_retries_env, spec.max_retries),
        max_tokens=_env_optional_int(spec.max_tokens_env, spec.max_tokens),
    )


def _env_float(env_name: str | None, default: float) -> float:
    if not env_name:
        return default
    raw_value = os.getenv(env_name)
    if raw_value is None or not raw_value.strip():
        return default
    try:
        value = float(raw_value)
    except ValueError as exc:
        raise ValueError(f"{env_name} must be a float.") from exc
    if value <= 0:
        raise ValueError(f"{env_name} must be greater than 0.")
    return value


def _env_int(env_name: str | None, default: int) -> int:
    if not env_name:
        return default
    raw_value = os.getenv(env_name)
    if raw_value is None or not raw_value.strip():
        return default
    try:
        value = int(raw_value)
    except ValueError as exc:
        raise ValueError(f"{env_name} must be an integer.") from exc
    if value < 0:
        raise ValueError(f"{env_name} must be greater than or equal to 0.")
    return value


def _env_optional_int(env_name: str | None, default: int | None) -> int | None:
    if not env_name:
        return default
    raw_value = os.getenv(env_name)
    if raw_value is None or not raw_value.strip():
        return default
    try:
        value = int(raw_value)
    except ValueError as exc:
        raise ValueError(f"{env_name} must be an integer.") from exc
    if value <= 0:
        raise ValueError(f"{env_name} must be greater than 0.")
    return value


def _build_openai_compatible_client(spec: OpenAICompatibleSpec) -> Any:
    from openai import OpenAI

    base_url = os.getenv(spec.base_url_env) if spec.base_url_env else None
    return OpenAI(api_key=os.getenv(spec.api_key_env), base_url=base_url or spec.base_url)


def _build_embedding_model(spec: EmbeddingModelSpec) -> Any:
    from langchain_community.embeddings import DashScopeEmbeddings

    api_key = os.getenv(spec.api_key_env)
    if not api_key:
        raise ValueError(f"{spec.api_key_env} is required to build embedding model `{spec.model}`.")
    return DashScopeEmbeddings(model=spec.model, dashscope_api_key=api_key)


def _build_vector_store_runtime(spec: MilvusVectorStoreSpec, embedding_model: Any) -> ReportVectorStoreRuntime:
    from langchain_milvus import Milvus
    from langchain_text_splitters import RecursiveCharacterTextSplitter

    return ReportVectorStoreRuntime(
        spec=spec,
        embedding_model=embedding_model,
        milvus_cls=Milvus,
        text_splitter_factory=RecursiveCharacterTextSplitter,
    )
