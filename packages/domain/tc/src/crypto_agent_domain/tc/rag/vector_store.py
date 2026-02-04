import os
from pathlib import Path
from typing import List

from crypto_agent_infra.storage.vector.base import VectorSearchResult

COLLECTION_NAME = os.environ.get("TC_COLLECTION")

_TC_ROOT = Path(__file__).resolve().parents[1]
_PACKAGE_LOCAL_URI = _TC_ROOT / "searching" / "RAG" / "milvus_0.6b.db"


def _find_repo_root(start: Path) -> Path:
    for parent in (start, *start.parents):
        if (parent / "pyproject.toml").exists():
            return parent
    return start.parents[-1]


_REPO_ROOT = _find_repo_root(_TC_ROOT)
_PIPELINE_LOCAL_URI = _REPO_ROOT / "scripts" / "data_pipelines" / "tc" / "milvus_0.6b.db"

_VECTOR_STORE = None
_VECTOR_STORE_ERROR: Exception | None = None
_EMBEDDING = None
_EMBEDDING_ERROR: Exception | None = None


def _get_store_mode() -> str:
    explicit = os.environ.get("TC_VECTOR_STORE_MODE")
    if explicit:
        return explicit.strip().lower()

    uri = os.environ.get("MILVUS_URI")
    if uri and not _looks_like_db_path(uri):
        return "server"
    return "local"


def _get_db_config():
    db_name = os.environ.get("TC_MILVUS_DB") or os.environ.get("MILVUS_DB") or "db_crypto_tc"
    user = os.environ.get("TC_MILVUS_USER") or os.environ.get("MILVUS_USER") or "user_crypto_tc"
    pwd = os.environ.get("TC_MILVUS_PWD") or os.environ.get("MILVUS_PWD") or "xidianDBA"
    return db_name, user, pwd


def _normalize_server_uri(uri: str) -> str:
    if "://" not in uri:
        return f"http://{uri}"
    return uri


def _looks_like_db_path(value: str) -> bool:
    if "://" in value:
        return False
    path = Path(value).expanduser()
    return path.suffix == ".db" or path.exists()


def _start_milvus_lite(db_path: Path, address: str) -> str:
    from milvus_lite.server_manager import server_manager_instance

    db_path = db_path.expanduser().resolve()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    uri = server_manager_instance.start_and_get_uri(str(db_path), address)
    if uri is None:
        raise RuntimeError(f"Failed to start milvus-lite for {db_path}")
    return f"http://{address}"


def _init_server_vector_store():
    uri = os.environ.get("MILVUS_URI")
    if uri:
        uri = _normalize_server_uri(uri)
    else:
        host = os.environ.get("MILVUS_HOST", "127.0.0.1")
        port = os.environ.get("MILVUS_PORT", "19530")
        uri = f"http://{host}:{port}"

    db_name, user, pwd = _get_db_config()

    from crypto_agent_infra.storage.vector.milvus_store import MilvusVectorStore

    return MilvusVectorStore(uri=uri, db_name=db_name, user=user, pwd=pwd)


def _init_local_vector_store():
    uri = os.environ.get("TC_MILVUS_LOCAL_URI") or os.environ.get("MILVUS_URI")
    if not uri:
        if _PIPELINE_LOCAL_URI.exists():
            uri = str(_PIPELINE_LOCAL_URI)
        else:
            uri = str(_PACKAGE_LOCAL_URI)

    if _looks_like_db_path(uri):
        address = os.environ.get("TC_MILVUS_LITE_ADDRESS", "127.0.0.1:19530")
        uri = _start_milvus_lite(Path(uri), address)
    else:
        uri = _normalize_server_uri(uri)
    db_name, user, pwd = _get_db_config()

    from crypto_agent_infra.storage.vector.milvus_store import MilvusVectorStore

    return MilvusVectorStore(uri=uri, db_name=db_name, user=user, pwd=pwd)


def get_vector_store():
    global _VECTOR_STORE, _VECTOR_STORE_ERROR
    if _VECTOR_STORE is not None:
        return _VECTOR_STORE
    if _VECTOR_STORE_ERROR is not None:
        return None

    try:
        mode = _get_store_mode()
        if mode == "server":
            _VECTOR_STORE = _init_server_vector_store()
        else:
            _VECTOR_STORE = _init_local_vector_store()
        return _VECTOR_STORE
    except Exception as exc:
        _VECTOR_STORE_ERROR = exc
        print(f"Vector store init failed: {exc}")
        return None


def _get_embedding():
    global _EMBEDDING, _EMBEDDING_ERROR
    if _EMBEDDING is not None:
        return _EMBEDDING
    if _EMBEDDING_ERROR is not None:
        return None
    try:
        from crypto_agent_infra.llm.embedding.qwen import qwen_text_embedding_v4

        _EMBEDDING = qwen_text_embedding_v4
    except Exception as exc:
        _EMBEDDING_ERROR = exc
        print(f"Embedding unavailable: {exc}")
    return _EMBEDDING


def embed_query(text: str) -> List[float]:
    embedding = _get_embedding()
    if embedding is None:
        return []
    vectors = embedding([text]) or []
    return vectors[0] if vectors else []


def search_vectors(query: str, limit: int = 20, output_fields: List[str] | None = None):
    if not COLLECTION_NAME:
        return []

    vector_store = get_vector_store()
    if vector_store is None:
        return []

    if not vector_store.collection_exists(COLLECTION_NAME):
        return []
    try:
        vector = embed_query(query)
    except Exception:
        return []
    if not vector:
        return []
    results = vector_store.search(
        COLLECTION_NAME,
        [vector],
        limit=limit,
        output_fields=output_fields or ["content", "source", "header1", "header2"],
    )
    return results[0] if results else []
