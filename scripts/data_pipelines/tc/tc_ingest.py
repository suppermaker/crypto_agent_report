import os
import re
from pathlib import Path
from typing import Any, Dict, List, Tuple

from crypto_agent_infra.storage.vector.base import CollectionConfig, VectorIndexType
from crypto_agent_infra.storage.vector.milvus_store import MilvusVectorStore
from crypto_agent_infra.llm.embedding.qwen import qwen_text_embedding_v4


# 调试可以先用本地的milvus-lite数据库，正式上线部署前完成数据入库，换成部署的milvus数据库uri
# MILVUS_URI = os.getenv("MILVUS_URI", "https://milvus.db.cryptollm.net")
MILVUS_URI = os.getenv(
    "MILVUS_URI",
    str((Path(__file__).resolve().parent / "milvus_0.6b.db").resolve()),
)
# 与入库时的collection名称保持一致
COLLECTION_NAME = os.getenv(
    "TC_COLLECTION",
    os.getenv("OE_AGENT_COLLECTION", "oe_agent_docs"),
)
# Qwen embedding 单条输入长度限制（保守值，避免超 8192）
MAX_EMBED_CHARS = int(os.getenv("MAX_EMBED_CHARS", "8000"))

_LOCAL_LITE_PATH: Path | None = None


def _resolve_doc_dir() -> Path:
    script_dir = Path(__file__).resolve().parent
    doc_path = script_dir / "docs" / "tcwiki"
    if doc_path.exists():
        return doc_path
    raise FileNotFoundError("未找到脚本同级 docs/tcwiki 目录，请确认 docs/tcwiki 文件夹存在。")


_HEADER_RE = re.compile(r"^(#{1,6})\s+(.*)$")


def split_markdown_by_headers(md: str) -> List[Dict[str, Any]]:
    """
    将 markdown 按 header 切成块，并为每块附带 Header1/Header2。
    - Header1：最近的 '# '
    - Header2：最近的 '## '
    - strip_headers=False：header 行保留在 chunk 文本中（与你原来一致）
    """
    lines = md.splitlines()
    chunks: List[Tuple[List[str], Dict[str, str]]] = []

    current_lines: List[str] = []
    current_meta: Dict[str, str] = {"Header1": "", "Header2": ""}

    def flush():
        nonlocal current_lines
        text = "\n".join(current_lines).strip()
        if text:
            chunks.append((current_lines, dict(current_meta)))
        current_lines = []

    for line in lines:
        m = _HEADER_RE.match(line)
        if m:
            level = len(m.group(1))
            title = m.group(2).strip()

            # 新 header：先把之前的块 flush
            flush()

            # 更新 header 层级（只维护 H1/H2）
            if level == 1:
                current_meta["Header1"] = title
                current_meta["Header2"] = ""
            elif level == 2:
                current_meta["Header2"] = title

            # 保留 header 行（strip_headers=False）
            current_lines.append(line)
        else:
            current_lines.append(line)

    flush()

    out: List[Dict[str, Any]] = []
    for lines_part, meta in chunks:
        out.append({"text": "\n".join(lines_part).strip(), "metadata": meta})
    return out


def _split_text_by_length(text: str, max_chars: int) -> List[str]:
    if len(text) <= max_chars:
        return [text]

    parts: List[str] = []
    paragraphs = [p for p in text.split("\n\n") if p.strip()]
    buffer: List[str] = []
    buffer_len = 0

    def flush():
        nonlocal buffer, buffer_len
        if buffer:
            parts.append("\n\n".join(buffer).strip())
            buffer = []
            buffer_len = 0

    for para in paragraphs:
        if len(para) > max_chars:
            flush()
            for i in range(0, len(para), max_chars):
                parts.append(para[i: i + max_chars])
            continue

        if buffer_len + len(para) + (2 if buffer else 0) > max_chars:
            flush()
        buffer.append(para)
        buffer_len += len(para) + (2 if buffer_len else 0)

    flush()
    return [p for p in parts if p.strip()]


def _load_markdown_docs(doc_root: Path) -> List[Dict]:
    docs: List[Dict] = []
    md_files = list(doc_root.rglob("*.md"))

    for file_path in md_files:
        with file_path.open("r", encoding="utf-8") as f:
            markdown_content = f.read()

        chunks = split_markdown_by_headers(markdown_content)
        for chunk in chunks:
            metadata = chunk.get("metadata") or {}
            metadata["source"] = str(file_path)
            metadata["file_name"] = file_path.name
            metadata["Header1"] = str(metadata.get("Header1") or "")
            metadata["Header2"] = str(metadata.get("Header2") or "")
            text = (chunk.get("text") or "").strip()
            if not text:
                continue

            for sub_text in _split_text_by_length(text, MAX_EMBED_CHARS):
                docs.append(
                    {
                        "text": sub_text,
                        "metadata": metadata,
                    }
                )
    return docs


