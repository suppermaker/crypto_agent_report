# tc 数据入库

此目录用于存放 tc 的数据入库脚本与原始数据。

默认数据目录：
- `scripts/data_pipelines/tc/docs`

环境变量：
- `TC_DATA_DIR`: 指定原始数据目录
- `TC_COLLECTION`: Milvus 集合名，默认 `oe_agent_docs`
- `TC_VECTOR_STORE_MODE`: `local`（默认）或 `server`
- `TC_MILVUS_LOCAL_URI`: 本地 MilvusLite 数据库路径
- `TC_MILVUS_LITE_ADDRESS`: MilvusLite 启动地址（默认 `127.0.0.1:19530`）
- `TC_MILVUS_URI`/`MILVUS_URI`: Milvus 连接信息（服务端或本地文件 URI）
- `MILVUS_HOST`/`MILVUS_PORT`: 未设置 URI 时的服务端地址
- `TC_MILVUS_DB`/`TC_MILVUS_USER`/`TC_MILVUS_PWD`: （可选）Milvus 认证信息
- `QWEN_API_KEY`: Qwen Embedding API Key（用于生成向量）

示例：
```
python scripts/data_pipelines/tc/ingest.py
```

说明：
- 本地测试时可将 `MILVUS_URI` 或 `TC_MILVUS_LOCAL_URI` 指向 MilvusLite 本地数据库文件，脚本会自动启动 MilvusLite。
- 实际部署时会统一执行本目录中的入库脚本将数据写入部署数据库，请在每次更新后确认脚本可用。
