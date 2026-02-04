# apps Agent 指南

本文件面向在 `apps/` 目录下进行开发和维护的智能编程工具，说明命令行应用层的目标、结构、关键模块和编码约定。`apps/` 是 openHiTLS CLI（`hitls`）的实现层，覆盖 TLS/PKI/密钥/摘要/对称加密/随机数等常用功能。

## 目录职责
- `apps/` 提供 `hitls` 命令行工具的全部实现及其公共辅助代码。
- CLI 可执行程序由 `configure.py --executes hitls` 生成配置后构建。
- 每个 `app_*.c` 一般对应一个子命令或一组相关功能（如 TLS 客户端/服务端、证书/密钥操作等）。

## 目录结构
- `apps/src`: 子命令实现与公共能力（参数解析、打印、配置解析、工具函数等）。
- `apps/include`: CLI 层对外的头文件，定义数据结构、选项枚举与公共接口。

## 总体架构与执行流程
1. `hitls` 入口在 `apps/src/hitls.c`，初始化输出通道并复制参数。
2. 通过 `apps/src/app_function.c` 的命令表查找并分发子命令入口。
3. 子命令内部统一使用 `app_opt.c` 的解析器处理选项，再调用 `app_utils.c` 等公共工具加载证书/密钥或执行算法。
4. 统一错误码与输出风格由 `app_errno.h`、`app_print.c` 约束。

关键入口文件：
- `apps/src/hitls.c`: CLI 主入口与命令分发流程。
- `apps/src/app_function.c`: 命令表与查找逻辑，维护所有支持的子命令。
- `apps/src/app_opt.c`: 统一的命令行解析器与帮助输出。
- `apps/src/app_help.c`: 汇总各子命令帮助信息。

## 命令模块概览（按功能分类）
TLS/连接类：
- `apps/src/app_client.c`、`apps/src/app_server.c`: TLS/TLCP/DTLCP 客户端与服务端工具，支持 cipher suites、CA 校验与双证书。
- `apps/src/app_tls_common.c`: TLS/TLCP/DTLCP 公共配置与网络辅助（协议解析、配置构建、cipher suites 解析等）。

证书与 PKI：
- `apps/src/app_x509.c`: X.509 证书解析、格式转换与输出。
- `apps/src/app_req.c`: CSR 生成与解析。
- `apps/src/app_crl.c`: CRL 处理。
- `apps/src/app_verify.c`: 证书链验证。
- `apps/src/app_pkcs12.c`: PKCS#12 导入与导出。

密钥与公钥运算：
- `apps/src/app_pkey.c`: 通用密钥处理与格式转换。
- `apps/src/app_genpkey.c`: 通用密钥生成（RSA/EC/SM2 等）。
- `apps/src/app_genrsa.c`、`apps/src/app_rsa.c`: RSA 相关操作。
- `apps/src/app_pkeyutl.c`: 公钥加密/解密、签名/验签等。
- `apps/src/app_keymgmt.c`: SM 模式下的密钥管理工具（条件编译）。

对称/摘要/随机：
- `apps/src/app_enc.c`: 对称加解密与 Base64/Hex 编码输出。
- `apps/src/app_dgst.c`: 摘要与签名相关。
- `apps/src/app_mac.c`: MAC 计算。
- `apps/src/app_kdf.c`: KDF 计算。
- `apps/src/app_rand.c`: 随机数生成。
- `apps/src/app_prime.c`: 素数生成与检测。

公共支持：
- `apps/src/app_utils.c`: 密钥/证书加载、密码解析、读写与编码转换等通用能力。
- `apps/src/app_conf.c`: 配置与 DN/扩展解析支持。
- `apps/src/app_provider.c`: provider 相关参数与加载辅助。
- `apps/src/app_print.c`: 统一输出通道与错误信息输出。
- `apps/src/app_list.c`: 可用算法/曲线列表输出。
- `apps/src/app_sm.c`: SM 模式辅助逻辑（条件编译）。

## 关键公共能力说明
### 命令解析（`app_opt.c`）
- `HITLS_APP_OptBegin`/`HITLS_APP_OptNext`/`HITLS_APP_OptEnd` 组成统一解析流程。
- 支持 `--opt value` / `-opt value` 风格，自动检查类型（字符串/文件/目录/数字/格式）。
- `HITLS_APP_OptHelpPrint` 生成格式化帮助信息。

### 通用工具（`app_utils.c`）
- 密码解析：支持 `pass:`/`stdin`/`file:` 三种输入方式。
- 密钥与证书读取：支持 PEM/DER，提供 `Load/Print` 系列函数。
- 编码工具：Hex/Base64 编解码与字节处理。
- 文件 I/O：统一封装 UIO 读写与标准输入输出。

### 错误码与输出
- 统一错误码在 `apps/include/app_errno.h` 中定义（`HITLS_APP_*`）。
- 输出统一通过 `app_print.c` 的 `AppPrintError` 与 UIO 接口完成。

## 命令注册与扩展
新增子命令的基本步骤：
1. 在 `apps/src` 添加 `app_<cmd>.c`，在 `apps/include` 添加 `app_<cmd>.h`。
2. 在 `apps/src/app_function.c` 的 `g_cmdFunc` 表中注册命令名与入口函数。
3. 在命令实现中使用 `app_opt.c` 的选项解析模板并实现 `help` 输出。
4. 复用 `app_utils.c`/`app_tls_common.c` 等公共能力，避免重复实现。

## 代码约定
- 文件命名：`app_` 前缀 + snake_case。
- 每个子命令保持独立的选项表与参数解析逻辑。
- 统一返回 `HITLS_APP_*` 错误码，错误打印使用 `AppPrintError`。
- PEM/DER 与密码处理应优先使用 `app_utils.c` 中的现有能力。
- TLS/TLCP/DTLCP 相关配置统一经 `app_tls_common.c` 生成并检查。

## 构建说明
构建 CLI：
```bash
python3 ../configure.py --executes hitls
cmake .. && make && make install
```
