# script Agent 指南

本文件面向在 `script/` 目录下进行开发和维护的智能编程工具，说明构建脚本相关模块的职责与调用关系。`script/` 主要服务于 `configure.py` 的配置解析、平台/编译器探测与工具链管理。

## 目录定位
- `script/` 是构建系统的 Python 支撑层，负责配置解析、平台探测与工具链文件生成。
- 该目录被 `configure.py` 引用，不直接参与运行时逻辑。

## 模块概览
- `script/config_parser.py`: 解析 `config/json/feature.json` 等配置，构建特性依赖树与派生信息。
- `script/platform_utils.py`: 平台、编译器、链接器探测（gcc/clang/ld 等）。
- `script/toolchain_manager.py`: CMake toolchain 文件选择与自动生成。
- `script/methods.py`: 共享工具函数（类型转换、文件拷贝、JSON 保存）。

## 关键能力说明
### Feature 解析（`config_parser.py`）
- `FeatureParser` 读取 `feature.json`，生成 `feas_info`：
  - 记录 `parent/children/deps/opts/impl/ins_set` 等信息。
  - 检查 feature 名字在不同 target 之间不重复。
  - 将 feature 绑定到 `modules`（`top_mod::mod`）。
- `Feature` 用于描述单个 feature 节点（lib/execute、impl、依赖等）。
- `lib_dir_map` 将 top-level 目标映射到源码目录（bsl/crypto/tls/pki/auth）。

### 平台与工具链探测（`platform_utils.py`）
- `CompilerDetector` 通过 `--version` 输出识别 gcc/clang/apple-clang。
- `LinkerDetector` 优先从显式 linker 指定或编译器推断类型（gnu-ld/ld64/lld/gold）。
- `PlatformDetector` 负责 OS/架构识别（由 `platform`/`os` 组合判定）。

### 工具链管理（`toolchain_manager.py`）
- `list_available` 输出 `config/toolchain/*.cmake` 的可用列表。
- `generate_from_detection` 基于探测结果生成 toolchain 内容。
- `select_or_generate` 决定使用已有 toolchain 或在 build 目录生成临时文件。

### 通用方法（`methods.py`）
- `trans2list`：将 `str/set/list` 统一转成 list。
- `copy_file`：复制文件并按需覆盖。
- `save_json_file`：写入 JSON 配置文件。

## 使用关系
- `configure.py` 调用 `FeatureParser` 构建 feature 依赖图，生成宏/构建配置。
- `configure.py` 调用 `CompilerDetector`/`LinkerDetector`/`PlatformDetector` 获取构建环境信息。
- 当传入 `--toolchain` 或 `--toolchain auto` 时，`ToolchainManager` 负责选择/生成 cmake toolchain。

## 开发约定
- 任何配置解析逻辑都应保持与 `config/json/*.json` 结构一致。
- 平台探测需提供稳健的 fallback（未知类型回落到 gcc/gnu-ld）。
- 新增参数时应同步更新 `configure.py` 与对应的处理函数。
- 生成的 toolchain 文件应仅包含编译器/平台元信息，不包含业务构建逻辑。
