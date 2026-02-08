# ZKP Agent

零知识证明（Zero-Knowledge Proof）领域智能体，基于 CryptoAgent v3 架构。

## 🚀 快速开始

### 一键启动（推荐）

```powershell
# 在项目根目录运行
.\start_zkp_env.ps1
```

这将自动启动所有必需服务并打开 LangGraph Studio。

### 手动启动

```powershell
cd d:\vscode\ZKP_v3\CryptoAgent-v3.x
uv run langgraph dev --allow-blocking --host 127.0.0.1 --port 2024 --no-browser
```

然后访问：https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024

## 功能特性

### 🔧 代码生成
- **ZKP 协议设计**: 支持 Groth16, PLONK, STARK, Bulletproofs 等证明系统
- **多语言代码生成**: 
  - Rust (Arkworks 生态)
  - Python (pysnark, py_ecc)
- **知识库检索**: 基于 Milvus 的 RAG 检索（延迟初始化）
- **沙箱执行**: 代码验证与调试（需要配置 Daytona）

### 🔍 安全分析 (NEW)
- **协议安全审计**: 使用 "Hacker Mindset" 发现 ZKP 协议漏洞
- **形式化验证**: 使用 Z3 求解器进行数学验证
- **漏洞检测**: 检测 under-constrained、binding 等安全问题
- **修复建议**: 提供符合 Special Soundness 的修复方案

## 📦 配置 Daytona（代码执行）

**完整指南：** [DAYTONA_SETUP.md](../../../DAYTONA_SETUP.md)

快速步骤：
```powershell
# 1. 克隆并启动
git clone https://github.com/daytonaio/daytona.git
cd daytona
docker compose -f docker/docker-compose.yaml up -d

# 2. 访问 http://localhost:3000 获取 API Key
# 3. 配置 .env
DAYTONA_API_URL=http://127.0.0.1:3000/api
DAYTONA_API_KEY=your_api_key_here
```

## 📖 文档

- 📘 [迁移指南](MIGRATION_GUIDE.md) - v2→v3 完整迁移文档
- 🔧 [Daytona 部署](../../../DAYTONA_SETUP.md) - 沙箱配置
- 🧪 [测试指南](MIGRATION_GUIDE.md#八v3-前端后端测试指南)

## 架构

```
ZKPAgent (DomainAgent)
├── code_generator (CompiledSubAgent)
│   ├── planning_agent
│   │   └── tools: recall, transfer_to_coding_agent, ask_user
│   └── coding_agent
│       └── tools: search_code_snippets, get_entity_contents, 
│                  run_python_interpreter, run_rust_interpreter, finish
│
└── analysis_agent (CompiledSubAgent) [NEW]
    └── tools: verify_circuit_with_z3, analyze_protocol_structure
```

## 使用示例

### 代码生成任务
```
用户: 帮我用 Arkworks 实现一个 Groth16 证明系统
Agent → code_generator → planning → coding → 返回代码
```

### 安全分析任务 (NEW)
```
用户: 分析这个 Schnorr 协议是否满足零知识性
Agent → analysis_agent → Z3 验证 → 返回安全分析报告
```

## 目录结构

```
packages/domain/zkp/
├── pyproject.toml
├── README.md
└── src/crypto_agent_domain/zkp/
    ├── __init__.py
    ├── agent.py                      # ZKPAgent 入口
    └── workflows/
        ├── code_generate/            # 代码生成工作流
        │   ├── graph.py              # code_generator 子 Agent
        │   ├── prompts.py
        │   ├── tools.py
        │   ├── coding/
        │   ├── planning/
        │   └── RAG/
        │
        └── analysis/                 # 安全分析工作流 [NEW]
            ├── __init__.py
            ├── graph.py              # analysis_agent 子 Agent
            ├── prompts.py            # V2 安全审计提示词
            └── tools.py              # Z3 验证工具
```

## 开发指南

### 1. 环境准备

确保你已经安装了以下工具：
- Python >= 3.12
- Docker (用于运行沙箱)
- uv (推荐用于包管理)

### 2. 构建沙箱镜像

Agent 依赖 Docker 容器作为安全沙箱来执行具体的技能脚本。请运行以下命令构建镜像：

```bash
docker build -t crypto-agent-sandbox-zkp .
```

### 3. Agent 逻辑开发

Agent 的核心逻辑位于 `src/crypto_agent_domain/zkp/agent.py` 文件中。
- `ZKPAgent` 类定义了 Agent 的名称和描述。
- `build_graph` 方法定义了 Agent 的工作流，包括使用的模型、系统提示词 (System Prompt) 以及挂载的技能。

### 4. 添加新技能

将新的技能脚本放入 `skills/` 目录下。
Agent 会通过 `SkillsMiddleware` 自动加载该目录下的技能。

例如，你可以参考 `skills/arxiv-search/` 来添加自定义的 Python 脚本作为工具。

## 依赖管理

本项目使用 `pyproject.toml` 管理依赖。
核心依赖包括：
- `deepagents`
- `langchain`
- `langgraph`

如需添加新依赖，请更新 `pyproject.toml` 文件。

## 构建与发布

该项目配置为标准的 Python 包结构。
可以使用 `uv build` 进行构建。

```bash
uv build
```