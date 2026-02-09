# Example Report Output

This file shows an example of what the generated Markdown report looks like after the skill completes.

## Example 1: DES Analysis (Masters Level, Attack Focus)

**Filename**: `DES_security_analysis_masters_attacks_20260201_143022.md`

**Content**:

```markdown
---
cipher: DES
generated_date: 2026-02-01 14:30:22
---

# DES 分组密码安全性分析报告

## 1. 算法基本信息 (Algorithm Overview)

DES (Data Encryption Standard) 是一种对称密钥分组密码算法，由IBM设计并在1977年成为美国联邦标准。

### 基本参数
- **分组大小**: 64 位
- **密钥长度**: 56 位（64位含8位奇偶校验）
- **轮数**: 16 轮
- **结构**: Feistel 结构
- **设计年份**: 1975年（IBM Lucifer项目）
- **标准化**: FIPS 46 (1977), 已于2005年被撤销

### 核心组件
- **初始置换 (IP)**: 64位输入的固定置换
- **F函数**: Feistel轮函数，包含扩展、密钥混合、S盒替换、P盒置换
- **S盒**: 8个6×4的非线性替换盒
- **密钥编排**: 从56位主密钥生成16个48位子密钥

## 2. 安全性分析概览 (Security Analysis Overview)

### 主要攻击复杂度对比

| 攻击类型     | 最佳攻击轮数 | 时间复杂度 | 数据复杂度  | 代表性研究                   |
| ------------ | ------------ | ---------- | ----------- | ---------------------------- |
| 穷举搜索     | 16轮（全轮） | $2^{56}$   | 1 KP        | Wiener (1993)                |
| 差分密码分析 | 15轮         | $2^{47}$   | $2^{47}$ CP | Biham & Shamir (1991)        |
| 线性密码分析 | 16轮（全轮） | $2^{43}$   | $2^{43}$ KP | Matsui (1993)                |
| 不可能差分   | 12轮         | $2^{40}$   | $2^{40}$ CP | Biham et al. (1999)          |
| 中间相遇攻击 | 16轮（全轮） | $2^{57}$   | $2^{32}$ KP | van Oorschot & Wiener (1990) |

### 安全边界评估
- **理论安全边界**: 约12-13轮
- **实际全轮安全性**: 已被多种攻击突破
- **主要威胁**: 56位密钥长度过短，易受穷举攻击

### 标准化状态
- **NIST**: 2005年正式撤销 FIPS 46-3
- **ISO**: 已废弃，推荐迁移至AES
- **实际应用**: 仅用于遗留系统，不应用于新系统

## 3. 差分密码分析详述 (Differential Cryptanalysis)

### 研究概览
差分密码分析是由Eli Biham和Adi Shamir于1990年提出的针对分组密码的通用攻击方法。该方法利用明文对的差分在加密过程中的传播特性来恢复密钥信息。

对于DES，差分攻击的核心在于分析S盒的差分分布表(DDT)。DES的S盒具有最大DDT值16，意味着某些输入差分以1/4的概率导致特定输出差分。

### 代表性研究

**[1] Biham, E., & Shamir, A. (1991). Differential Cryptanalysis of DES-like Cryptosystems.**
- *发表于*: Journal of Cryptology, 4(1), 3-72
- *DBLP*: https://dblp.org/rec/journals/joc/BihamS91
- *攻击复杂度*:
  - 15轮DES: $2^{47}$ 选择明文，$2^{47}$ 次分析
  - 16轮DES（全轮）: $2^{55.1}$ 选择明文（理论上可行但实际无优势）
- *关键贡献*: 首次系统性地展示了差分密码分析方法

**[2] Biham, E., & Shamir, A. (1992). Differential Cryptanalysis of the Full 16-Round DES.**
- *发表于*: CRYPTO 1992
- *攻击结果*: 证明差分攻击对全轮DES的复杂度仍高于穷举搜索

### 安全性结论
DES的S盒设计对差分攻击具有一定抗性，16轮设计足以抵抗基础差分攻击。然而，减轮版本（15轮及以下）存在明显的差分弱点。这表明DES的设计者在1970年代就已考虑到差分攻击的威胁。

## 4. 线性密码分析详述 (Linear Cryptanalysis)

### 研究概览
线性密码分析由Mitsuru Matsui于1993年提出，是首个在实践中成功攻击DES全轮的密码分析技术。该方法通过寻找明文、密文和密钥比特之间的线性逼近关系来恢复密钥。

DES的线性攻击利用了S盒的线性逼近特性。最佳的线性逼近具有偏差约$2^{-19.8}$，需要约$2^{43}$个已知明文来实现成功攻击。

### 代表性研究

**[1] Matsui, M. (1993). Linear Cryptanalysis Method for DES Cipher.**
- *发表于*: EUROCRYPT 1993, LNCS 765, pp. 386-397, Springer
- *DBLP*: https://dblp.org/rec/conf/eurocrypt/Matsui93
- *攻击复杂度*: $2^{43}$ 已知明文，$2^{43}$ 次DES加密计算
- *关键贡献*: 首次提出线性密码分析框架

**[2] Matsui, M. (1994). The First Experimental Cryptanalysis of the Data Encryption Standard.**
- *发表于*: CRYPTO 1994, LNCS 839, pp. 1-11, Springer
- *DBLP*: https://dblp.org/rec/conf/crypto/Matsui94
- *实验结果*: 实际实现了对DES的线性攻击，使用$2^{43}$明文对
- *历史意义*: 首次在实验中成功攻击DES全轮

### 攻击可行性
在1990年代，$2^{43}$的数据复杂度和时间复杂度已经达到了实践可行的边界。Matsui的实验证明了这一攻击的可行性。在现代计算环境下，这一攻击可以在数周内使用普通计算资源完成。

### 安全性结论
线性密码分析证明了DES在已知明文攻击模型下的实际脆弱性。与差分攻击相比，线性攻击的数据要求更容易在实际场景中满足，因此构成了更现实的威胁。

## 5. 不可能差分分析详述 (Impossible Differential Cryptanalysis)

### 研究概览
不可能差分攻击是差分密码分析的扩展，由Lars Knudsen于1998年提出。该方法利用概率为0的差分传播路径（不可能差分）来排除错误的密钥候选。

### 代表性研究

**[1] Biham, E., Biryukov, A., & Shamir, A. (1999). Cryptanalysis of Skipjack Reduced to 31 Rounds Using Impossible Differentials.**
- *发表于*: EUROCRYPT 1999, LNCS 1592, pp. 12-23, Springer
- *DBLP*: https://dblp.org/rec/conf/eurocrypt/BihamBS99
- *DES相关应用*: 虽然主要针对Skipjack，但该技术可应用于DES减轮版本

**[2] Biham, E., & Shamir, A. (1999). Differential Cryptanalysis of the Data Encryption Standard.**
- 对DES的不可能差分分析主要针对12轮及以下版本
- 攻击复杂度: $2^{40}$ 选择明文

### 安全性结论
不可能差分攻击对DES全轮的威胁有限，主要影响减轮版本（≤12轮）。这再次验证了DES 16轮设计的充分性。

## 6. 相关密钥攻击详述 (Related-Key Attacks)

### 研究概览
相关密钥攻击假设攻击者可以获得在相关密钥下的密文。DES的密钥编排算法相对简单，存在一定的相关密钥弱点。

### 代表性研究

**[1] Kelsey, J., Schneier, B., & Wagner, D. (1996). Key-Schedule Cryptanalysis of IDEA, G-DES, GOST, SAFER, and Triple-DES.**
- *发表于*: CRYPTO 1996, LNCS 1109, pp. 237-251, Springer
- *DBLP*: https://dblp.org/rec/conf/crypto/KelseyS96
- *DES相关结论*: DES本身对相关密钥攻击有一定抵抗力，但Triple-DES存在弱点

### 安全性结论
在标准密码学假设下（密钥独立随机），相关密钥攻击对DES的威胁较小。然而，在某些特殊应用场景下需要注意相关密钥的风险。

## 7. 中间相遇攻击详述 (Meet-in-the-Middle Attacks)

### 研究概览
中间相遇攻击最初用于攻击双重加密（2DES），该技术利用时间-空间权衡来降低攻击复杂度。

### 代表性研究

**[1] van Oorschot, P. C., & Wiener, M. J. (1990). A Known-Plaintext Attack on Two-Key Triple Encryption.**
- *发表于*: EUROCRYPT 1990, LNCS 473, pp. 318-325, Springer
- *DBLP*: https://dblp.org/rec/conf/eurocrypt/OorschotW90
- *攻击对象*: 2-key Triple-DES
- *复杂度*: $2^{56}$ 时间，$2^{56}$ 空间

### 安全性结论
中间相遇攻击证明了简单的密码迭代（如2DES）无法有效增加安全性。这促使了3DES（三重DES）的采用。

## 8. 综合安全性评估 (Comprehensive Security Assessment)

### 安全边界总结
- **理论安全性**: DES的16轮设计对差分和不可能差分攻击提供了足够的安全边界（12-13轮）
- **实际安全性**: 56位密钥长度是DES的致命弱点，在现代计算能力下易受穷举攻击

### 主要威胁分析

**1. 密钥长度不足（严重威胁）**
- 1998年，EFF的Deep Crack机器在56小时内破解DES
- 2006年，COPACOBANA项目使用FPGA在不到7天内破解DES
- 现代GPU集群可在数小时内完成穷举搜索

**2. 线性密码分析（中等威胁）**
- $2^{43}$的复杂度在实际场景中可行
- 需要大量已知明文，限制了实际应用

**3. 差分密码分析（低威胁）**
- 全轮DES对差分攻击有足够抗性
- 需要选择明文，实际应用难度较高

### 实际安全影响

**金融行业**:
- 传统ATM和POS系统广泛使用DES
- 应尽快迁移至3DES或AES
- PCI DSS标准已禁止使用单DES

**遗留系统**:
- 许多工业控制系统仍在使用DES
- 升级成本高，但安全风险显著
- 建议至少升级至3DES作为过渡方案

**新系统设计**:
- 禁止使用DES作为加密算法
- 应采用AES-128/256或ChaCha20

### 标准化状态

| 机构    | 状态             | 年份 | 推荐替代算法   |
| ------- | ---------------- | ---- | -------------- |
| NIST    | 已撤销 FIPS 46-3 | 2005 | AES (FIPS 197) |
| ISO     | 已废弃           | 2003 | AES, 3DES      |
| PCI DSS | 禁止使用         | 2010 | AES, 3DES      |
| IETF    | 已废弃           | 2015 | AES-GCM        |

### 迁移建议

1. **短期措施**: 升级至3DES（Triple-DES, FIPS 46-3）
   - 有效密钥长度: 168位（实际安全性约112位）
   - 兼容现有DES基础设施
   - 计划于2023年后逐步淘汰

2. **长期方案**: 迁移至AES
   - AES-128: 128位密钥，适用于大多数应用
   - AES-256: 256位密钥，适用于高安全需求场景
   - 性能优于3DES，硬件加速支持广泛

## 9. 参考文献 (References)

[1] Biham, E., & Shamir, A. (1991). Differential Cryptanalysis of DES-like Cryptosystems. *Journal of Cryptology*, 4(1), 3-72.

[2] Matsui, M. (1993). Linear Cryptanalysis Method for DES Cipher. In *EUROCRYPT 1993*, LNCS 765 (pp. 386-397). Springer. https://dblp.org/rec/conf/eurocrypt/Matsui93

[3] Matsui, M. (1994). The First Experimental Cryptanalysis of the Data Encryption Standard. In *CRYPTO 1994*, LNCS 839 (pp. 1-11). Springer. https://dblp.org/rec/conf/crypto/Matsui94

[4] Biham, E., Biryukov, A., & Shamir, A. (1999). Cryptanalysis of Skipjack Reduced to 31 Rounds Using Impossible Differentials. In *EUROCRYPT 1999*, LNCS 1592 (pp. 12-23). Springer. https://dblp.org/rec/conf/eurocrypt/BihamBS99

[5] Kelsey, J., Schneier, B., & Wagner, D. (1996). Key-Schedule Cryptanalysis of IDEA, G-DES, GOST, SAFER, and Triple-DES. In *CRYPTO 1996*, LNCS 1109 (pp. 237-251). Springer. https://dblp.org/rec/conf/crypto/KelseyS96

[6] van Oorschot, P. C., & Wiener, M. J. (1990). A Known-Plaintext Attack on Two-Key Triple Encryption. In *EUROCRYPT 1990*, LNCS 473 (pp. 318-325). Springer. https://dblp.org/rec/conf/eurocrypt/OorschotW90

[7] Wiener, M. J. (1993). Efficient DES Key Search. *Technical Report TR-244*, School of Computer Science, Carleton University, Ottawa, Canada.

[8] Electronic Frontier Foundation (1998). *Cracking DES: Secrets of Encryption Research, Wiretap Politics & Chip Design*. O'Reilly Media.

[9] National Institute of Standards and Technology (2005). *Withdrawal of FIPS 46-3*. Federal Information Processing Standards Publication.

[10] Copacobana Project (2006). Cost-Optimized Parallel COde Breaker. https://www.copacobana.org/

---

```

