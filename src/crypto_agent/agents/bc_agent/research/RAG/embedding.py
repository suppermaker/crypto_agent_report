import os

from langchain_milvus import Milvus
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter

from crypto_agent.models.embedding.qwen3_embedding_0___6b import model as embeddings

md_folder_path = "src/crypto_agent/agents/bc_agent/research/RAG/doc"

# 定义如何分割Markdown文档
headers_to_split_on = [
    ("#", "Header1"),
    ("##", "Header2"),
]
markdown_splitter = MarkdownHeaderTextSplitter(
    headers_to_split_on=headers_to_split_on, strip_headers=False
)
chunk_splitter = RecursiveCharacterTextSplitter(
    chunk_size=int(os.getenv("EMBED_CHUNK_SIZE", "1200")),
    chunk_overlap=int(os.getenv("EMBED_CHUNK_OVERLAP", "200")),
)

URI = "src/crypto_agent/agents/bc_agent/research/RAG/milvus_0.6b.db"

vector_store = Milvus(
    embedding_function=embeddings,
    collection_name="markdown_collection",
    connection_args={"uri": URI},
)

batch_size = int(os.getenv("EMBED_BATCH_SIZE", "4"))
doc_batch = []
doc_chunks = 0
markdown_files = 0

for root, _, files in os.walk(md_folder_path):
    for file in files:
        if not file.endswith(".md"):
            continue

        markdown_files += 1
        file_path = os.path.join(root, file)
        print("Processing file:", file_path)

        with open(file_path, "r", encoding="utf-8") as f:
            markdown_content = f.read()

        docs = markdown_splitter.split_text(markdown_content)
        for doc in docs:
            doc.metadata["source"] = file_path
            if "Header1" not in doc.metadata:
                doc.metadata["Header1"] = ""
            if "Header2" not in doc.metadata:
                doc.metadata["Header2"] = ""

        for chunk in chunk_splitter.split_documents(docs):
            doc_batch.append(chunk)
            if len(doc_batch) >= batch_size:
                vector_store.add_documents(doc_batch)
                doc_chunks += len(doc_batch)
                print(f"已存入 {doc_chunks} 个文档块")
                doc_batch.clear()

if doc_batch:
    vector_store.add_documents(doc_batch)
    doc_chunks += len(doc_batch)
    print(f"已存入 {doc_chunks} 个文档块")

if doc_chunks:
    print(f"成功将 {doc_chunks} 个文档块从 {markdown_files} 个文件存入Milvus")
else:
    print("未找到任何Markdown文件")
