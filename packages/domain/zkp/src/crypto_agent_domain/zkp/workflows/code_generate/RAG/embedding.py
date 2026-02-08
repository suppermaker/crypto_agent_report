"""ZKP RAG Embedding 脚本。

将 ZKP 相关文档（Markdown）嵌入到 Milvus 向量数据库中。

使用方法:
    cd packages/domain/zkp/src/crypto_agent_domain/zkp/workflows/code_generate/RAG
    python embedding.py
"""
import os

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_milvus import Milvus
from langchain_text_splitters import MarkdownHeaderTextSplitter

os.environ["HF_ENDPOINT"] = "https://hf-mirror.com/"

# Embedding 配置
embeddings = HuggingFaceEmbeddings(
    model_name="Qwen/Qwen3-Embedding-0.6B",
    model_kwargs={"device": os.environ.get("EMBEDDING_DEVICE", "cpu")},
    encode_kwargs={"normalize_embeddings": False},
)

# ZKP 文档目录（需要准备 Arkworks/circom/halo2 等文档）
MD_FOLDER_PATH = "doc/deepwiki"

# Milvus 数据库路径
URI = "./milvus_zkp_0.6b.db"
COLLECTION_NAME = "zkp_markdown_collection"

# Markdown 分割配置
headers_to_split_on = [
    ("#", "Header1"),
    ("##", "Header2"),
    ("###", "Header3"),
]
markdown_splitter = MarkdownHeaderTextSplitter(
    headers_to_split_on=headers_to_split_on,
    strip_headers=False,
)


def embed_documents():
    """嵌入所有 Markdown 文档到 Milvus。"""
    all_docs = []

    if not os.path.exists(MD_FOLDER_PATH):
        print(f"警告: 文档目录 {MD_FOLDER_PATH} 不存在")
        print("请先准备 ZKP 相关文档（Arkworks, circom, halo2 等）")
        return

    for root, _, files in os.walk(MD_FOLDER_PATH):
        for file in files:
            if file.endswith(".md"):
                file_path = os.path.join(root, file)

                with open(file_path, "r", encoding="utf-8") as f:
                    markdown_content = f.read()

                docs = markdown_splitter.split_text(markdown_content)

                for doc in docs:
                    doc.metadata["source"] = file_path
                    # 添加 ZKP 特定元数据
                    if "arkworks" in file_path.lower():
                        doc.metadata["library"] = "arkworks"
                    elif "circom" in file_path.lower():
                        doc.metadata["library"] = "circom"
                    elif "halo2" in file_path.lower():
                        doc.metadata["library"] = "halo2"
                    elif "gnark" in file_path.lower():
                        doc.metadata["library"] = "gnark"
                    else:
                        doc.metadata["library"] = "general"

                all_docs.extend(docs)

    if all_docs:
        vector_store = Milvus.from_documents(
            documents=all_docs,
            embedding=embeddings,
            collection_name=COLLECTION_NAME,
            connection_args={"uri": URI},
        )
        print(f"成功将 {len(all_docs)} 个文档块存入 Milvus ({URI})")
    else:
        print("未找到任何 Markdown 文件")


if __name__ == "__main__":
    embed_documents()
