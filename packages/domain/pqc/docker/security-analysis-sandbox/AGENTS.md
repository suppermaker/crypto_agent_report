# Project Context & Environment Configuration

本文件描述了当前项目的 Python 环境依赖与包管理策略。请 AI Agent 在生成代码、运行脚本或分析依赖时遵循以下规则。

**⚠️ 核心环境说明 (Core Environment Note)**:

* **工作目录 (Working Directory)**: `/app`
* 所有相对路径引用均应基于此目录。

## 🗣️ 语言与沟通 (Language Protocol)

* **强制中文输出**: 无论用户使用何种语言提问，Agent **必须** 始终使用 **中文 (Simplified Chinese)** 进行思考、回复和编写代码注释。
* **Force Chinese Output**: All responses, reasoning, and code comments must be in Simplified Chinese.

## 📦 依赖包状态 (Dependency Status)

### 1. 数学计算环境: `SageMath`

* **状态**: **已全局安装 (Pre-installed)**。
* **类型**: System-level Mathematics Software System.
* **指令**:
    * **不要** 尝试通过 pip 安装 SageMath (它作为独立环境或系统包存在)。
    * 代码可以直接使用 SageMath 的内置对象（如 `ZZ`, `RR`, `Matrix` 等）或假设 `from sage.all import *` 可用。
    * 涉及格基规约 (Lattice Reduction) 或复杂数论计算时，优先调用 SageMath 的原生方法。



### 2. 本地开发包: `lattice-estimator`

* **位置**: `/app/lattice-estimator`
* **类型**: Local Source / Editable Package.
* **指令**:
    * **不要** 尝试从 PyPI 安装此包。
    * 在分析代码库时，请索引 `/app/lattice-estimator` 下的源代码。
    * 在运行脚本时，确保 `/app` 或 `/app/lattice-estimator` 已包含在 `PYTHONPATH` 中，以便正确导入。



### 3. 第三方库: `CryptographicEstimators`

* **位置**: 系统/全局 Python 环境 (Global Site-packages)。
* **状态**: **已全局安装 (Pre-installed)**。
* **重要语法规则**:
* **包名 (Pip)**: `CryptographicEstimators`
* **导入名 (Import)**: `cryptographic_estimators` (注意全小写 snake_case)
* **指令**:
    * **不要** 生成安装命令。
    * **必须** 使用上文指定的导入语法。