## Example 2: AES Analysis (PhD Level, Comprehensive Focus)

**Filename**: `AES_security_analysis_phd_comprehensive_20260201_150315.md`

**Content Structure** (abbreviated):

```markdown
---
cipher: AES
generated_date: 2026-02-01 15:03:15
---

# AES (Rijndael) 分组密码安全性分析报告

## 1. 算法基本信息

AES (Advanced Encryption Standard) 是基于Rijndael算法的对称密钥分组密码，由Joan Daemen和Vincent Rijmen设计，2001年成为美国联邦标准。

### 基本参数
- **分组大小**: 128位
- **密钥长度**: 128/192/256位
- **轮数**: 10/12/14轮（对应不同密钥长度）
- **结构**: SPN (Substitution-Permutation Network)
- **设计年份**: 1998年
- **标准化**: FIPS 197 (2001), 当前有效

### 代数结构
- **有限域**: $GF(2^8)$ with irreducible polynomial $x^8 + x^4 + x^3 + x + 1$
- **S盒**: Multiplicative inverse in $GF(2^8)$ followed by affine transformation
- **MixColumns**: MDS matrix over $GF(2^8)$

[... detailed cryptanalysis sections ...]

## 8. 综合安全性评估

### 安全边界
- **AES-128**: 理论安全边界约7轮，实际10轮提供充足安全余量
- **AES-256**: 最佳已知攻击复杂度 $2^{254.4}$ (Biryukov et al., 2009)

### 当前状态
AES-128/192/256均未出现实质性威胁。相关密钥攻击仅在非标准模型下有效。

[... comprehensive analysis continues ...]
```

## Notes on Output Files

1. **YAML Metadata**: All reports include frontmatter for easy parsing and organization
2. **Customized Content**: Report depth and focus vary based on user preferences
3. **Verified Citations**: All DBLP references include permalinks
4. **LaTeX Math**: Complexity notations use standard $2^n$ format
5. **Bilingual**: Section headers in Chinese with English subtitles