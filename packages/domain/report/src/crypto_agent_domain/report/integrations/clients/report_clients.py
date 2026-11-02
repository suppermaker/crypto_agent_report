from __future__ import annotations

import asyncio
import hashlib
import json
import math
import os
import shutil
import threading
import time
import uuid
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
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
    json_object: bool = False


@dataclass(frozen=True)
class OpenAICompatibleSpec:
    """OpenAI-compatible client wiring sourced from environment variables."""

    api_key_env: str
    base_url: str
    base_url_env: str | None = None
    timeout_seconds: float = 60.0
    timeout_env: str = "REPORT_OPENAI_CLIENT_TIMEOUT_SECONDS"
    max_retries: int = 1
    max_retries_env: str = "REPORT_OPENAI_CLIENT_MAX_RETRIES"


@dataclass(frozen=True)
class EmbeddingModelSpec:
    """Embedding model wiring sourced from environment variables."""

    model: str
    api_key_env: str = "DASHSCOPE_API_KEY"
    timeout_seconds: float = 60.0
    timeout_env: str = "REPORT_EMBEDDING_TIMEOUT_SECONDS"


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
    model="qwen3.7-max",
    temperature=0,
    timeout_seconds=300.0,
    max_retries=1,
    max_tokens=8192,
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
    json_object=True,
)
DASHSCOPE_OPENAI_CLIENT = OpenAICompatibleSpec(
    api_key_env="DASHSCOPE_API_KEY",
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    base_url_env="DASHSCOPE_BASE_URL",
)
DASHSCOPE_EMBEDDING_MODEL = EmbeddingModelSpec(model="text-embedding-v3")
REPORT_MILVUS_VECTOR_STORE = MilvusVectorStoreSpec()
REPORT_MEMORY_MILVUS_VECTOR_STORE = MilvusVectorStoreSpec(
    collection_name="report_memory",
    schema_version="report-memory-v1",
)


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


class LegacyMaterialIndexError(RuntimeError):
    """Raised when a pre-v2 vector index must be rebuilt before retrieval."""


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _segment_manifest_matches(
    manifest: object,
    expected: dict[str, Any],
    database_path: Path,
) -> bool:
    if not isinstance(manifest, dict) or not database_path.is_file():
        return False
    if any(manifest.get(key) != value for key, value in expected.items()):
        return False
    database_sha256 = manifest.get("database_sha256")
    return isinstance(database_sha256, str) and database_sha256 == _file_sha256(database_path)


