# TC Agent - Confidential Computing Expert

## 概述

**tc** (Confidential Computing Agent) 是一个专注于机密计算和可信执行环境的 AI Agent，具备**问答**和**代码生成**双重能力。

## 技术栈覆盖

- **TPM (Trusted Platform Module)**: 硬件安全芯片，平台完整性度量
- **Intel SGX**: 软件保护扩展，安全飞地(Enclave)
- **ARM TrustZone**: ARM 安全技术，安全世界隔离
- **机密计算**: 数据使用中的保护，TEE 技术

## 架构设计（v3）

采用 **deepagents** 的 `create_deep_agent` 架构，统一 Agent 构建入口，并通过 Middleware 扩展能力：

```
TCAgent -> create_deep_agent
          + SkillsMiddleware
```

### 核心能力

- **统一入口**: 通过 `create_deep_agent` 构建，可与 v3 运行时/编排器直接对接
- **技能扩展**: 使用 `SkillsMiddleware` 挂载技能库
- **领域专长**: 聚焦机密计算与可信执行环境相关问题（TPM/SGX/TrustZone）

> 备注：旧版 v1.x 的 searching/planning/coding 三段式流程已迁移到 v3 架构下，由统一入口管理。

## TC 向量检索配置

远程 Milvus（简化）：
```
export MILVUS_URI=127.0.0.1:19530
export TC_COLLECTION=你的collection名字
```

远程 Milvus（可选账号）：
```
export TC_MILVUS_DB=your_db
export TC_MILVUS_USER=your_user
export TC_MILVUS_PWD=your_pwd
```

本地入库（MilvusLite）：
```
export QWEN_API_KEY=你的key
export MILVUS_URI=/home/zb/CryptoAgent/scripts/data_pipelines/tc/milvus_0.6b.db
export TC_COLLECTION=你的collection名字
python scripts/data_pipelines/tc/tc_ingest.py
```
