# pki Agent 指南

本文件面向在 `pki/` 目录下进行开发和维护的智能编程工具，说明 PKI 子模块结构、X.509 解析/生成/验证流程以及编码约定。`pki/` 通过 `include/pki` 对外提供接口，被 TLS/apps 等上层调用。

## 目录定位
- `pki/` 实现证书/CRL/CSR 的解析与生成、证书链验证、PKCS#12 与 CMS 等功能。
- 依赖 BSL 的 ASN.1/对象/OID/日志能力与 crypto 的密钥/摘要接口。

## 目录结构（按模块）
- `pki/x509_common`: X.509 共享结构与解析工具（ASN.1 解析、名字处理、扩展解析）。
- `pki/x509_cert`: 证书解析与生成（TBS、签名、扩展）。
- `pki/x509_crl`: CRL 解析与生成。
- `pki/x509_csr`: CSR 解析与生成（PKCS#10）。
- `pki/x509_verify`: 证书链验证与策略检查。
- `pki/pkcs12`: PKCS#12 解析/生成与 bag 处理。
- `pki/cms`: CMS 结构解析与编码（SignedData/DigestInfo 等）。
- `pki/print`: PKI 打印与输出辅助。

## 核心流程概览
### X.509 解析/生成
- 统一使用 ASN.1 模板表（`g_certTempl`/`g_crlTempl`/`g_csrTempl`）解析结构。
- `x509_common` 提供：
  - `HITLS_X509_ParseTbsRawData` 提取 TBS 数据。
  - `HITLS_X509_ParseSignAlgInfo` 解析签名算法与参数（含 RSA-PSS）。
  - 名字字段解析、标准化与大小写/空白规整。
- `x509_cert`/`x509_crl`/`x509_csr` 完成对象创建、引用计数与释放、扩展解析与编码。

### 证书链验证
- `pki/x509_verify` 负责链构建与校验流程、错误回调与策略判断。
- 支持 `HITLS_X509_StoreCtx` 持有 CA、CRL 与验证参数。
- hostname 校验遵循 RFC6125/RFC9525 规则（CN/SAN 优先级与通配符策略）。

### PKCS#12
- `pki/pkcs12` 负责 PFX/SafeBag/MacData 等结构的 ASN.1 解析与封装。
- common bag 解析后转为证书/CRL/密钥对象。

### CMS
- `pki/cms` 处理 ContentInfo/DigestInfo/SignedData 等结构的解析与编码。
- 提供与证书/密钥联动的签名校验路径。

## 关键文件与职责
- `pki/x509_common/src/hitls_x509_common.c`: X.509 公共解析逻辑与名称处理。
- `pki/x509_common/src/hitls_x509_ext.c`: 证书扩展解析（KeyUsage、BasicConstraints、SAN 等）。
- `pki/x509_cert/src/hitls_x509_cert.c`: 证书解析/生成及对象生命周期管理。
- `pki/x509_crl/src/hitls_x509_crl.c`: CRL 模板解析与结构创建。
- `pki/x509_csr/src/hitls_x509_csr.c`: CSR 解析、对象生成与 Provider 解码公钥。
- `pki/x509_verify/src/hitls_x509_verify.c`: 链验证、回调与比较/匹配逻辑。
- `pki/pkcs12/src/hitls_pkcs12_common.c`: PKCS#12 核心结构解析与转换。
- `pki/cms/src/hitls_cms_common.c`: CMS ContentInfo/DigestInfo 编解码。

## 开发约定
- 解析与验证分离：解析严格但不做破坏性修改，验证逻辑集中在 verify 模块。
- 参数与长度必校验，统一返回 `hitls_pki_errno.h` 错误码，并使用 `BSL_ERR_PUSH_ERROR` 上报。
- X.509 名字/扩展等共享逻辑必须复用 `x509_common`，避免重复实现。
- 释放路径严格遵循引用计数与安全清理。

## 常见扩展点
- 新增扩展解析：在 `pki/x509_common/src/hitls_x509_ext.c` 中追加解析逻辑与标志位。
- 新增证书/CSR 字段：更新 ASN.1 模板与解析流程。
- 新增 CMS/PKCS12 类型：扩展对应模板与 bag/ContentInfo 分派。