class ReportHttpClient:
    """Async boundary for report workflow HTTP calls.

    The implementation intentionally preserves the existing synchronous
    requests client semantics and moves thread offloading into one reusable
    runtime component.
    """

    def __init__(self, request_func: HttpRequestFunc | None = None) -> None:
        self._request_func = request_func or requests.request

    def request_sync(self, method: str, url: str, **kwargs: Any) -> Any:
        kwargs.setdefault("timeout", 60)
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
        self._query_embeddings: dict[str, list[float]] = {}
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

    def index_segments(self, uri: str, segments: list[dict[str, Any]]) -> str:
        if not segments:
            raise ValueError("at least one text segment is required")
        raw_texts = [str(item["text"]) for item in segments]
        texts = [str(item.get("retrieval_text") or item["text"]) for item in segments]
        if any(not text.strip() for text in texts) or any(not text.strip() for text in raw_texts):
            raise ValueError("text segment content must not be empty")
        metadatas = [
            {
                "segment_id": str(item["segment_id"]),
                "source_id": str(item["source_id"]),
                "source_name": str(item["source_name"]),
                "char_start": int(item["char_start"]),
                "char_end": int(item["char_end"]),
                "token_count": int(item["token_count"]),
                "evidence_text": str(item["text"]),
                "chapter_path": " > ".join(str(part) for part in (item.get("chapter_path") or [])),
                "section_title": str(item.get("section_title") or ""),
                "segment_kind": str(item.get("segment_kind") or "window"),
            }
            for item in segments
        ]
        target = f"{uri}.db"
        manifest_path = Path(f"{target}.manifest.json")
        expected_manifest = {
            "segment_ids": sorted(metadata["segment_id"] for metadata in metadatas),
            "segments": sorted(
                ({"metadata": metadata, "text": raw_text, "retrieval_text": retrieval_text} for metadata, raw_text, retrieval_text in zip(metadatas, raw_texts, texts, strict=True)),
                key=lambda item: item["metadata"]["segment_id"],
            ),
            "index_fingerprint": hashlib.sha256(
                json.dumps(
                    sorted(
                        ({"metadata": metadata, "text": raw_text, "retrieval_text": retrieval_text}
                        for metadata, raw_text, retrieval_text in zip(metadatas, raw_texts, texts, strict=True)
                        ),
                        key=lambda item: item["metadata"]["segment_id"],
                    ),
                    ensure_ascii=False,
                    sort_keys=True,
                    separators=(",", ":"),
                ).encode("utf-8")
            ).hexdigest(),
            "manifest_version": "report-segments/v2",
            "collection_name": self.spec.collection_name,
            "metric_type": self.spec.metric_type,
            "schema_version": self.spec.schema_version,
        }
        lock_path = Path(f"{target}.lock")
        with _exclusive_file_lock(lock_path):
            if manifest_path.is_file():
                try:
                    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                except (OSError, json.JSONDecodeError):
                    manifest = None
                if _segment_manifest_matches(manifest, expected_manifest, Path(target)):
                    return target
                # A prior process may have stopped between the database and
                # manifest replacements. Rebuild from immutable input while leaving
                # the last committed pair intact until both replacements are ready.
            staging_dir = Path(target).parent / f".material-index-{uuid.uuid4().hex}"
            staging_dir.mkdir(parents=True)
            staging_target = str(staging_dir / Path(target).name)
            temporary_manifest = Path(f"{manifest_path}.tmp-{uuid.uuid4().hex}")
            try:
                self._milvus_cls.from_texts(
                    texts=texts,
                    metadatas=metadatas,
                    embedding=self.embedding_model,
                    connection_args={"uri": staging_target},
                    collection_name=self.spec.collection_name,
                    index_params=self._index_params(),
                    search_params=self._search_params(),
                    drop_old=True,
                )
                if not os.path.isfile(staging_target):
                    raise RuntimeError("material index builder did not create the staging database")
                committed_manifest = {
                    **expected_manifest,
                    "database_sha256": _file_sha256(Path(staging_target)),
                }
                temporary_manifest.write_text(
                    json.dumps(committed_manifest, ensure_ascii=False, sort_keys=True, separators=(",", ":")),
                    encoding="utf-8",
                )
                os.replace(staging_target, target)
                os.replace(temporary_manifest, manifest_path)
                with self._vector_store_lock:
                    self._vector_stores.pop(target, None)
            finally:
                for unfinished in (Path(staging_target), temporary_manifest):
                    if unfinished.exists():
                        unfinished.unlink()
                shutil.rmtree(staging_dir, ignore_errors=True)
        return target

    def query(self, uri: str, query: str, k: int = 3) -> Any:
        return self.query_by_vector(uri, self.embed_query(query), k)

    def validate_segment_index(self, uri: str) -> None:
        manifest_path = Path(f"{uri}.manifest.json")
        if not manifest_path.is_file():
            raise LegacyMaterialIndexError(
                "material vector index predates text-extraction/v2 metadata; re-ingest the materials"
            )
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise LegacyMaterialIndexError(
                "material vector index manifest is invalid; re-ingest the materials"
            ) from exc
        if (
            manifest.get("manifest_version") != "report-segments/v2"
            or not isinstance(manifest.get("segment_ids"), list)
            or not isinstance(manifest.get("segments"), list)
            or any(not isinstance(item, dict) or not isinstance(item.get("text"), str) or not isinstance(item.get("retrieval_text"), str) for item in manifest.get("segments", []))
            or not manifest.get("index_fingerprint")
            or not manifest.get("database_sha256")
            or not Path(uri).is_file()
            or manifest["database_sha256"] != _file_sha256(Path(uri))
        ):
            raise LegacyMaterialIndexError(
                "material vector index database and manifest are inconsistent; re-ingest the materials"
            )

    def embed_query(self, query: str) -> list[float]:
        return list(self.embedding_model.embed_query(query))

    def embed_queries(self, queries: list[str]) -> list[list[float]]:
        if not queries or any(not query.strip() for query in queries):
            raise ValueError("embedding queries must be non-empty")
        with self._vector_store_lock:
            missing = [query for query in dict.fromkeys(queries) if query not in self._query_embeddings]
        if missing:
            embed_queries = getattr(self.embedding_model, "embed_queries", None)
            vectors = (
                embed_queries(missing)
                if callable(embed_queries)
                else [self.embedding_model.embed_query(query) for query in missing]
            )
            if len(vectors) != len(missing):
                raise RuntimeError("embedding model returned an unexpected vector count")
            with self._vector_store_lock:
                for query, vector in zip(missing, vectors, strict=True):
                    self._query_embeddings[query] = list(vector)
        with self._vector_store_lock:
            return [list(self._query_embeddings[query]) for query in queries]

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

    def build_memory_vector_store_runtime(self) -> ReportVectorStoreRuntime:
        return self.build_vector_store_runtime(REPORT_MEMORY_MILVUS_VECTOR_STORE)


def build_default_report_client_provider() -> ReportClientProvider:
    return ReportClientProvider()


