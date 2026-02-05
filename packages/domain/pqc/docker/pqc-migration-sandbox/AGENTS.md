# openHiTLS Agent 指南

本文件面向在本仓库工作的智能编程工具，总结仓库结构、构建/测试流程、代码规范与子目录指南。所有子目录的详细说明已集中在 `agents/` 下。

## 🗣️ 语言与沟通 (Language Protocol)

* **强制中文输出**: 无论用户使用何种语言提问，Agent **必须** 始终使用 **中文 (Simplified Chinese)** 进行思考、回复和编写代码注释。
* **Force Chinese Output**: All responses, reasoning, and code comments must be in Simplified Chinese.

## 规则说明
- 未发现 `.cursor/rules/`、`.cursorrules`、`.github/copilot-instructions.md`。

## 仓库结构（顶层目录）
- `apps`: 命令行工具与示例程序（`--executes hitls`）。
- `auth`: 认证组件（PAKE/OTP/PrivPass）。
- `bsl`: 基础支撑层（SAL/UIO/日志/错误/容器）。
- `build`: 构建输出目录（`configure.py` + CMake 生成）。
- `codecs`: Provider 解码链与编解码框架支持。
- `config`: 特性定义与构建配置（`config/json` + 宏派生）。
- `crypto`: 密码算法实现与 EAL/Provider 框架。
- `docs`: 双语文档与开发指南。
- `include`: 对外公开 API 头文件。
- `pki`: X.509/PKCS12/CMS 与证书链验证。
- `platform`: 平台依赖与 Secure_C。
- `script`: 构建脚本与平台探测工具。
- `testcode`: 测试框架、套件、脚本与数据。
- `tls`: TLS/DTLS/TLCP 协议实现。

## 子目录指南（已迁移至 agents/）
- `agents/apps/AGENTS.md`
- `agents/auth/AGENTS.md`
- `agents/bsl/AGENTS.md`
- `agents/codecs/AGENTS.md`
- `agents/config/AGENTS.md`
- `agents/crypto/AGENTS.md`
- `agents/docs/AGENTS.md`
- `agents/include/AGENTS.md`
- `agents/pki/AGENTS.md`
- `agents/script/AGENTS.md`
- `agents/testcode/AGENTS.md`
- `agents/tls/AGENTS.md`

## 测试目录结构（testcode/*）
- `testcode/benchmark`: 性能测试。
- `testcode/build`: 测试构建中间产物。
- `testcode/common`: 共享测试工具。
- `testcode/demo`: TLS/TLCP Demo。
- `testcode/framework`: 测试框架。
- `testcode/output`: 测试输出与日志。
- `testcode/script`: 测试构建与执行脚本。
- `testcode/sdv`: SDV 套件与 `.data`。
- `testcode/test_config`: feature 映射配置。
- `testcode/testdata`: 测试数据与 provider。

## 构建命令（Linux/macOS）
基础构建：
```bash
mkdir -p build && cd build
python3 ../configure.py
cmake ..
make && make install
```

全量构建：
```bash
python3 ../configure.py --enable hitls_bsl hitls_crypto hitls_tls hitls_pki hitls_auth --lib_type static --bits=64 --system=linux
cmake .. && make && make install
```

x86_64 优化构建：
```bash
python3 ../configure.py --enable hitls_bsl hitls_crypto hitls_tls hitls_pki hitls_auth --lib_type static --bits=64 --system=linux --asm_type x8664
cmake .. && make && make install
```

构建 CLI（hitls）：
```bash
python3 ../configure.py --executes hitls
cmake .. && make && make install
```

脚本构建（自动附加测试/crypto 选项）：
```bash
cd testcode/script
bash build_hitls.sh           # 默认构建
bash build_hitls.sh asan      # ASAN
bash build_hitls.sh debug     # Debug
bash build_hitls.sh gcov      # 覆盖率
bash build_hitls.sh x86_64    # 强制架构
bash build_hitls.sh no-provider
```

Secure_C：
- `configure.py` 默认自动处理，`--no-auto-deps` 可关闭。
- 手工依赖位于 `platform/Secure_C`（见 README）。

## 测试命令
构建 SDV：
```bash
cd testcode
bash script/build_sdv.sh
bash script/build_sdv.sh gcov
bash script/build_sdv.sh debug asan
```

模块裁剪构建：
```bash
bash script/build_sdv.sh no-crypto
bash script/build_sdv.sh no-tls
bash script/build_sdv.sh no-pki
bash script/build_sdv.sh no-auth
```

执行测试：
```bash
cd testcode
bash script/execute_sdv.sh
```

指定套件：
```bash
bash script/execute_sdv.sh test_suites_crypto test_suites_tls
```

指定用例：
```bash
bash script/execute_sdv.sh UT_CRYPTO_xxx SDV_TLS_xxx
```

单套件运行：
```bash
cd testcode
bash script/build_sdv.sh run-tests=your_test_suite_name
cd output
./test_suite_your_test_suite_name NO_DETAIL
```

Mini 快速测试：
```bash
cd testcode/script
bash mini_build_test.sh enable=sha1,sha2 test=sha1
bash all_mini_test.sh md
```

## 格式化与规范
- 使用根目录 `.clang-format`。
- 未发现独立 lint 脚本，需手动执行 `clang-format`。

## 代码风格（C/C++）
License：
- 新增源文件必须包含 Mulan PSL v2 头部。

格式：
- 4 空格缩进，函数大括号换行，ColumnLimit 120。
- `clang-format off/on` 仅在必要时使用。

Include 顺序：
- 系统头 → BSL 头 → 组件头 → 本地头。

命名：
- 公开 API：PascalCase（如 `HITLS_New`）。
- 局部变量：camelCase。
- 宏常量：UPPER_SNAKE_CASE。
- 文件名：snake_case。

类型：
- 对外类型使用 `typedef`，避免暴露内部结构体。

错误处理：
- 必须校验输入并返回对应模块错误码。
- 使用 `BSL_LOG_BINLOG_FIXLEN` 与 `BSL_ERR_PUSH_ERROR`。
- 示例：
```c
if (ctx == NULL || data == NULL) {
    BSL_LOG_BINLOG_FIXLEN(BINLOG_ID16509, BSL_LOG_LEVEL_ERR,
        BSL_LOG_BINLOG_TYPE_RUN, "input null", 0, 0, 0, 0);
    BSL_ERR_PUSH_ERROR(HITLS_NULL_INPUT);
    return HITLS_NULL_INPUT;
}
```

公共 API 文档：
- 对外接口必须使用 Doxygen 注释。

特性开关：
- 使用 `HITLS_*` 宏进行条件编译，平台保护使用 `__APPLE__`/`_WIN32`。

内存与安全：
- 优先使用 BSL 内存接口，错误路径必须清理。
- 密码处理路径保持常量时间语义。

## 额外说明
- 构建入口为 `configure.py` + CMake，特性在 `config/json/*`。
- SDV 套件在 `testcode/sdv/testcase`，与 `.data` 文件对应。
- Provider 测试库位于 `testcode/testdata/provider`。

