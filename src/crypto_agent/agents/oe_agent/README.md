# OE Agent - Confidential Computing Expert

## 概述

**oe_agent** (Confidential Computing Agent) 是一个专注于机密计算和可信执行环境的 AI Agent，具备**问答**和**代码生成**双重能力。

## 技术栈覆盖

- **TPM (Trusted Platform Module)**: 硬件安全芯片，平台完整性度量
- **Intel SGX**: 软件保护扩展，安全飞地(Enclave)
- **ARM TrustZone**: ARM 安全技术，安全世界隔离
- **机密计算**: 数据使用中的保护，TEE 技术

## 架构设计

3阶段工作流 + 代码执行能力

```
searching_agent (问答) → planning_agent (规划) → coding_agent (代码生成+执行)
```

### 核心功能模块

#### 1. Searching Agent (问答阶段)
- **功能**: 自动判断任务类型（知识问答 vs 代码生成）
- **知识检索**: 基于 RAG 向量库（Milvus + Qwen3 Embedding + Reranker）
- **路由决策**: 智能分发到问答回复或代码生成流程

#### 2. Planning Agent (规划阶段)
- **需求澄清**: 确认技术栈（TPM/SGX/TrustZone等）、功能需求、输入输出格式
- **文档召回**: 从向量库检索相关技术文档
- **实现路径**: 生成详细的模块分析和实现步骤

#### 3. Coding Agent (代码生成阶段)
- **代码搜索**: 探索 tpm2-pytss 代码库结构
- **代码生成**: 生成符合安全规范的可信计算代码
- **代码执行**: 通过端口 **5013** 的后台解释器执行代码
- **错误迭代**: 自动调试和修正代码