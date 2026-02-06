import os
import asyncio
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_milvus import Milvus
from langchain_text_splitters import MarkdownHeaderTextSplitter

# 1. 设置环境变量
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com/'

# --- [核心修改 1] 配置远程 Milvus 连接信息 ---
REMOTE_MILVUS_CONFIG = {
    "uri": "https://milvus.db.cryptollm.net",  # 加上 https 前缀
    "user": "user_crypto_he",  # 你的账号
    "password": "xidianDBA",  # 你的密码
    "db_name": "db_crypto_he",  # 学长分配给你的专属数据库名
    "token": ""  # 如果不需要 token 留空即可
}


async def main_process():
    # --- 模型初始化 ---
    print("正在初始化 Embedding 模型...")
    embeddings = HuggingFaceEmbeddings(
        model_name="Qwen/Qwen3-Embedding-0.6B",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": False}
    )

    # --- 分割策略 ---
    headers_to_split_on = [("#", "Header1"), ("##", "Header2")]
    markdown_splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=headers_to_split_on,
        strip_headers=False
    )

    # --- 路径定义 ---
    current_dir = os.path.dirname(os.path.abspath(__file__))

    # 路径检查逻辑
    path_option_1 = os.path.join(current_dir, "doc", "deepwiki")
    path_option_2 = os.path.join(current_dir, "doc")

    if os.path.exists(path_option_1) and os.path.exists(os.path.join(path_option_1, "HE")):
        base_doc_path = path_option_1
    else:
        base_doc_path = path_option_2

    print(f"定位到文档根路径: {base_doc_path}")

    target_folders = ["HE", "openfhe", "seal", "tenseal", "tfhe"]

    print(f"准备连接远程数据库: {REMOTE_MILVUS_CONFIG['uri']} (DB: {REMOTE_MILVUS_CONFIG['db_name']})")

    # --- 循环处理并上传 ---
    for folder_name in target_folders:
        source_folder_path = os.path.join(base_doc_path, folder_name)

        if not os.path.exists(source_folder_path):
            print(f"⚠️ 跳过: 找不到本地文件夹 {source_folder_path}")
            continue

        print(f"\n🚀 正在处理分类: {folder_name} ...")

        # 读取与切分
        all_docs = []
        for root, _, files in os.walk(source_folder_path):
            for file in files:
                if file.endswith(".md"):
                    file_path = os.path.join(root, file)
                    try:
                        with open(file_path, "r", encoding="utf-8") as f:
                            content = f.read()
                        docs = markdown_splitter.split_text(content)
                        for doc in docs:
                            doc.metadata["source_file"] = file
                            doc.metadata["library"] = folder_name
                        all_docs.extend(docs)
                    except Exception as e:
                        print(f"  ❌ 读取错误 {file}: {e}")

        if not all_docs:
            print(f"  - {folder_name} 无内容，跳过。")
            continue

        # [核心修改 2] 连接到远程 Milvus 并存入数据
        try:
            print(f"  - 正在上传 {len(all_docs)} 条数据到远程 Collection: [{folder_name}]")

            # 注意：Langchain 会自动处理连接
            vector_store = Milvus.from_documents(
                documents=all_docs,
                embedding=embeddings,
                collection_name=folder_name,  # 集合名依然对应文件夹名 (如 'seal')
                connection_args=REMOTE_MILVUS_CONFIG,  # 传入远程配置
                drop_old=True  # ⚠️注意：这会清空远程该集合的旧数据，确保是最新的
            )
            print(f"  ✅ 上传成功: {folder_name}")

        except Exception as e:
            print(f"  ❌ 上传远程数据库失败: {e}")
            # 常见错误提示：可能是网络不通，或者账号密码/数据库名错误

    print("\n🎉 所有数据已同步至远程 Milvus 服务器！")


if __name__ == "__main__":
    asyncio.run(main_process())