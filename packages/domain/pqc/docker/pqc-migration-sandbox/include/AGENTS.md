# include Agent 指南

本文件面向在 `include/` 目录下进行开发和维护的智能编程工具，说明对外公开 API 的组织方式与头文件规范。`include/` 是 openHiTLS 的稳定接口层，供外部调用与内部组件集成使用。

## 目录定位
- `include/` 放置所有公开 API 头文件，包含 TLS/PKI/crypto/BSL/auth 等模块。
- 这些头文件定义稳定接口与数据结构，不应暴露内部实现细节。

## 目录结构
- `include/tls`: TLS/DTLS 公共接口、配置与错误码（如 `hitls.h`, `hitls_config.h`, `hitls_error.h`）。
- `include/crypto`: EAL 接口与算法 ID/错误码（如 `crypt_eal_*`, `crypt_algid.h`, `crypt_errno.h`）。
- `include/pki`: PKI 接口（证书/CRL/CSR/PKCS12/CMS 等）。
- `include/bsl`: 基础支撑层 API（SAL/UIO/日志/参数/类型等）。
- `include/auth`: 认证与 PAKE 相关 API。

## 关键接口概览
TLS：
- `include/tls/hitls.h` 是 TLS 主要入口，覆盖 `HITLS_New`、`HITLS_Connect`、`HITLS_Accept` 等核心流程。
- `include/tls/hitls_config.h`、`include/tls/hitls_type.h` 定义配置与类型基础。

Crypto/EAL：
- `include/crypto/crypt_eal_cipher.h`、`crypt_eal_kdf.h`、`crypt_eal_pkey.h` 提供统一算法接口与上下文生命周期。
- `include/crypto/crypt_eal_provider.h`/`crypt_eal_implprovider.h` 提供 Provider 能力对接。

BSL：
- `include/bsl/bsl_sal.h` 定义系统抽象层接口与回调类型。
- `include/bsl/bsl_uio.h`、`include/bsl/bsl_params.h` 支持 I/O 与参数传递。

PKI：
- `include/pki/hitls_pki_x509.h`、`hitls_pki_cert.h`、`hitls_pki_crl.h` 等提供证书与验证接口。

Auth：
- `include/auth/auth_pake.h` 公开 PAKE 协议接口与配置结构。

## 头文件规范
- 对外 API 使用 Doxygen 风格注释，并保持行为/返回值一致。
- 公共类型尽量 `typedef` + 句柄式结构，隐藏内部实现。
- 头文件依赖应最小化，优先前向声明减少耦合。

## 兼容性与变更规则
- 公开 API 变更需保持 ABI 兼容，避免破坏结构体布局与符号名称。
- 新增 API 时同步补充错误码与文档引用。
- 任何特性开关宏需要保留并保持向后兼容。