def _build_chat_model(spec: ChatModelSpec) -> Any:
    from langchain_openai import ChatOpenAI

    # DashScope JSON Object mode constrains the wire response to one JSON object.
    # Field-level correctness remains enforced by the caller's Pydantic/domain schema.
    model_kwargs: dict[str, Any] = {}
    if spec.json_object:
        model_kwargs["response_format"] = {"type": "json_object"}
    max_tokens = _env_optional_int(spec.max_tokens_env, spec.max_tokens)
    return ChatOpenAI(
        model=spec.model,
        temperature=spec.temperature,
        api_key=os.getenv(spec.api_key_env),
        base_url=os.getenv(spec.base_url_env) or DASHSCOPE_OPENAI_CLIENT.base_url,
        timeout=_env_float(spec.timeout_env, spec.timeout_seconds),
        max_retries=_env_int(spec.max_retries_env, spec.max_retries),
        max_tokens=max_tokens,
        extra_body={"enable_thinking": False},
        model_kwargs=model_kwargs,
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
    if not math.isfinite(value) or value <= 0:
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
    return OpenAI(
        api_key=os.getenv(spec.api_key_env),
        base_url=base_url or spec.base_url,
        timeout=_env_float(spec.timeout_env, spec.timeout_seconds),
        max_retries=_env_int(spec.max_retries_env, spec.max_retries),
    )


def _build_embedding_model(spec: EmbeddingModelSpec) -> Any:
    api_key = os.getenv(spec.api_key_env)
    if not api_key:
        raise ValueError(f"{spec.api_key_env} is required to build embedding model `{spec.model}`.")
    return DashScopeEmbeddingClient(
        model=spec.model,
        api_key=api_key,
        timeout_seconds=_env_float(spec.timeout_env, spec.timeout_seconds),
    )


class DashScopeEmbeddingClient:
    """Small DashScope adapter with explicit query/document roles and request timeout."""

    def __init__(self, *, model: str, api_key: str, timeout_seconds: float) -> None:
        import dashscope

        self.model = model
        self.api_key = api_key
        self.timeout_seconds = timeout_seconds
        self.client = dashscope.TextEmbedding

    def embed_query(self, text: str) -> list[float]:
        return self._embed([text], text_type="query")[0]

    def embed_queries(self, texts: list[str]) -> list[list[float]]:
        vectors: list[list[float]] = []
        for offset in range(0, len(texts), 10):
            vectors.extend(self._embed(texts[offset : offset + 10], text_type="query"))
        return vectors

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        vectors: list[list[float]] = []
        for offset in range(0, len(texts), 10):
            vectors.extend(self._embed(texts[offset : offset + 10], text_type="document"))
        return vectors

    def _embed(self, texts: list[str], *, text_type: str) -> list[list[float]]:
        if not texts or any(not str(text).strip() for text in texts):
            raise ValueError("embedding input must contain non-empty text")
        response = None
        for attempt in range(1, 4):
            try:
                response = self.client.call(
                    model=self.model,
                    input=texts,
                    text_type=text_type,
                    api_key=self.api_key,
                    request_timeout=self.timeout_seconds,
                )
            except (TimeoutError, ConnectionError, requests.RequestException):
                if attempt == 3:
                    raise
            else:
                if response.status_code == 200:
                    break
                if response.status_code < 500 and response.status_code not in {408, 429}:
                    raise RuntimeError(
                        f"DashScope embedding failed: status={response.status_code} "
                        f"code={response.code} message={response.message}"
                    )
                if attempt == 3:
                    raise RuntimeError(
                        f"DashScope embedding failed after retries: status={response.status_code} "
                        f"code={response.code} message={response.message}"
                    )
            time.sleep(0.5 * (2 ** (attempt - 1)))
        if response is None or response.status_code != 200:
            raise RuntimeError("DashScope embedding request did not return a successful response")
        embeddings = response.output.get("embeddings", [])
        if len(embeddings) != len(texts):
            raise RuntimeError("DashScope embedding returned an unexpected vector count")
        return [list(item["embedding"]) for item in embeddings]


@contextmanager
def _exclusive_file_lock(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+") as handle:
        if os.name == "nt":
            import msvcrt

            handle.seek(0)
            if handle.read(1) == "":
                handle.write("0")
                handle.flush()
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_LOCK, 1)
            try:
                yield
            finally:
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl

            fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def _build_vector_store_runtime(spec: MilvusVectorStoreSpec, embedding_model: Any) -> ReportVectorStoreRuntime:
    from langchain_milvus import Milvus
    from langchain_text_splitters import RecursiveCharacterTextSplitter

    return ReportVectorStoreRuntime(
        spec=spec,
        embedding_model=embedding_model,
        milvus_cls=Milvus,
        text_splitter_factory=RecursiveCharacterTextSplitter,
    )
