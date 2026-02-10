# bsl Agent 指南

本文件面向在 `bsl/` 目录下进行开发和维护的智能编程工具，说明 Base Support Layer（BSL）的模块组成、职责边界与工程约定。BSL 是 openHiTLS 的基础支撑层，为加密、TLS、PKI 和 apps 提供统一的内存、I/O、错误、日志与通用数据结构能力。

## 目录定位
- `bsl/` 是跨组件的基础层，提供平台抽象（SAL）、统一 I/O（UIO）、错误栈、日志与常用数据结构。
- 大多数子模块通过 `HITLS_BSL_*` 编译开关控制是否启用。

## 目录结构（按职责）
- `bsl/sal`: System Abstraction Layer，覆盖内存、线程锁、网络、文件、时间、动态库等平台能力的回调适配。
- `bsl/uio`: Unified I/O 层，封装 file/tcp/udp/sctp/mem/buffer 等传输方式的统一读写接口。
- `bsl/err`: 线程级错误栈与错误码管理，支持错误压栈与清理。
- `bsl/log`: 二进制日志接口与版本信息，支持日志级别/类型过滤。
- `bsl/conf`: 配置读取与解析（基于方法表），支持 file/UIO 载入与 section 查询。
- `bsl/pem`: PEM 编解码与 ASN.1 文本封装处理。
- `bsl/base64`: Base64 编解码（支持上下文式处理）。
- `bsl/asn1`: 轻量 ASN.1 编解码工具（Tag/Length/Value 解析）。
- `bsl/tlv`: TLV 编解码工具。
- `bsl/buffer`: 内存缓冲区管理与清理。
- `bsl/list`: 双向链表与遍历控制。
- `bsl/hash`: 通用哈希表（包含默认哈希算法与扩容策略）。
- `bsl/obj`: OID/算法名称到 CID 的映射表与对象查询。
- `bsl/params`: 参数封装与类型安全访问（支持多种数值/指针类型）。
- `bsl/ui`: 用户交互层（提示、读写、校验）。
- `bsl/print`: 统一格式化输出与十六进制打印。
- `bsl/include`: 公共/内部头文件与模块注册信息。
- `bsl/init`: BSL 全局初始化与释放流程。

## 核心模块说明
### 全局初始化（`bsl/init/bsl_init.c`）
- `BSL_GLOBAL_Init()` 负责初始化错误栈系统。
- `BSL_GLOBAL_DeInit()` 释放错误栈与（可选）OID 哈希表。

### SAL 平台抽象（`bsl/sal`）
- 通过 `BSL_SAL_CallBack_Ctrl` 注册/切换回调实现，覆盖内存、线程锁、网络、时间、文件、动态库等能力。
- `sal_mem.c` 统一内存分配/清零/清敏（`BSL_SAL_CleanseData`）与回调接管。
- `sal_net.c` 抽象网络读写、socket 操作与地址结构获取，允许回调替换。
- 具体平台实现位于 `bsl/sal/src/posix/`，由宏条件选择。

### UIO 统一 I/O（`bsl/uio`）
- 以 `BSL_UIO_Method` 为核心，通过函数指针注册读写/控制/创建/销毁回调。
- `BSL_UIO_New/Free/Write/Read/Ctrl` 形成统一接口，支持引用计数。
- 具体实现位于 `uio_file.c`、`uio_tcp.c`、`uio_udp.c`、`uio_sctp.c`、`uio_mem.c`、`uio_buffer.c`。

### 错误与日志（`bsl/err`、`bsl/log`）
- `bsl/err` 维护线程级错误栈（AVL 管理），支持 `BSL_ERR_PushError` 与清理。
- `bsl/log` 提供 binlog 回调与日志级别/类型控制，含版本信息接口。
- 两者通常成对使用：错误入栈同时可记录 binlog。

### 编码与数据格式（`bsl/pem`、`bsl/base64`、`bsl/asn1`、`bsl/tlv`）
- `bsl/pem`: PEM 头尾解析与 Base64 包装/拆解，遵循 RFC 7468 格式。
- `bsl/base64`: Base64 编解码与上下文状态维护。
- `bsl/asn1`: ASN.1 Tag/Length/Value 解析，支持长度校验与基本类型解析。
- `bsl/tlv`: TLV 打包/解析/查找，带长度检查与错误回报。

### 通用容器与对象（`bsl/list`、`bsl/hash`、`bsl/obj`、`bsl/params`、`bsl/buffer`）
- `bsl/list`: 双向链表与最大节点数控制。
- `bsl/hash`: 通用哈希表，支持自定义哈希/匹配与自动扩缩。
- `bsl/obj`: OID、算法名到 CID 的映射表（包含多种算法与证书相关 OID）。
- `bsl/params`: 参数结构体封装，提供类型化 set/get。
- `bsl/buffer`: 缓冲区增长与安全清理。

### UI/打印（`bsl/ui`、`bsl/print`）
- `bsl/ui`: 交互式输入与提示构建，支持验证读写。
- `bsl/print`: 格式化输出、分层缩进与十六进制展示。

## 关键头文件
- `bsl/include/bsl_binlog_id.h`: binlog ID 定义。
- `bsl/include/bsl_bytes.h`: 字节序转换与基础字节工具。
- `bsl/include/bsl_module_list.h`: 模块注册与编译开关定义。
- `bsl/include/bsl_util_internal.h`: 内部通用工具。

## 开发约定
- 避免直接调用系统 API；优先使用 `BSL_SAL_*` 接口。
- 出错时统一使用 `BSL_ERR_PUSH_ERROR`，必要时写入 binlog。
- 统一通过 `BSL_UIO` 承载文件/网络/内存 I/O，避免在上层混用不同 I/O 风格。
- 功能模块尽量小而通用，避免引入业务特化逻辑。
- 头文件引入顺序：系统头 → BSL 头 → 组件头 → 本地头。
