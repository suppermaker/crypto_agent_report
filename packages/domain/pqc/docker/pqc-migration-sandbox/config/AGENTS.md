# config Agent 指南

本文件面向在 `config/` 目录下进行开发和维护的智能编程工具，说明构建配置的组织方式、特性开关体系和宏派生规则。`config/` 的改动会影响整个仓库的编译组成与功能启用。

## 目录定位
- `config/` 提供 `configure.py` 与 CMake 使用的特性定义、编译参数预设与交叉编译工具链。
- 主要职责：描述“功能选项 -> 宏定义 -> 构建结果”的规则与依赖关系。

## 目录结构
- `config/json`: 特性树、编译参数与完整选项集合。
  - `feature.json`: 功能树（库级/模块级/特性级），包含 `deps` 依赖与 `opts` 可选组合。
  - `compile.json`: 编译与链接参数预设（按编译器/链接器/平台分组）。
  - `complete_options.json`: `configure.py` 识别的完整选项集合。
  - `CMVP/*`、`STM32F4/*`: 平台/合规场景的特定配置组合。
- `config/macro_config`: 配置宏派生与依赖检查。
  - `hitls_build.h`: 构建宏入口，按层级引入配置与检查。
  - `hitls_config_layer_bsl.h` / `hitls_config_layer_crypto.h` / `hitls_config_layer_pki.h` / `hitls_config_layer_tls.h`: 派生规则。
  - `hitls_config_check.h`: 编译期依赖校验（例如 TLS cipher suite 与 crypto 能力匹配）。
- `config/toolchain`: CMake 工具链文件（交叉编译与平台参数）。

## 配置链路（高层流程）
1. `configure.py` 读取 `config/json/*.json`，解析特性树与编译参数。
2. 生成构建期宏与配置头（由 CMake 引入）。
3. `hitls_build.h` 统一引入分层宏与 `hitls_config_check.h` 检查。
4. 编译阶段由宏控制模块代码的编译与裁剪。

## 关键配置文件说明
### `config/json/feature.json`
- 以库为单位（如 `hitls_bsl`、`hitls_crypto`）定义功能树。
- 支持 `deps`（强依赖）与 `opts`（可选组合）表达复杂关系。
- 例如：
  - BSL 中 `uio_*` 依赖 `uio_plt` 和 `sal_net/sal_file`。
  - Crypto 中 `mac/kdf/drbg` 等依赖 `hmac/params` 等基础能力。

### `config/json/compile.json`
- 预设编译/链接 flags，按 `common`/`gcc`/`clang`/`apple-clang` 分类。
- `linkFlag` 按 `gnu-ld`/`lld`/`ld64` 等链接器区分。
- `systemDefines` 提供不同平台的宏扩展。

### `config/json/complete_options.json`
- `configure.py` 可识别的完整参数清单，包含语言标准、警告、优化、安全、体系结构等选项集合。

### `config/macro_config/hitls_build.h`
- 编译期宏入口，按是否启用 `HITLS_TLS`/`HITLS_PKI`/`HITLS_CRYPTO` 引入层级宏。
- `HITLS_NO_CONFIG_CHECK` 未定义时启用 `hitls_config_check.h` 的依赖校验。
- 当启用 `HITLS_CRYPTO_PROVIDER` 且设置 `HITLS_CONFIG_FILE` 时，自动包含外部配置头。

### `config/macro_config/hitls_config_layer_*.h`
- 描述宏派生规则，解决“父子特性”“依赖特性”与“反向派生”的一致性。
- 例如：
  - BSL：`HITLS_BSL_UIO` 会派生出 `HITLS_BSL_UIO_PLT` 与各子传输；`HITLS_BSL_UIO_MEM` 会派生 `HITLS_BSL_SAL_MEM` 与 `HITLS_BSL_BUFFER`。
  - Crypto：KDF/DRBG/MAC 等功能会自动拉起必备的 hash/HMAC/params 依赖。
  - PKI：`PKCS12`、`X509`、`CMS` 等功能会触发证书与密钥编解码相关宏。
  - TLS：协议版本、host 角色、provider/callback 与 feature 组合会触发对应宏集合。

### `config/macro_config/hitls_config_check.h`
- 在编译期对“功能组合合法性”进行强校验。
- 例如：TLS cipher suite 是否具备相应的 `SHA/AES/GCM/RSA/ECDH` 能力。

## 开发约定
- 新增特性时：
  1) 在 `feature.json` 中补充节点与依赖；
  2) 必要时在 `hitls_config_layer_*.h` 增加派生规则；
  3) 在 `complete_options.json` 补全配置入口；
  4) 对特性组合的约束写入 `hitls_config_check.h`。
- JSON 结构需保持稳定，`configure.py` 依赖字段名与层级结构。
- 工具链文件仅描述编译/链接/系统根目录等，不引入业务逻辑。
