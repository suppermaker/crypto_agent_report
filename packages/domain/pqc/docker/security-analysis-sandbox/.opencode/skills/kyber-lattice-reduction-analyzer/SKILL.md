---
name: kyber-lattice-reduction-analyzer
description: 分析用户提供的Kyber/ML-KEM密码算法参数，将其归约为模块格基问题（BDD/USVP/Primal-Dual/SIS），生成Python代码基于lattice-estimator计算经典/量子比特安全性，执行并返回格基攻击安全性分析报告。
---

# 密码算法格基归约与安全性分析 (Kyber/ML-KEM 专用)

本Skill用于处理基于**模块学习有错码（Module-LWE）**的Kyber/ML-KEM算法（NIST FIPS 203标准，NIST 8413文档），通过lattice-estimator工具进行标准化的安全性评估。

## 处理流程 (Process)

1. **算法识别与参数确认 (Algorithm Identification)**：
   * **识别变体**：根据用户输入确定具体Kyber变体（Kyber-512/768/1024 或 ML-KEM-512/768/1024）
   * **参数确认**：使用lattice-estimator预定义的方案对象，避免手动参数构造
     - `schemes.Kyber512` → ML-KEM-512 (NIST Level 1)
     - `schemes.Kyber768` → ML-KEM-768 (NIST Level 3)  
     - `schemes.Kyber1024` → ML-KEM-1024 (NIST Level 5)
   * **NIST映射**：明确对应NIST安全级别和阈值要求

2. **环境检测与依赖验证 (Environment Validation)**：
   * **SageMath检测**：验证`sage`命令可用性
   * **lattice-estimator验证**：测试模块导入和基本功能
   * **错误处理**：提供清晰的安装指导和故障排除

3. **标准化安全性评估 (Standardized Security Estimation)**：
   * **完整评估**：使用`LWE.estimate(scheme)`执行全面攻击向量分析
   * **攻击向量覆盖**：包括BKW、USVP、BDD、Dual、Dual Hybrid等所有支持的攻击
   * **精确结果提取**：解析每个攻击向量的实际安全性（rop值的log2）

4. **NIST合规性分析与报告 (NIST Compliance Reporting)**：
   * **最弱攻击识别**：找出所有攻击向量中的最小安全性值
   * **合规性判定**：对比NIST安全阈值（Level 1: ≥128, Level 3: ≥192, Level 5: ≥256）
   * **详细报告生成**：包含完整的攻击结果表格和合规性结论，按照模板格式生成md文档输出，报告里的所有数据必须基于实际运行的评估结果，并与NIST官方声明值进行对比

## NIST FIPS 203 标准要求

根据NIST官方文档，Kyber/ML-KEM的安全性评估必须：

- 使用**完整评估模式**（而非rough估计）
- 考虑**所有已知有效攻击向量**
- 基于**经典计算安全性**进行NIST合规性判定
- 报告**最弱攻击向量**的安全性作为最终安全强度

## 实际lattice-estimator输出格式

### Kyber-512 (ML-KEM-512) 完整评估结果：
```
bkw                  :: rop: ≈2^178.8, m: ≈2^166.8, mem: ≈2^167.8, b: 14, t1: 0, t2: 16, ℓ: 13, #cod: 448, #top: 0, #test: 64, tag: coded-bkw
usvp                 :: rop: ≈2^143.8, red: ≈2^143.8, δ: 1.003941, β: 406, d: 998, tag: usvp
bdd                  :: rop: ≈2^140.2, red: ≈2^139.1, svp: ≈2^139.3, β: 389, η: 422, d: 1005, tag: bdd
dual                 :: rop: ≈2^149.9, mem: ≈2^97.1, m: 512, β: 424, d: 1024, ↻: 1, tag: dual
dual_hybrid          :: rop: ≈2^139.7, red: ≈2^139.5, guess: ≈2^135.9, β: 387, p: 5, ζ: 0, t: 50, β': 391, N: ≈2^81.1, m: 512
```

**最弱攻击**: Dual Hybrid (139.7比特) → **满足NIST Level 1 (≥128比特)**

### Kyber-768 (ML-KEM-768) 完整评估结果：
```
bkw                  :: rop: ≈2^238.3, m: ≈2^225.5, mem: ≈2^226.5, b: 19, t1: 1, t2: 17, ℓ: 18, #cod: 653, #top: 1, #test: 95, tag: coded-bkw
usvp                 :: rop: ≈2^204.9, red: ≈2^204.9, δ: 1.002902, β: 624, d: 1427, tag: usvp
bdd                  :: rop: ≈2^201.0, red: ≈2^199.9, svp: ≈2^200.0, β: 606, η: 640, d: 1420, tag: bdd
dual                 :: rop: ≈2^214.3, mem: ≈2^142.8, m: 724, β: 654, d: 1492, ↻: 1, tag: dual
dual_hybrid          :: rop: ≈2^196.4, red: ≈2^196.4, guess: ≈2^185.8, β: 589, p: 4, ζ: 20, t: 60, β': 583, N: ≈2^119.8, m: 768
```

