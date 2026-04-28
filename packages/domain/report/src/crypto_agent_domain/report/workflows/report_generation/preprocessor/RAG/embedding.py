from __future__ import annotations

from typing import Any

from crypto_agent_domain.report.tools.runtime import (
    ReportVectorStoreRuntime,
    build_default_report_client_provider,
)


def _runtime(runtime: ReportVectorStoreRuntime | None = None) -> ReportVectorStoreRuntime:
    """返回文档向量库 runtime，保留旧函数入口但不在 import 阶段创建外部 client。"""
    return runtime or build_default_report_client_provider().build_document_vector_store_runtime()


def embedding(uri: str, content: str, runtime: ReportVectorStoreRuntime | None = None) -> str:
    """兼容旧调用：把文本向量化到本地 Milvus 文件。

    新代码应优先通过 ReportClientProvider.build_document_vector_store_runtime()
    获取 runtime；此函数只保留给旧 workflow/import 路径。
    """
    return _runtime(runtime).embed(uri, content)


def query(uri: str, query: str, k: int = 3, runtime: ReportVectorStoreRuntime | None = None) -> Any:
    """兼容旧调用：查询本地 Milvus 文件。"""
    return _runtime(runtime).query(uri, query, k)


if __name__ == "__main__":
    flag = input("1. embedding; 2. query")
    if flag == "1":
        uri = input("向量库地址：")
        text = input("向量化数据：")
        print(embedding(uri, text))
    else:
        uri = input("向量库地址：")
        q = input("查询条件：")
        print(query(uri, q))
