# Project Context & Environment Configuration

本文件描述了当前项目的 Python 环境依赖与包管理策略。请 AI Agent 在生成代码、运行脚本或分析依赖时遵循以下规则。

## 🗣️ 语言与沟通 (Language Protocol)
* **强制中文输出**: 无论用户使用何种语言提问，Agent **必须** 始终使用 **中文 (Simplified Chinese)** 进行思考、回复和编写代码注释。
* **Force Chinese Output**: All responses, reasoning, and code comments must be in Simplified Chinese.

## 📦 依赖包状态 (Dependency Status)

### 1. 本地开发包: `lattice-estimator`
* **位置**: 位于当前项目根目录下 (Current Directory)。
* **类型**: Local Source / Editable Package.
* **指令**:
    * **不要** 尝试从 PyPI 安装此包。
    * 在分析代码库时，请直接索引当前文件夹下的源代码。
    * 在运行脚本时，确保当前目录在 `PYTHONPATH` 中。

### 2. 第三方库: `CryptographicEstimators`
* **位置**: 系统/全局 Python 环境 (Global Site-packages)。
* **状态**: **已全局安装 (Pre-installed)**。
* **重要语法规则**:
    * **包名 (Pip)**: `CryptographicEstimators`
    * **导入名 (Import)**: `cryptographic_estimators` (注意全小写 snake_case)
* **指令**:
    * **不要** 生成安装命令。
    * **必须** 使用下文指定的导入语法。