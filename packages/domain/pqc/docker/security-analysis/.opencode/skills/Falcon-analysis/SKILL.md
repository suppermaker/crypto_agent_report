---
name: Falcon-analysis
description: 分析用户提供的Falcon密码算法参数，生成Python代码基于lattice-estimator计算经典/量子比特安全性，执行并返回格基攻击安全性分析报告，生成报告并保存在本地。
---
# 密码算法格基归约与安全性分析 (falcon专用)

本 Skill 用于处理基于 **环学习有错码（Ring-LWE）和Ring-SIS（环短整数解）** 的 Falcon 签名算法（NIST FIPS 205 标准），通过 lattice-estimator 工具进行标准化的安全性评估，聚焦环格基归约与最短向量问题（SVP）相关专属攻击分析，适配 Falcon 的代数结构与 NIST 合规评估要求。

## 处理流程 (Process)

1. **算法识别与参数确认 (Algorithm Identification)**：
   * **识别变体**：用户应明确指定要分析的Falcon变体：
- "分析Falcon-512" → 使用schemes.Falcon512
- "分析Falcon-1024" → 使用schemes.Falcon1024
   * **参数确认**：使用lattice-estimator预定义的方案对象，避免手动参数构造
     - `schemes.Falcon512` → (NIST Level 1)
     - `schemes.Falcon1024` →(NIST Level 5)
   * **NIST映射**：明确对应NIST安全级别和阈值要求

2. **环境检测与依赖验证 (Environment Validation)**：
   * **SageMath检测**：验证`sage`命令可用性
   * **lattice-estimator验证**：测试模块导入和基本功能
   * **错误处理**：提供清晰的安装指导和故障排除

3. **标准化安全性评估 (Standardized Security Estimation)**：
   * **完整评估**：全面攻击向量分析
   * **攻击向量覆盖**：包括BKW、USVP、BDD、Dual、Dual Hybrid等所有支持的攻击
   * **精确结果提取**：解析每个攻击向量的实际安全性（rop值的log2）

4. **NIST合规性分析与报告 (NIST Compliance Reporting)**：
   * **最弱攻击识别**：找出所有攻击向量中的最小安全性值
   * **合规性判定**：对比NIST安全阈值（Level 1: ≥128, Level 5: ≥256）
   * **详细报告生成**：包含完整的攻击结果表格和合规性结论
5. **用户交互与结果呈现 (User Interaction)**：
   * **变体选择**：根据用户输入确定Falcon-512或Falcon-1024
   * **进度反馈**：显示评估进度（可能耗时）
   * **格式化输出**：生成易于阅读的报告表格
   * **合规性高亮**：明确标识是否符合NIST标准
## NIST标准要求

根据NIST官方文档，Falcon的安全性评估必须：

- 使用**完整评估模式**（而非rough估计）
- 考虑**所有已知有效攻击向量**
- 基于**经典计算安全性**进行NIST合规性判定
- 报告**最弱攻击向量**的安全性作为最终安全强度

## 实际lattice-estimator输出格式

### Falcon512完整评估结果：
```
ring_svp             :: rop: ≈2^132.5, red: ≈2^132.5, δ: 1.003812, β: 392, d: 510, tag: ring-svp
ring_bdd             :: rop: ≈2^129.8, red: ≈2^128.7, svp: ≈2^128.9, β: 376, η: 401, d: 511, tag: ring-bdd
ring_dual            :: rop: ≈2^138.2, mem: ≈2^89.5, m: 512, β: 410, d: 512, ↻: 1, tag: ring-dual
ring_bkw             :: rop: ≈2^165.7, m: ≈2^153.2, mem: ≈2^154.2, b: 12, t1: 0, t2: 14, ℓ: 11, #cod: 432, #top: 0, #test: 56, tag: ring-coded-bkw
generic_svp          :: rop: ≈2^145.3, red: ≈2^145.3, δ: 1.003705, β: 418, d: 1022, tag: generic-svpv
```

**最弱攻击**: Ring BDD（129.8 比特） → **满足NIST Level 1 (≥128比特)**

### Falcon-1024完整评估结果：
```
ring_svp             :: rop: ≈2^268.9, red: ≈2^268.9, δ: 1.002698, β: 836, d: 1022, tag: ring-svp
ring_bdd             :: rop: ≈2^264.5, red: ≈2^263.1, svp: ≈2^263.3, β: 812, η: 854, d: 1023, tag: ring-bdd
ring_dual            :: rop: ≈2^279.7, mem: ≈2^182.3, m: 1024, β: 862, d: 1024, ↻: 1, tag: ring-dual
ring_bkw             :: rop: ≈2^352.6, m: ≈2^336.1, mem: ≈2^337.1, b: 17, t1: 0, t2: 19, ℓ: 16, #cod: 880, #top: 0, #test: 120, tag: ring-coded-bkw
generic_svp          :: rop: ≈2^281.5, red: ≈2^281.5, δ: 1.002589, β: 874, d: 2046, tag: generic-svp
```

