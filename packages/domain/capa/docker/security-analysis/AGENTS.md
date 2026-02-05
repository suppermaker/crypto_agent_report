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
* **位置**: 未在当前 Docker 环境中安装。
* **状态**: **未安装 (Not Installed)**。
* **重要语法规则**:
    * **包名 (Pip)**: `CryptographicEstimators`
    * **导入名 (Import)**: `cryptographic_estimators` (注意全小写 snake_case)
* **指令**:
    * 如需使用此库，需先通过 `pip install CryptographicEstimators` 安装。
    * 未安装前，**不要** 生成依赖此库的代码，避免 `ModuleNotFoundError`。

### 3. 密码学库: `claasp`
* **版本**: 3.2.0
* **位置**: `/home/coder/miniforge3/lib/python3.12/site-packages/` (Docker 环境内)
* **源码地址**: https://github.com/Crypto-TII/claasp
* **安装方式**: 通过 Git 克隆源码后使用 `pip install .` 全局安装
* **Python 环境**: Miniforge3 (Conda) Python 3.12.12 (用户: coder)
* **依赖**: bitstring, sage-package, sphinx
* **重要语法规则**:
    * **包名 (Pip)**: claasp (全小写)
    * **导入名 (Import)**: claasp (全小写)
* **指令**:
    * **不要** 重新克隆或安装此包，默认已在环境中全局安装。
    * 导入时直接使用 `import claasp` 或 `from claasp import xxx`。
    * 验证安装命令: `pip show claasp` 或 `python -c "import claasp; print(claasp.__file__)"`。

### 4. 基础数学库: `sage`
* **版本**: 10.7 (sagelib 10.7, py312h95f2bd0_3)
* **位置**: `/home/coder/miniforge3/lib/python3.12/site-packages/` (Docker 环境内)
* **安装方式**: 通过 Mamba/Conda 安装 (`mamba install sage`)
* **Python 版本**: 适配 Python 3.12.12
* **注意事项**: `sage` 模块无 `__version__` 属性，无法通过 `sage.__version__` 获取版本。
* **指令**:
    * **不要** 生成 Sage 安装命令，默认已随 Miniforge3 环境预装。
    * 导入时使用 `import sage` 或 Sage 特有的模块导入方式（如 `from sage.all import *`）。
    * 验证安装命令: `python -c "import sage; print('Sage 导入成功')"` 或 `mamba list | grep sage`。

## 🐳 Docker 环境配置 (Docker Environment)
* **镜像地址**: 8.137.160.204:51510/v3new/capa-security-analysis:dev-latest
* **容器名称**: capa-security-analysis
* **基础镜像**: debian:trixie-slim
* **运行用户**: coder (无需密码，默认直接登录，UID/GID 1001)
* **工作目录**: /app (应用代码，权限: drwxr-xr-x 1 coder coder) /home/coder (用户主目录)
* **环境变量**:
    * `PATH`: `/home/coder/miniforge3/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin`
    * `PYTHONPATH`: 建议追加 `/app` (项目代码) 和 `/home/coder/miniforge3/lib/python3.12/site-packages/`
* **Node.js/Bun 环境**:
    * Bun 版本: 1.3.8 (已链接 bunx，路径: /usr/local/bin/bunx)
    * 依赖安装: `bun install --frozen-lockfile` (使用 bun.lock 锁定版本)
    * 入口命令: `tini -- bun --bun node_modules/opencode-ai/bin/opencode serve`

## 📝 通用环境规则
1. 所有 Python 操作默认使用 `/home/coder/miniforge3/bin/python` (Conda 3.12.12)，而非系统 Python。
2. 避免使用 root 用户执行 Python/Pip/Bun 命令，统一使用 coder 用户权限。
3. 安装新依赖时优先使用 Mamba (`mamba install`) 而非 Pip，避免环境冲突。
4. 本地包优先于全局包，确保 `PYTHONPATH` 中项目目录在最前。
5. `CryptographicEstimators` 未预装，使用前需手动安装；`claasp` 和 `sage` 已预装，可直接导入使用。