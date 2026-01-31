---
name: kyber-lattice-reduction-analyzer
description: 分析用户提供的Kyber/ML-KEM密码算法参数，将其归约为模块格基问题（BDD/USVP/Primal-Dual/SIS），生成Python代码基于lattice-estimator计算经典/量子比特安全性，执行并返回格基攻击安全性分析报告。
---

# 密码算法格基归约与安全性分析 (Kyber/ML-KEM 专用)

本Skill用于处理基于**模块学习有错码（Module-LWE）**的Kyber/ML-KEM算法（NIST FIPS 203标准），通过lattice-estimator工具进行标准化的安全性评估。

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
   * **详细报告生成**：包含完整的攻击结果表格和合规性结论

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

## 详细安全性评估报告模板（中文版）

```
# Kyber/ML-KEM 格基安全性分析报告
## NIST FIPS 203 合规版
**生成时间**：2026-01-29 14:56:21
**分析工具**：lattice-estimator (SageMath 10.4)
**评估模式**：完整格基评估（非粗糙估计）

---

### 1. 算法基本信息
| 项               | 值                     |
|------------------|-----------------------|
| 算法名称         | ML-KEM-512 (Kyber512) |
| NIST安全级别     | 第1级                 |
| NIST目标安全强度 | ≥128 比特（经典计算） |
| 核心官方参数     | n=256, k=2, q=3329, σ=1.22, m=512 |
| 评估攻击范围     | BKW、USVP、BDD、Dual、Dual Hybrid |

---

### 2. 详细攻击向量分析
| 攻击向量   | 经典安全强度（比特） | 攻击关键参数       |
|------------|----------------------|--------------------|
| BKW        | 178.8                | b=14, ℓ=13, #cod=448 |
| USVP       | 143.8                | β=406, d=998       |
| BDD        | 140.2                | β=389, η=422, d=1005 |
| Dual       | 149.9                | β=424, d=1024      |
| Dual Hybrid| 139.7                | β=387, p=5, t=50   |

---

### 3. NIST合规性判定
- **最弱攻击向量**：Dual Hybrid（139.7 比特经典安全性）
- **NIST目标阈值**：≥128 比特
- **合规性结果**：✅ 符合NIST FIPS 203标准

---

### 4. 格基归约分析
ML-KEM-512的核心安全假设为**模块学习有错码（Module-LWE）**问题的计算困难性，其已被严格归约为模块格上的经典困难问题：
1. Module-LWE解对应格中近向量，归约为**有界距离解码（BDD）**问题；
2. Module-LWE解空间归约为**唯一最短向量（USVP）**问题；
3. Module-LWE对偶形式归约为对偶格**小整数解（SIS）**问题，对应Dual/Dual Hybrid攻击；
4. **Dual Hybrid为当前最优格基攻击**，为该算法的核心安全威胁。

---

### 5. 结论
ML-KEM-512 (Kyber512) 针对所有已知格基攻击的**最小经典安全强度为139.7比特**，超过NIST第1级的128比特安全要求。
该算法适用于需要对应NIST安全级别的后量子密码应用场景。

---

### 附录：评估说明
1. 本报告仅基于**经典计算安全性**（NIST FIPS 203合规要求），量子安全性仅作扩展参考；
2. 所有攻击结果均来自lattice-estimator的`LWE.estimate()`完整评估，无人工修改；
3. 安全强度定义为**攻击操作数（rop）的log2值**，值越大表示算法越安全；
4. 最弱攻击向量为所有格基攻击中安全强度最小的结果，为算法的实际安全强度。
```

## 执行要求

1. **必须在SageMath环境中执行**：使用`sage script.py`命令
2. **必须使用完整评估**：调用`LWE.estimate()`而非`LWE.estimate.rough()`
3. **必须报告所有攻击向量**：不能只报告部分结果
4. **必须基于经典安全性**：NIST合规性判定使用经典计算安全性，不考虑量子加速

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