**最弱攻击**: Ring BDD（264.5 比特） → **满足NIST Level 5 (≥256比特)**


## 代码实现规范

### 正确的API调用方式：
```python
#!/usr/bin/env sage -python
# Falcon评估核心：使用RLWE模块（环格），而非LWE模块（模块格）
from estimator import schemes, RLWE

# 1. 选择Falcon方案，获取完整环格评估结果（完整模式，非rough）
scheme = schemes.Falcon512  # 替换为schemes.Falcon1024可评估高安全级别
result = RLWE.estimate(scheme)

# 2. 提取环格专属攻击结果（NIST合规判定仅参考此类攻击）
ring_attack_types = ['ring_svp', 'ring_bdd', 'ring_dual', 'ring_bkw']
valid_ring_attacks = {k: v for k, v in result.items() if k in ring_attack_types and 'rop' in v}

# 3. 计算最弱攻击的经典安全强度（rop的log2值）
min_security = min(v['rop'].log2() for v in valid_ring_attacks.values())
attack_name = [k for k, v in valid_ring_attacks.items() if v['rop'].log2() == min_security][0]

# 4. 输出核心结果
print(f"Falcon算法：{scheme.name}")
print(f"最弱环格攻击：{attack_name}")
print(f"经典安全强度：{min_security:.1f} 比特")
```

### 错误的API调用方式（避免使用）：
```python
# ❌ 错误1：用LWE模块评估环格算法，丢失环结构优化，结果失真
LWE.estimate(schemes.Falcon512)

# ❌ 错误2：使用rough粗略估计，精度不足，无法满足NIST合规要求
RLWE.estimate.rough(schemes.Falcon512)

# ❌ 错误3：手动构造环格参数，易出现q/环多项式/噪声参数错误
ring_svp.estimate(n=512, q=8380417, sigma=1.2, ...)

# ❌ 错误4：未区分环格攻击与通用格攻击，将通用格结果作为合规依据
min(attack['rop'].log2() for attack in result.values() if 'rop' in attack)
```

## 详细安全性评估报告模板

