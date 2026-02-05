# auth Agent 指南

本文件面向在 `auth/` 目录下进行开发和维护的智能编程工具，说明认证相关模块的结构、主要流程与编码约定。`auth/` 提供 PAKE、OTP 与 PrivPass Token 等认证能力，依赖 crypto/EAL 与 BSL 基础组件。

## 目录定位
- `auth/` 实现认证协议与辅助工具，作为独立模块供上层调用。
- 公开接口位于 `include/auth`（如 `auth_pake.h` 等），实现位于 `auth/*` 子目录。

## 目录结构
- `auth/pake`: PAKE 协议实现与适配（当前主实现为 SPAKE2+）。
  - `auth/pake/pake.c`: PAKE 通用上下文与控制接口。
  - `auth/pake/spake2plus/*`: SPAKE2+ 具体实现与 ECC 辅助。
- `auth/otp`: 一次性口令（HOTP/TOTP）。
  - `auth/otp/src/otp.c`: OTP 生成与校验主逻辑。
  - `auth/otp/src/otp_util.c`: 预处理与参数工具。
  - `auth/otp/src/otp_wrapper.c`: API 封装与默认回调。
- `auth/privpass_token`: PrivatePass token 生成、序列化与验证。
  - `auth/privpass_token/src/privpass_token.c`: 令牌挑战/请求/响应/实例构建。
  - `auth/privpass_token/src/privpass_token_util.c`: 序列化与长度校验工具。
  - `auth/privpass_token/src/privpass_token_wrapper.c`: API 封装与默认回调。

## 核心模块说明
### PAKE（SPAKE2+）
- 通用入口位于 `auth/pake/pake.c`：
  - `HITLS_AUTH_PakeNewCtx` 创建 PAKE 上下文并初始化算法套件。
  - `HITLS_AUTH_Pake_Ctrl` 统一处理注册/协商/派生等操作。
- SPAKE2+ 实现在 `auth/pake/spake2plus/src/spake2plus.c`：
  - `Spake2PlusNewCtx`/`Spake2PlusFreeCtx` 管理内部密钥材料。
  - `Spake2PlusInitCipherSuite` 选择曲线/哈希/KDF/MAC 组合。
  - `HITLS_AUTH_Spake2plusReqSetup/RespSetup/ReqDerive/RespDerive` 完成密钥协商。
- 依赖 `crypt_eal_*` 提供曲线、哈希、KDF、MAC、随机数等能力。

### OTP（HOTP/TOTP）
- `auth/otp/src/otp.c` 提供 HOTP/TOTP 的生成与验证：
  - `HITLS_AUTH_OtpInit` 初始化密钥或随机生成。
  - `HITLS_AUTH_OtpGen` 基于计数器/时间步长生成口令。
  - `HotpValidate`/`TotpValidate` 完成校验与窗口判断。
- OTP 的 HMAC 计算通过回调 `OtpCryptCb` 注入（默认回调在 wrapper）。

### PrivPass Token
- `auth/privpass_token/src/privpass_token.c` 实现 token challenge/request/response/token 结构组装。
- 通过 `PrivPassCryptCb` 回调接口接入签名/盲化/验签/随机等密码能力。
- 关键结构：
  - `PrivPass_TokenChallenge`、`PrivPass_TokenRequest`、`PrivPass_TokenResponse`、`PrivPass_TokenInstance`。

## 关键头文件
- `auth/otp/include/otp.h`: OTP 上下文结构、默认参数与回调接口。
- `auth/privpass_token/include/privpass_token.h`: Token 类型与回调接口。
- `auth/pake/spake2plus/include/spake2plus.h`: SPAKE2+ API 与流程接口。

## 开发约定
- 敏感数据必须使用 `BSL_SAL_ClearFree` 清零释放。
- 错误码使用 `auth_errno.h` 与 `crypt_errno.h`，并调用 `BSL_ERR_PUSH_ERROR`。
- 认证流程需验证输入参数长度、类型与协议前置条件。
- 任何密码原语必须经 `crypt_eal_*` 或回调注入，避免直接调用底层实现。