**最弱攻击**: Dual Hybrid (196.4比特) → **满足NIST Level 3 (≥192比特)**

### Kyber-1024 (ML-KEM-1024) 完整评估结果：
```
bkw                  :: rop: ≈2^368.5, m: ≈2^352.5, mem: ≈2^353.5, b: 18, t1: 0, t2: 20, ℓ: 17, #cod: 896, #top: 0, #test: 128, tag: coded-bkw
usvp                 :: rop: ≈2^268.2, red: ≈2^268.2, δ: 1.002755, β: 828, d: 1998, tag: usvp
bdd                  :: rop: ≈2^266.8, red: ≈2^265.3, svp: ≈2^265.5, β: 809, η: 849, d: 2005, tag: bdd
dual                 :: rop: ≈2^279.9, mem: ≈2^186.4, m: 1024, β: 854, d: 2048, ↻: 1, tag: dual
dual_hybrid          :: rop: ≈2^262.3, red: ≈2^261.9, guess: ≈2^260.3, β: 823, p: 4, ζ: 0, t: 120, β': 804, N: ≈2^165.9, m: 1024
```

**最弱攻击**: Dual Hybrid (262.3比特) → **满足NIST Level 5 (≥256比特)**

## 代码实现规范

### 正确的API调用方式：
```python
#!/usr/bin/env sage -python
from estimator import schemes, LWE

# 获取完整安全性评估
result = LWE.estimate(schemes.Kyber512)

# 提取最弱攻击安全性
min_security = min(attack['rop'].log2() for attack in result.values() if 'rop' in attack)
```

### 错误的API调用方式（避免使用）：
```python
# ❌ 不要手动构造参数
bdd.estimate(n=512, q=3329, beta=45, ...) 

# ❌ 不要使用rough估计进行NIST合规性判定
LWE.estimate.rough(schemes.Kyber512)
```

# Kyber/ML-KEM 安全性评估报告模板

## 输出要求

**报告必须采用表格与文字描述穿插的形式**，创建一份看起来像完整专业报告的文档。所有数据必须来自lattice-estimator的实际完整评估结果（非rough estimate），并与NIST官方声明值进行对比。

### 报告结构要求

报告必须包含以下所有表格和相应的文字描述，每个章节都必须包含相关的表格和由AI根据上下文信息及NIST官方文档生成的文字描述：

#### 1. 执行摘要与合规性评估
- **必须包含合规性判定表**
- **必须包含解密失败概率表**
- 提供基于NIST FIPS 203标准的安全性结论
- 解释安全裕度的意义和影响
- 必须包含解密失败概率分析：基于NIST FIPS 203标准中规定的解密失败概率要求（≤ 2⁻¹²⁸）

#### 2. 对比分析
- **必须包含对比表（以ML-KEM-512为例）**
- **必须包含参数对比表（以ML-KEM-512为例）**
- 包含解密失败概率表中的官方声明值与实测值对比分析
- 分析实测结果与NIST声明值的差异原因
- 讨论这种差异对实际部署的影响
- 包含解密失败概率的实际测量值或理论计算值

#### 3. 各攻击向量详细分析
- **必须包含攻击向量详细参数表（以ML-KEM-512为例）**
- 深入分析最弱攻击向量的技术细节
- 比较不同攻击策略的效率和资源需求
- 分析解密失败概率对各攻击向量的影响

#### 4. 安全性结论与部署建议
- 总结整体安全性评估结果
- 提供具体的部署建议和应用场景
- 讨论长期安全性和未来风险

### 表格格式要求

所有表格必须包含以下数据，使用实际lattice-estimator运行结果填充占位符：

#### 合规性判定表
| 算法实例 | 声明级别 | 最弱攻击类型 | 最弱攻击安全强度(比特) | NIST阈值(比特) | 安全裕度(比特) | 合规性判定 |
|----------|----------|--------------|------------------------|----------------|----------------|------------|
| ML-KEM-512 | Level 1 | {attack_512} | {measured_512} | ≥128 | {margin_512} | {compliance_512} |

#### 对比表（以ML-KEM-512为例）
| Candidate   | Claimed Security | 实测最弱安全强度  | 安全强度提升 | 实测攻击门计数 | 实测攻击内存 |
|-------------|------------------|------------------|--------------|----------------|--------------|
| KYBER512    | Level 1          | {measured_512}   | {diff_512}   | {gates_512}    | {mem_512}    |

#### 参数对比表（以ML-KEM-512为例）
| 参数类型 | NIST官方声明值 | 实测评估结果 | 差异 | 差异百分比 |
|----------|----------------|--------------|------|------------|
| 安全强度 | {nist_claimed_512} bits | {measured_512} bits | {diff_512} | {pct_512}% |
| 门计数 | 2^{nist_gates_exp_512} | 2^{gates_512} | {gate_diff_512} | {gate_pct_512}% |
| 内存需求 | 2^{nist_mem_exp_512} | 2^{mem_512} | {mem_diff_512} | {mem_pct_512}% |

