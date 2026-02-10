# tls Agent 指南

本文件面向在 `tls/` 目录下进行开发和维护的智能编程工具，说明 TLS/DTLS/TLCP 的实现结构、核心流程与编码约定。`tls/` 提供握手、记录层、连接管理与特性扩展，公开 API 位于 `include/tls`。

## 目录定位
- `tls/` 实现协议核心逻辑（TLS/DTLS/TLCP），并与 BSL/crypto/pki 交互。
- 对外 API 入口在 `include/tls/hitls.h`，内部实现按层次组织。

## 目录结构
- `tls/cm`: 连接管理与状态机（创建/初始化/建立/读写/关闭）。
- `tls/handshake`: 握手状态机与消息处理。
- `tls/record`: 记录层（收发/加解密/缓存/重放防护/alert）。
- `tls/alert`: Alert 处理与发送。
- `tls/ccs`: ChangeCipherSpec 处理。
- `tls/cert`: TLS 证书管理与适配。
- `tls/crypt`: TLS 密钥派生与算法适配。
- `tls/config`: TLS 配置管理与校验。
- `tls/feature`: 可选特性模块（SNI/Session/ALPN/KeyUpdate 等）。
- `tls/include`: 内部头文件与结构定义。

## 核心流程概览
### 对外入口与连接状态
- `HITLS_New`（`tls/cm/src/conn_create.c`）创建上下文并深拷贝配置。
- `CONN_Init`（`tls/cm/src/conn_init.c`）初始化 record/alert/ccs/handshake 模块并挂接回调。
- `CONN_Establish`（`tls/cm/src/conn_establish.c`）驱动握手状态机（从 idle -> handshaking -> transporting）。
- `HITLS_Free` 释放连接与敏感数据（session/keys/UIO/证书等）。

### 握手状态机
- 核心循环在 `HS_DoHandshake`（`tls/handshake/sm/src/hs_sm.c`）。
- `hs_state_send.c` 与 `hs_state_recv.c` 根据 `HS_State` 分发到具体消息处理函数。
- 发送流程：`HS_PackMsg` -> `HS_SendMsg`（`handshake/pack` + `send/*`）。
- 接收流程：`HS_RecvMsgProcess` 解析并分发（`handshake/recv/*`）。
- TLS1.3 特殊处理：KeyUpdate、TLSInnerPlaintext、0-RTT/1-RTT 相关状态转换。

### Record 层
- 入口在 `tls/record/src/record.c`：buffer 管理、读写分派（TLS/DTLS）。
- `rec_read.c`/`rec_write.c` 负责 record header 解析、长度校验、IO 与序号管理。
- `rec_crypto.c` 统一封装加解密，TLS1.3 使用 TLSInnerPlaintext 包装与 padding。
- DTLS 支持 `anti-replay`、重传与 MTU 相关逻辑。

## 主要子模块说明
### 连接管理（cm）
- 状态切换与事件驱动（connect/accept/close/renegotiation）。
- 统一处理 alert flush 与异常状态。

### 握手（handshake）
- `send/`：发送各类握手消息（ClientHello/ServerHello/Cert/Finished/KeyUpdate）。
- `recv/`：接收与校验握手消息（含 TLS12/DTLS/TLS13 分支）。
- `pack/`：消息打包接口（`PackClientHello`/`PackFinished` 等）。
- `sm/`：握手状态机与事件驱动。

### Record（record）
- 维护读写状态（epoch/seq）与 cipher suite 信息。
- 支持 TLS 与 DTLS 不同 header 与 IO 模式。
- 支持 record size limit、padding 与 AES-GCM 加密次数限制等安全控制。

### 特性模块（feature）
- `feature/session`: 会话复用与 ticket 管理（`session_mgr.c` 等）。
- `feature/sni`: SNI 解析与配置切换（`sni.c`）。
- 其他：ALPN、KeyUpdate、Renegotiation、证书模式等由宏控制。

## 开发约定
- Record/Handshake/CM 必须分层调用，避免跨层直接耦合。
- 所有路径必须校验长度与状态，错误码使用 `hitls_error.h`。
- TLS1.3 逻辑必须使用 TLSInnerPlaintext 与 KeyUpdate 规则。
- 条件编译宏需保持一致（`HITLS_TLS_PROTO_*`、`HITLS_TLS_FEATURE_*`）。
- 日志/错误统一使用 BSL_BINLOG 与 `BSL_ERR_PUSH_ERROR`。
