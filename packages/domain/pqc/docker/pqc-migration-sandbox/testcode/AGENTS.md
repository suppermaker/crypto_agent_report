# testcode Agent 指南

本文件面向在 `testcode/` 目录下进行开发和维护的智能编程工具，说明测试工程的结构、构建/执行脚本与数据组织方式。`testcode/` 是 openHiTLS 的测试与验证主入口。

## 目录定位
- `testcode/` 包含测试框架、用例集合、脚本、测试数据与输出。
- 主回归套件为 SDV（system development verification），通过 CMake 构建与执行。
- `testcode/script` 是本地测试的主要入口。

## 目录结构
- `testcode/framework`: 测试框架代码（gen_test/tls/process/stub 等）。
- `testcode/sdv`: SDV 测试套件与 `.data` 用例定义。
- `testcode/test_config`: 特性到测试套件映射（JSON）。
- `testcode/testdata`: 证书/密钥/Provider 等测试数据。
- `testcode/script`: 构建与执行脚本（SDV/mini/演示）。
- `testcode/common`: 通用测试工具与辅助代码。
- `testcode/demo`: 测试用 Demo（TLS/DTLS/TLCP）。
- `testcode/output`: 构建产物与测试日志输出。
- `testcode/build`: CMake 构建中间产物。
- `testcode/benchmark`: 性能测试。

## SDV 构建与执行
构建 SDV：
```bash
cd testcode
bash script/build_sdv.sh
bash script/build_sdv.sh gcov
bash script/build_sdv.sh debug asan
```

常用参数（`build_sdv.sh`）：
- `no-provider`、`no-crypto`、`no-bsl`、`no-tls`、`no-pki`、`no-auth`: 按模块裁剪。
- `no-demos`: 跳过 demo。
- `run-tests=xxx1|xxx2`: 仅生成指定 suite（对应 `.data`）。
- `tls-debug`、`gcov`、`asan`、`big-endian`、`include-path=-I...`。

执行 SDV：
```bash
cd testcode
bash script/execute_sdv.sh
```

执行指定 suite：
```bash
bash script/execute_sdv.sh test_suite_sdv_xxx
```

执行单个用例：
```bash
bash script/execute_sdv.sh test_suite_sdv_xxx SDV_XXX_YYY
```

## 测试配置映射
- `testcode/test_config/crypto_test_config.json` 与 `tls_test_config.json` 将 feature 映射到具体 suite。
- `testDir` 指向 `testcode/sdv/testcase/`，suite 名与 `.data` 文件一致。

## 测试框架结构
- `framework/tls`: TLS 测试驱动、RPC/传输层模拟与资源管理。
- `framework/gen_test`: 用例生成与执行框架。
- `framework/stub`: Stub 机制支持（测试中替换内部调用）。

## 运行注意事项
- `execute_sdv.sh` 自动设置 `LD_LIBRARY_PATH`/`DYLD_LIBRARY_PATH`。
- Provider 相关测试会使用 `testcode/testdata/provider` 下的动态库。
- 输出与日志统一落在 `testcode/output/`。

## 新增/维护测试
- 新增 suite：在 `testcode/sdv/testcase/*` 添加 `.data`，并在 `test_config/*.json` 中映射。
- 新增用例：保持命名规范（`UT_` / `SDV_`），并与 suite 对应。
- 若依赖 Provider，请确保 `build_sdv.sh` 能构建 provider 动态库。