#### 攻击向量详细参数表（以ML-KEM-512为例）
| 攻击类型 | 经典安全强度(比特) | 核心参数 | 内存需求(比特) |
|----------|--------------------|----------|----------------|
| BKW | {bkw_512} | {bkw_params_512} | {bkw_mem_512} |
| USVP | {usvp_512} | {usvp_params_512} | {usvp_mem_512} |
| BDD | {bdd_512} | {bdd_params_512} | {bdd_mem_512} |
| Dual | {dual_512} | {dual_params_512} | {dual_mem_512} |
| Dual Hybrid | {dual_hybrid_512} | {dual_hybrid_params_512} | {dual_hybrid_mem_512} |

#### 解密失败概率表（以ML-KEM-512为例）
| 算法实例 | NIST FIPS 203要求 | 实测/理论解密失败概率 | 差异分析 | 合规性判定 |
|----------|-------------------|----------------------|----------|------------|
| ML-KEM-512 | ≤ 2⁻¹²⁸ | {decryption_failure_prob_512} | {decryption_failure_diff_512} | {decryption_compliance_512} |

### 文字描述要求

- **必须由AI根据实际评估结果和NIST官方文档自动生成**，不得直接从模板中复制固定文本
- **必须结合具体数值进行深入分析**，解释技术含义和实际影响
- **必须引用NIST相关标准和指导文件**（如FIPS 203、NIST IR 8413、SP 800-208等）
- **必须提供有深度的技术见解**，而非简单的数值重复

## 数据填充要求

1. **所有占位符**（如`{measured_512}`、`{attack_512}`等）必须用实际lattice-estimator运行结果填充
2. **必须使用完整评估模式**：`LWE.estimate(scheme)`，禁止使用`LWE.estimate.rough()`
3. **必须基于经典计算安全性**进行NIST合规性判定
4. **所有数值必须精确到小数点后1位**
5. **百分比计算必须准确**
6. **解密失败概率必须使用具体数值**：
   - **实测/理论值**：必须使用实际测量或理论计算得出的具体数值
   - **禁止使用模糊描述**：不得使用"符合要求"、"满足标准"等模糊表述，必须提供具体数值
7. **所有安全强度值必须精确到小数点后1位**，包括解密失败概率的指数部分

## 禁止行为

- ❌ 使用理论估算值或rough estimate结果
- ❌ 忽略与NIST官方声明值的对比
- ❌ 缺少任何一个必需表格（包括合规性判定表、参数对比总表、攻击向量详细参数表、解密失败概率表）
- ❌ 手动构造参数而非使用预定义方案对象
- ❌ 忽略解密失败概率分析或未验证其是否满足NIST FIPS 203要求
- ❌ 在解密失败概率表中使用模糊描述而非具体数值
- ❌ 未提供NIST官方声明的具体数值和实测/理论的具体数值

## 允许的自由发挥内容

- 背景介绍和技术原理说明
- 攻击路径和归约技术分析
- 安全建议和部署指导
- 未来安全展望和风险评估
- 与其他后量子算法的比较
- 量子计算威胁分析（如果适用）

最终报告应根据实际评估结果和上下文，自动生成有深度、有见解的解释性内容，但**所有表格必须严格按照上述格式存在并填入真实数据**。

## 执行要求

1. **必须在SageMath环境中执行**：使用`sage script.py`命令
2. **必须使用完整评估**：调用`LWE.estimate()`而非`LWE.estimate.rough()`
3. **必须报告所有攻击向量**：不能只报告部分结果
4. **必须基于经典安全性**：NIST合规性判定使用经典计算安全性，不考虑量子加速
5. **必须使用实测数据**：报告中的所有数值（安全强度、门计数、内存需求等数据）必须来自lattice-estimator的实际运行结果，不得使用官方声明值或理论估算值
6. **必须进行对比分析**：所有实测结果必须与NIST官方声明值进行对比，突出实际安全性的差异

## 增强的验证与可重现性要求

### 强制验证步骤：
1. **参数验证**：确认方案参数与官方NIST FIPS 203规范完全匹配
2. **工具版本记录**：记录精确的lattice-estimator和SageMath版本
3. **可重现性检查**：最少执行3次评估以验证结果一致性  
4. **交叉验证**：当可用时，与替代估算工具的结果进行比较
5. **边界测试**：验证NIST阈值边界附近的结果（±5比特）

### 可重现性所需元数据：
- lattice-estimator版本：`estimator.__version__`
- SageMath版本：`sage --version`  
- Python环境：`python --version`
- 系统架构：CPU/RAM规格
- 执行时间戳：ISO 8601格式

## 故障排除

如果遇到环境问题：
```bash
# 验证SageMath安装
which sage

# 验证lattice-estimator可用性  
sage -c "from estimator import schemes, LWE; print('OK')"

# 如果不可用，参考官方安装指南：
# https://github.com/malb/lattice-estimator
```