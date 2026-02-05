# crypto Agent 指南

本文件面向在 `crypto/` 目录下进行开发和维护的智能编程工具，说明密码算法实现、EAL 抽象层、Provider 架构与编码规范。`crypto/` 为 TLS/PKI/apps 提供基础密码学能力，通常通过 EAL 与 Provider 接口被上层调用。

## 目录定位
- `crypto/` 实现基础算法 + EAL（加密抽象层）+ Provider（算法实现选择与注册）。
- 上层优先经 `CRYPT_EAL_*` 接口调用，避免直接依赖算法实现细节。
- 功能由 `HITLS_CRYPTO_*` 系列宏控制（见 `config/macro_config/hitls_config_layer_crypto.h` 与 `hitls_build.h`）。

## 目录结构（按职责）
算法实现：
- `crypto/aes`: AES 核心与密钥扩展，支持预计算表与 ASM 优化（`crypt_aes.c` / `crypto/aes/src/asm/*`）。
- `crypto/chacha20`: ChaCha20 核心实现与 ASM 优化（`chacha20.c` / `crypto/chacha20/src/asm/*`）。
- `crypto/dh`, `crypto/rsa`, `crypto/ecc`, `crypto/ecdsa`, `crypto/ecdh`, `crypto/dsa`: 经典公钥算法实现。
- `crypto/sm2`, `crypto/sm3`, `crypto/sm4`, `crypto/sm9`: 国密算法实现。
- `crypto/sha1`, `crypto/sha2`, `crypto/sha3`, `crypto/md5`: 摘要算法。
- `crypto/modes`: 分组模式（CBC/CTR/GCM/CCM/CFB/OFB/XTS/Wrap）。
- `crypto/drbg`, `crypto/entropy`: 随机数与熵源实现。
- `crypto/hmac`, `crypto/cmac`, `crypto/gmac`, `crypto/siphash`: MAC 算法实现。
- `crypto/hkdf`, `crypto/pbkdf2`, `crypto/scrypt`, `crypto/kdf`: KDF 算法实现。
- `crypto/curve25519`, `crypto/mlkem`, `crypto/mldsa`, `crypto/slh_dsa`, `crypto/xmss`, `crypto/frodokem`, `crypto/mceliece`, `crypto/hybridkem`, `crypto/composite`: 现代/PQC/组合算法实现。

抽象与注册：
- `crypto/eal`: EAL 统一接口与方法表分发（`eal_cipher.c`, `eal_kdf.c`, `eal_rand.c`, `eal_pkey_*`）。
- `crypto/provider`: Provider 管理与默认/合规 Provider 实现（`provider/src/default/*`, `provider/src/cmvp/*`）。
- `crypto/codecskey`: 密钥编解码与 PEM/DER/PKCS#8 处理（`crypt_codecskey.c` 等）。
- `crypto/util`: 通用工具函数（参数查找、MD size 映射、控制逻辑等）。

## EAL 抽象层（核心调用路径）
EAL 提供算法统一入口、生命周期和错误事件上报：
- 统一入口：`crypto/eal/src/eal_cipher.c`、`crypto/eal/src/eal_kdf.c`、`crypto/eal/src/eal_rand.c`、`crypto/eal/src/eal_pkey_*`。
- 方法表分发：`EAL_*FindMethod`（内建）或 `EAL_Provider*FindMethod`（Provider）选择实现。
- 状态机与上下文：各算法 `NewCtx/Init/Update/Final/Free` 遵循一致生命周期；例如 `CRYPT_EAL_CipherInit` 会检查状态并置 `EAL_CIPHER_STATE_INIT`。
- 事件上报：`crypto/eal/src/eal_common.c` 允许注册事件回调（算法 ID、错误码、操作类型）。

## Provider 架构
Provider 用于算法实现解耦与合规构建：
- 管理层：`crypto/provider/src/mgr/crypt_provider.c`、`crypt_provider_common.c` 维护 `CRYPT_EAL_LibCtx`、Provider 列表与查找。
- 动态加载：通过 `BSL_SAL_LoadLib` + `CRYPT_EAL_ProviderInit` 动态加载 Provider（若启用 `HITLS_BSL_SAL_DL`）。
- 默认 Provider：`crypto/provider/src/default/crypt_default_provider.c` 列举可用算法与属性（默认 `provider=default`）。
- 合规模块：`crypto/provider/src/cmvp/*` 提供 SM/ISO/FIPS 相关 Provider 与自检逻辑。
- Provider 查询：`CRYPT_EAL_ProviderGetFuncsAndMgrCtx` 根据算法 ID + attribute 查找实现。

## 密钥编解码（codecskey）
`crypto/codecskey` 负责密钥格式识别与 PEM/DER/PKCS#8 解析：
- `crypt_codecskey.c` 处理格式识别（`BSL_FORMAT_PEM/ASN1`）并分派到 RSA/ECC/PKCS8 解析。
- 依赖 BSL 的 ASN.1/PEM 模块（`bsl_pem`/`bsl_asn1`）。
- 若新增密钥格式或算法编码，优先扩展此模块的分派逻辑。

## 通用工具（crypto/util）
- `crypt_utils.c`: MD 大小查询、参数查找等通用逻辑。
- `crypt_util_ctrl.c`: KDF/MAC 等控制参数的统一设置辅助。
- `crypt_util_pkey.c`: PKEY 相关通用参数解析与校验。

## 典型算法实现要点
- AES：`crypto/aes/src/crypt_aes.c` 支持 S-Box/T-Box 版本，宏切换 `HITLS_CRYPTO_AES_PRECALC_TABLES`。
- ChaCha20：`crypto/chacha20/src/chacha20.c` 按 RFC7539 实现关键轮函数与流加密。
- DH：`crypto/dh/src/dh_core.c` 管理参数/上下文与安全性校验。

## 开发约定
- 上层调用应优先走 EAL，不跨模块直接调用算法实现。
- 输入参数与长度必须验证，错误码使用 `CRYPT_*` 并通过 `BSL_ERR_PUSH_ERROR` 上报。
- 涉及密钥/敏感数据必须保持常量时间路径与安全清理（使用 `BSL_SAL_*` 内存接口）。
- 算法实现尽量自洽，跨算法共享逻辑放 `crypto/util`。
- Provider 新增算法时，需同步默认 Provider 的算法列表与属性映射。

## 新增算法/功能时的常见修改点
1. 定义算法 ID 与对外接口（`crypto/include` 与相关 `crypt_*` 头文件）。
2. 在 `crypto/eal/src/eal_*_method.c` 注册方法表。
3. 在 `crypto/provider/src/default/crypt_default_provider.c` 暴露算法能力（属性字符串）。
4. 如需编码/解码支持，更新 `crypto/codecskey` 的解析与分派逻辑。
5. 检查 `config/macro_config/hitls_config_layer_crypto.h` 依赖派生规则是否需要扩展。
