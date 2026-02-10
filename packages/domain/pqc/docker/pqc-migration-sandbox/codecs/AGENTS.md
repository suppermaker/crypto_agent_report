# codecs Agent 指南

本文件面向在 `codecs/` 目录下进行开发和维护的智能编程工具，说明编解码相关的实现结构、Provider 交互与解码链路。该目录主要服务于 crypto 的 Provider 解码框架，当前以解码器（decoder）为核心。

## 目录定位
- `codecs/` 提供基于 Provider 的解码器上下文与解码链路构建逻辑。
- 仅在同时启用 `HITLS_CRYPTO_CODECS` 与 `HITLS_CRYPTO_PROVIDER` 时参与编译。

## 目录结构
- `codecs/src/decode.c`: 解码器上下文创建、方法表绑定、参数设置与释放。
- `codecs/src/decode_chain.c`: 解码器池与解码路径管理（多步解码链）。
- `codecs/include/decode_local.h`: 内部结构体与状态机定义。

## 核心流程概览
### 解码器上下文创建
- `CRYPT_DECODE_ProviderNewCtx` 通过 `CRYPT_EAL_ProviderGetFuncsAndMgrCtx` 获取 Provider 的 decoder 方法表与管理上下文。
- `CRYPT_DECODE_NewDecoderCtxByMethod` 绑定方法表并创建 decoderCtx，初始化 `inFormat/inType/outFormat/outType` 等属性。
- `CRYPT_DECODE_ParseDecoderAttr` 解析 attribute 字符串（`inFormat=...`、`inType=...`、`outFormat=...`、`outType=...`）。

### 解码器方法表
- `decode.c` 中 `SetDecoderMethod` 将 Provider 提供的 `CRYPT_EAL_Func` 列表映射为 `CRYPT_DECODER_Method`：
  - `newCtx`/`setParam`/`getParam`
  - `decode`
  - `freeOutData`/`freeCtx`
- 通过 `ctx->method` 统一调用 Provider 实现。

### 解码链路与池
- `decode_chain.c` 中 `CRYPT_DECODE_PoolNewCtx` 创建 decoder 池与解码路径链表。
- `CRYPT_DECODE_PoolCtrl` 支持设置目标类型/格式与输出释放策略。
- `CRYPT_DECODER_Node` 记录输入/输出数据与当前 decoderCtx，形成多步解码路径。

## 关键结构
- `CRYPT_DECODER_Ctx`：单个解码器实例，含方法表、属性与 Provider 管理上下文。
- `CRYPT_DECODER_PoolCtx`：解码器池与解码路径的管理对象。
- `CRYPT_DECODER_Node`：解码链中的节点，记录输入/输出与 decoderCtx。
- 状态机：`CRYPT_DECODER_STATE_UNTRIED/TRING/TRIED/SUCCESS`。

## 开发约定
- 任何 Provider 解码调用必须通过 `CRYPT_DECODER_Method`，避免直接调用实现函数。
- 属性字符串解析需保持 `inFormat/inType/outFormat/outType` 约定。
- 参数通过 `BSL_Param` 传递，统一使用 `CRYPT_PARAM_*` 定义。
- 内存分配/释放使用 `BSL_SAL_*`，错误上报使用 `BSL_ERR_PUSH_ERROR` 与 `CRYPT_*` 错误码。
- 解码链条节点必须在失败路径上正确释放输出数据（`freeOutData`）。
