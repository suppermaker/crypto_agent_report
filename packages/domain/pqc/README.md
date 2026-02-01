# PQC Agent

此智能体专精于后量子密码学（PQC）领域，负责评估系统在量子计算威胁下的安全性，提供从传统加密向后量子加密（如 Kyber, Dilithium 等算法）迁移的策略指导与实施建议，并自动生成符合 NIST 标准的合规性与安全性审计报告。当用户涉及抗量子攻击评估、PQC 算法替换或加密合规性文档编写时，请调用此智能体。

## 项目简介

这是一个用于多 Agent Monorepo 的领域 Agent 项目模版。该模版旨在帮助开发者快速创建一个专注于特定领域（如 pqc）的智能 Agent。

该 Agent 基于 `deepagents` 框架构建，并集成了沙箱环境以安全执行外部技能。

## 目录结构

```
.
├── src/
│   └── crypto_agent_domain/
│       └── pqc/    # Agent 核心逻辑
│           ├── agent.py           # Agent 定义与图构建
│           └── ...
├── skills/                        # 技能（工具）目录
│   └── ...                        # 各类工具脚本
├── Dockerfile                     # 沙箱环境构建文件
├── pyproject.toml                 # 项目配置与依赖
└── copier.yml                     # 模版配置文件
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
docker build -t crypto-agent-sandbox-pqc .
```

### 3. Agent 逻辑开发

Agent 的核心逻辑位于 `src/crypto_agent_domain/pqc/agent.py` 文件中。
- `PQCAgent` 类定义了 Agent 的名称和描述。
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