def _build_insert_payload(
    docs: List[Dict],
    embeddings: List[List[float]],
    offset: int,
) -> List[Dict]:
    data = []
    for i, (doc, vector) in enumerate(zip(docs, embeddings)):
        metadata = doc["metadata"] or {}
        data.append(
            {
                "vector": vector,
                "text": doc["text"],
                "source": metadata.get("source", ""),
                "file_name": metadata.get("file_name", ""),
                "Header1": metadata.get("Header1", ""),
                "Header2": metadata.get("Header2", ""),
                "chunk_id": offset + i,
            }
        )
    return data


def _looks_like_db_path(value: str) -> bool:
    if "://" in value:
        return False
    path = Path(value).expanduser()
    return path.suffix == ".db" or path.exists()


def _start_milvus_lite(db_path: Path, address: str) -> str:
    global _LOCAL_LITE_PATH

    from milvus_lite.server_manager import server_manager_instance

    db_path = db_path.expanduser().resolve()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    uri = server_manager_instance.start_and_get_uri(str(db_path), address)
    if uri is None:
        raise RuntimeError(f"Failed to start milvus-lite for {db_path}")
    _LOCAL_LITE_PATH = db_path
    return f"http://{address}"


def _resolve_milvus_uri() -> str:
    uri = MILVUS_URI
    if _looks_like_db_path(uri):
        address = os.getenv("TC_MILVUS_LITE_ADDRESS", "127.0.0.1:19530")
        return _start_milvus_lite(Path(uri), address)
    if "://" not in uri:
        return f"http://{uri}"
    return uri


def _release_milvus_lite() -> None:
    if os.getenv("TC_MILVUS_LITE_KEEP") == "1":
        return
    if _LOCAL_LITE_PATH is None:
        return
    from milvus_lite.server_manager import server_manager_instance

    server_manager_instance.release_server(str(_LOCAL_LITE_PATH))


def main() -> None:
    doc_root = _resolve_doc_dir()
    docs = _load_markdown_docs(doc_root)
    if not docs:
        print("未找到任何 Markdown 文档")
        return

    local_mode = _looks_like_db_path(MILVUS_URI)
    milvus_uri = _resolve_milvus_uri()
    vector_store = MilvusVectorStore(
        uri=milvus_uri,
        db_name=os.getenv("TC_MILVUS_DB", "default"),
        user=os.getenv("TC_MILVUS_USER", ""),
        pwd=os.getenv("TC_MILVUS_PWD", ""),
    )

    batch_size = 8
    total_docs = len(docs)
    print(f"文档块总数: {total_docs}")

    first_batch_docs = docs[:batch_size]
    first_embeddings = qwen_text_embedding_v4(
        [d["text"] for d in first_batch_docs])
    if not first_embeddings:
        raise RuntimeError("Embedding 返回为空，请检查 QWEN_API_KEY 或网络。")

    dimension = len(first_embeddings[0])

    config = CollectionConfig(
        name=COLLECTION_NAME,
        dimension=dimension,
        index_type=(
            VectorIndexType.FLAT.value
            if local_mode
            else VectorIndexType.HNSW.value
        ),
    )
    vector_store.create_collection(config)

    payload = _build_insert_payload(first_batch_docs, first_embeddings, 0)
    vector_store.insert(COLLECTION_NAME, payload)
    inserted = len(payload)
    print(f"已写入 {inserted}/{total_docs} 个文档块")

    for start in range(batch_size, total_docs, batch_size):
        batch_docs = docs[start: start + batch_size]
        batch_embeddings = qwen_text_embedding_v4(
            [d["text"] for d in batch_docs])
        if not batch_embeddings:
            raise RuntimeError(
                f"Embedding 返回为空（start={start}），请检查 QWEN_API_KEY 或网络。")

        payload = _build_insert_payload(batch_docs, batch_embeddings, start)
        vector_store.insert(COLLECTION_NAME, payload)
        inserted += len(payload)
        print(f"已写入 {inserted}/{total_docs} 个文档块")

    stats = vector_store.get_collection_stats(COLLECTION_NAME)
    print(f"入库完成，行数: {stats.get('row_count')}")


if __name__ == "__main__":
    try:
        main()
    finally:
        _release_milvus_lite()