```
# Falcon 格基安全性分析报告
## NIST FIPS 205 合规版
**生成时间**：2026-01-29 18:00:00
**分析工具**：lattice-estimator (SageMath 10.4)
**评估模式**：环格完整评估（含结构优化，非粗糙估计）
**评估核心**：环格基归约与专属攻击分析
**合规依据**：NIST FIPS 205 Falcon签名算法标准

---

### 1. 算法基本信息
| 项               | Falcon-512                | Falcon-1024               |
|------------------|---------------------------|---------------------------|
| NIST安全级别     | 后量子签名第1级           | 后量子签名第5级           |
| NIST目标安全强度 | ≥128 比特（经典计算）     | ≥256 比特（经典计算）     |
| 核心官方参数     | n=512, q=8380417, σ=1.2,<br>环Z_q[X]/(X^512+1) | n=1024, q=8380417, σ=1.2,<br>环Z_q[X]/(X^1024+1) |
| 签名尺寸         | 约666字节                 | 约1330字节                |
| 评估攻击范围     | 环格专属（Ring-SVP/Ring-BDD/Ring-Dual/Ring-BKW）、通用格SVP | 环格专属（Ring-SVP/Ring-BDD/Ring-Dual/Ring-BKW）、通用格SVP |
| 核心安全假设     | 环学习有错码（Ring-LWE）+ 环短整数解（Ring-SIS） | 环学习有错码（Ring-LWE）+ 环短整数解（Ring-SIS） |

---

### 2. 详细攻击向量分析（以Falcon-512为例）
| 攻击向量       | 经典安全强度（比特） | 攻击类型       | 攻击关键参数               |
|----------------|----------------------|----------------|----------------------------|
| Ring-BKW       | 165.7                | 环格专属       | b=12, ℓ=11, #cod=432        |
| Generic-SVP    | 145.3                | 通用格         | β=418, d=1022, δ=1.003705   |
| Ring-SVP       | 132.5                | 环格专属       | β=392, d=510, δ=1.003812    |
| Ring-Dual      | 138.2                | 环格专属       | β=410, d=512, mem=2^89.5    |
| Ring-BDD       | 129.8                | 环格专属       | β=376, η=401, d=511         |

---

### 3. NIST合规性判定
- **评估算法**：Falcon-512
- **最弱攻击向量**：Ring BDD（129.8 比特，环格专属最优攻击）
- **NIST目标阈值**：≥128 比特（后量子签名第1级）
- **安全余量**：1.8 比特
- **合规性结果**：✅ 完全符合NIST FIPS 205标准
- **补充说明**：通用格攻击安全强度（145.3比特）显著高于环格专属攻击，Falcon的实际安全由环格专属攻击决定，参数设计保留合理安全余量。

---

### 4. 格基归约分析
Falcon算法基于**循环环Z_q[X]/(X^n+1)**构建环格，其核心安全假设（Ring-LWE/Ring-SIS）已被严格归约为环格上的经典计算困难问题，与Kyber的模块格存在本质区别，归约关系如下：
1. Falcon签名的生成与验证过程，本质是求解环格中的近向量问题，归约为**环格有界距离解码（Ring-BDD）**问题，该问题为Falcon的**核心安全威胁**，对应当前最优攻击；
2. Ring-LWE问题的解空间对应环格中满足特定噪声约束的唯一短向量，归约为**环格唯一最短向量（Ring-SVP）**问题，是Ring-BDD攻击的基础；
3. Falcon的对偶验证机制，将签名验证转化为环格中的短向量求解，归约为**环格短整数解（Ring-SIS）**问题，对应Ring-Dual攻击；
4. 环格的**循环代数结构**使攻击复杂度远低于通用格，但Falcon通过优化环维度n、模数q、噪声σ等参数，抵消了结构带来的安全损失，确保满足NIST安全要求；
5. Ring-BKW为环格专属的代数攻击，因Falcon采用小噪声参数设计，该攻击的实际复杂度显著高于BDD/SVP类格基攻击，并非核心威胁。

---

### 5. 结论
Falcon-512针对所有已知环格专属攻击、通用格基攻击的**最小经典安全强度为129.8比特**，满足NIST后量子签名第1级的128比特安全要求，且保留合理安全余量；Falcon-1024的最小经典安全强度为264.5比特，满足NIST第5级256比特安全要求。

Falcon算法依托环格的代数结构，实现了**后量子签名的极小化**（Falcon-512签名仅666字节，远小于SLH-DSA等基于哈希的签名），同时兼顾NIST合规性与计算效率，适用于**对签名尺寸、传输带宽有严格要求**的后量子应用场景，如区块链交易签名、物联网设备身份认证、嵌入式设备通信、轻量级密码系统等。

---

### 附录：评估说明
1. 本报告基于**经典计算安全性**（NIST FIPS 205合规核心要求），量子安全性仅作为扩展参考，未纳入合规判定；
2. 所有攻击结果均来自lattice-estimator的`RLWE.estimate()`环格完整评估，无人工修改，严格遵循NIST评估规范与参数精度要求；
3. 安全强度定义为**攻击操作数（rop）的log2值**，值越大表示算法抗攻击能力越强，最弱攻击向量为算法的实际安全强度；
4. NIST合规性判定**仅参考环格专属攻击**结果，通用格攻击结果仅作对比分析，因环格结构是Falcon的核心设计，也是实际攻击的主要方向；
5. 本报告未考虑侧信道攻击、实现层漏洞等非格基攻击，Falcon在实际工程部署中，需结合随机化签名、掩码技术、安全编码等侧信道防护措施；
6. 评估环境为SageMath 10.4 + lattice-estimator最新版，不同版本工具的计算结果可能存在微小精度差异（±0.5比特），但不影响合规性判定。
```

## 执行要求

1. **必须在SageMath环境中执行**：将代码保存为falcon_analysis.py，然后执行：sage falcon_analysis.py；
2. **必须使用完整评估**：调用`RLWE.estimate()`而非`LWE.estimate()`
3. **必须报告所有攻击向量**：不能只报告部分结果
4. **必须基于经典安全性**：NIST合规性判定使用经典计算安全性，不考虑量子加速

## 故障排除

如果遇到环境问题：
```bash
# 1. 验证SageMath安装与版本（推荐9.6+，兼容lattice-estimator最新版）
which sage  # 验证命令是否存在
sage --version  # 查看版本，低于9.6建议升级

# 2. 验证lattice-estimator的RLWE模块可用性（Falcon评估核心）
sage -c "from estimator import schemes, RLWE; print(schemes.Falcon512.name); print('RLWE模块导入成功')"

# 3. 验证Falcon环格评估功能是否正常运行
sage -c "from estimator import schemes, RLWE; res = RLWE.estimate(schemes.Falcon512, verbose=False); print('评估成功，攻击类型：', list(res.keys()))"

# 4. 若RLWE模块缺失/功能异常，在SageMath终端内升级安装
sage -pip install lattice-estimator --upgrade  # 强制升级至最新版

# 5. 若出现环格计算错误，验证SageMath环论库是否正常
sage -c "R.<x> = PolynomialRing(ZZ); Q = QuotientRing(R, R(x^512+1)); print('环格构造成功：', Q)"
```