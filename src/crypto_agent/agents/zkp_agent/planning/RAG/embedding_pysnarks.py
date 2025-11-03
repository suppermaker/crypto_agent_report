import os
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_milvus import Milvus
from langchain_text_splitters import MarkdownHeaderTextSplitter

os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com/'

embeddings = HuggingFaceEmbeddings(
    # model_name="BAAI/bge-code-v1",
    model_name="Qwen/Qwen3-Embedding-0.6B",
    model_kwargs={"device": "cuda"},
    encode_kwargs={"normalize_embeddings": False}
)

# 修改为pysnarks文档路径
md_folder_path = "/home/baichui/ml/ZkpAgent/src/agent/planning/RAG/doc/pysnarks_split"

# 定义如何分割Markdown文档
headers_to_split_on = [
    ("#", "Header1"),
    ("##", "Header2"),
]
markdown_splitter = MarkdownHeaderTextSplitter(
    headers_to_split_on=headers_to_split_on,
    strip_headers=False
)

all_docs = []

for root, _, files in os.walk(md_folder_path):
    for file in files:
        if file.endswith(".md"):
            file_path = os.path.join(root, file)
            print(f"处理文件: {file}")

            with open(file_path, "r", encoding="utf-8") as f:
                markdown_content = f.read()

            docs = markdown_splitter.split_text(markdown_content)

            for doc in docs:
                doc.metadata["source"] = file_path
                doc.metadata["filename"] = file

            all_docs.extend(docs)
            print(f"  生成 {len(docs)} 个文档块")

# 使用新的数据库文件名
URI = "./milvus_pysnarks_0.6b.db"

if all_docs:
    print(f"\n总共生成 {len(all_docs)} 个文档块")
    print("开始创建向量数据库...")
    
    vector_store = Milvus.from_documents(
        documents=all_docs,
        embedding=embeddings,
        collection_name="pysnarks_collection",
        connection_args={"uri": URI},
    )
    
    print(f"✅ 向量数据库创建完成: {URI}")
    print(f"📚 包含文档块数量: {len(all_docs)}")
else:
    print("❌ 没有找到可处理的文档")