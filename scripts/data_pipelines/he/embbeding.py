import os
import asyncio

# 1. 设置环境变量（必须在导入 langchain/milvus 之前）
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com/'

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_milvus import Milvus
from langchain_text_splitters import MarkdownHeaderTextSplitter


# 定义核心处理逻辑的异步包装函数
# 注意：虽然内部大部分是同步代码，但包裹在 async 函数中并由 asyncio.run 运行
# 可以确保 pymilvus 能够检测到正在运行的事件循环，从而通过初始化检查。
async def main_process():
    # --- 模型初始化 ---
    print("正在初始化 Embedding 模型...")
    embeddings = HuggingFaceEmbeddings(
        model_name="Qwen/Qwen3-Embedding-0.6B",
        model_kwargs={"device": "cpu"},  # 如果显卡已配置好，可改为 "cuda"
        encode_kwargs={"normalize_embeddings": False}
    )

    # --- 分割策略 ---
    headers_to_split_on = [
        ("#", "Header1"),
        ("##", "Header2"),
    ]
    markdown_splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=headers_to_split_on,
        strip_headers=False
    )

    # --- 路径定义 ---
    current_dir = os.path.dirname(os.path.abspath(__file__))
    base_doc_path = os.path.join(current_dir, "doc", "deepwiki")
    target_folders = ["HE", "openfhe", "seal", "tenseal", "tfhe"]

    print(f"开始处理，基础文档路径: {base_doc_path}")

    # --- 循环处理文件夹 ---
    for folder_name in target_folders:
        source_folder_path = os.path.join(base_doc_path, folder_name)
        output_dir_path = os.path.join(current_dir, folder_name)

        # 检查源文件夹
        if not os.path.exists(source_folder_path):
            print(f"警告: 源文件夹不存在，跳过: {source_folder_path}")
            continue

        print(f"\n正在处理分类: {folder_name} ...")

        # 读取并分割文档
        all_docs = []
        file_count = 0

        for root, _, files in os.walk(source_folder_path):
            for file in files:
                if file.endswith(".md"):
                    file_path = os.path.join(root, file)
                    file_count += 1

                    try:
                        with open(file_path, "r", encoding="utf-8") as f:
                            markdown_content = f.read()

                        docs = markdown_splitter.split_text(markdown_content)
                        for doc in docs:
                            doc.metadata["source"] = file_path
                            doc.metadata["category"] = folder_name
                        all_docs.extend(docs)
                    except Exception as read_err:
                        print(f"  - 读取文件出错 {file}: {read_err}")

        if not all_docs:
            print(f"  - 在 {folder_name} 中未找到任何 Markdown 内容，跳过。")
            continue

        # 创建输出目录
        if not os.path.exists(output_dir_path):
            os.makedirs(output_dir_path)
            print(f"  - 创建目录: {output_dir_path}")

        # 生成 Milvus 数据库
        db_uri = os.path.join(output_dir_path, "milvus_0.6b.db")

        try:
            # 这里的 from_documents 是同步阻塞调用，会暂时阻塞事件循环
            # 但因为循环已由 asyncio.run 启动，pymilvus 的检查可以顺利通过
            vector_store = Milvus.from_documents(
                documents=all_docs,
                embedding=embeddings,
                collection_name="markdown_collection",
                connection_args={"uri": db_uri},
            )
            print(f"  - 成功存入 Milvus: {len(all_docs)} 个文档块 (来自 {file_count} 个文件) -> {db_uri}")
        except Exception as e:
            print(f"  - Milvus 存储失败: {e}")
            continue

        # 生成辅助文件
        init_file_path = os.path.join(output_dir_path, "__init__.py")
        if not os.path.exists(init_file_path):
            with open(init_file_path, 'w', encoding='utf-8') as f: pass
            print(f"  - 已创建: __init__.py")

        lock_file_path = os.path.join(output_dir_path, ".milvus_0.6b.db.lock")
        if not os.path.exists(lock_file_path):
            with open(lock_file_path, 'w', encoding='utf-8') as f: pass
            print(f"  - 已创建: .milvus_0.6b.db.lock")

    print("\n所有任务处理完成。")


if __name__ == "__main__":
    # 使用 asyncio.run 启动事件循环并运行主逻辑
    asyncio.run(main_process())