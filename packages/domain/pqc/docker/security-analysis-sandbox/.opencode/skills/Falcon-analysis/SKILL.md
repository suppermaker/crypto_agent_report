---
name: Falcon-analysis
description: 分析用户提供的Falcon密码算法参数，生成Python代码基于lattice-estimator计算经典/量子比特安全性，执行并返回格基攻击安全性分析报告，根据模板自动生成报告并保存在本地。
---
# 密码算法格基归约与安全性分析 (falcon专用)

本 Skill 用于处理基于 **NTRU格问题** 的 Falcon 签名算法（NIST FIPS 205 标准），通过 lattice-estimator 工具进行标准化的安全性评估，聚焦环格基归约与最短向量问题（SVP）相关专属攻击分析，适配 Falcon 的代数结构与 NIST 合规评估要求。

## 处理流程 (Process)

1. **算法识别与参数确认 (Algorithm Identification)**：
   * **识别变体**：用户应明确指定要分析的Falcon变体：
- "分析Falcon-512" → 使用schemes.Falcon512
- "分析Falcon-1024" → 使用schemes.Falcon1024
   * **参数确认**：使用lattice-estimator预定义的方案对象，避免手动参数构造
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
   * **根据模板生成报告**：包含完整的攻击结果表格和合规性结论,根据模板生成报告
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

### Falcon512完整评估结果参考：
```
usvp             :: rop: ≈2^165.0, red: ≈2^165.0, δ: 1.003489, β: 483, d: 1020, tag: usvp
bdd              :: rop: ≈2^160.6, red: ≈2^159.5, svp: ≈2^159.6, β: 463, η: 496, d: 1022, tag: bdd
dual             :: rop: ≈2^172.9, mem: ≈2^113.3, m: 512, β: 508, d: 1024, ↻: 1, tag: dual
dual_hybrid      :: rop: ≈2^168.7, red: ≈2^168.7, guess: ≈2^158.7, β: 493, p: 3, ζ: 10, t: 0, β': 489, N: ≈2^100.8, m: 512
bkw              :: 不适用, tag: ntru-no-rerandomization


```

**最弱攻击**:  BDD（160.6 比特） → **满足NIST Level 1 (≥128比特)**

### Falcon-1024完整评估结果参考：
```
usvp             :: rop: ≈2^268.9, red: ≈2^268.9, δ: 1.002698, β: 836, d: 1022, tag: usvp
bdd              :: rop: ≈2^264.5, red: ≈2^263.1, svp: ≈2^263.3, β: 812, η: 854, d: 1023, tag: bdd
dual             :: rop: ≈2^279.7, mem: ≈2^182.3, m: 1024, β: 862, d: 1024, ↻: 1, tag: dual
dual_hybrid      :: rop: ≈2^275.3, red: ≈2^275.3, guess: ≈2^265.3, β: 847, p: 3, ζ: 10, t: 0, β': 843, N: ≈2^200.8, m: 1024
bkw              :: 不适用, tag: ntru-no-rerandomization
```

**最弱攻击**:  BDD（264.5 比特） → **满足NIST Level 5 (≥256比特)**


## 代码实现规范
### 正确的API调用方式：
```python
# ✅ 正确1：使用lattice-estimator预定义的Falcon方案
from estimator import schemes
from estimator.lwe_dual import dual_hybrid
from estimator.lwe_bdd import bdd
from estimator.lwe_usvp import usvp
from estimator.lwe_guess import mitm
from estimator.schemes import NTRUParameters
# 使用预定义方案
params = schemes.Falcon512
# 执行完整评估（非rough估计）
results = {}
try:
    results['usvp'] = usvp(params)
except Exception as e:
    results['usvp'] = f"Error: {e}"
try:
    results['bdd'] = bdd(params)
except Exception as e:
    results['bdd'] = f"Error: {e}"
try:
    results['dual'] = dual_hybrid(params, mitm=False)
except Exception as e:
    results['dual'] = f"Error: {e}"
try:
    results['dual_hybrid'] = dual_hybrid(params, mitm=True)
except Exception as e:
    results['dual_hybrid'] = f"Error: {e}"

 ```
### 错误的API调用方式（避免使用）：
```python

# ❌ 错误1：使用rough粗略估计，精度不足，无法满足NIST合规要求
LWE.estimate.rough(schemes.Falcon512)

# ❌ 错误2：手动构造环格参数，易出现q/环多项式/噪声参数错误
ring_svp.estimate(n=512, q=8380417, sigma=1.2, ...)




```
# Falcon 格基安全性分析报告模板


**报告必须采用表格与文字描述穿插的形式**，创建一份看起来像完整专业报告的文档。所有数据必须来自lattice-estimator的实际完整评估结果（非rough estimate），并与NIST官方声明值进行对比。
## 合规版
**生成时间**：2026-01-29 18:00:00
**分析工具**：lattice-estimator (SageMath 10.4)
**评估模式**：环格完整评估（含结构优化，非粗糙估计）
**评估核心**：环格基归约与专属攻击分析
**报告结构要求**：报告应包含以下章节，每个章节都必须包含相关的表格和由AI根据上下文信息及NIST官方文档生成的文字描述：

---

### 1. 算法基本信息

项	值
算法名称	Falcon-512
NIST安全级别	第1级
NIST目标安全强度	≥128 比特（经典计算）
核心官方参数	n=512, q=12289, σ=4.05, m=512
密钥结构	NTRU结构
评估攻击范围	USVP、BDD、Dual、Dual Hybrid

---

### 2. 详细攻击向量分析（以Falcon-512为例）
攻击向量	经典安全强度（比特）	攻击关键参数	备注
BKW	不适用	-	由于NTRU结构不支持重随机化，BKW攻击不适用
USVP	165.0	β=483, d=1020, δ=1.003489	唯一最短向量攻击
BDD	160.6	β=463, η=496, d=1022	有界距离解码攻击
BDD Hybrid	160.6	β=463, η=496, d=1024	混合攻击
Dual	172.9	β=508, d=1024, m=512	对偶攻击
Dual Hybrid	168.7	β=493, p=3, β'=489, N≈2¹⁰⁰.⁸	混合对偶攻击


---

### 3. NIST合规性判定
- **评估算法**：Falcon-512
- **最弱攻击向量**：BDD攻击（160.6 比特经典安全性）
- **NIST目标阈值**：≥128 比特（后量子签名第1级）
- **合规性结果**：✅ 远超NIST第1级标准要求

---

### 4. 格基归约分析
Falcon-512的核心安全假设为NTRU问题的计算困难性，其可归约为特定格结构上的经典困难问题：
NTRU密钥恢复可归约为循环格（circulant lattice）上的最短向量问题（SVP）
由于循环格的特殊结构，攻击可进一步归约为：
有界距离解码（BDD）：在NTRU格中寻找接近目标的向量
唯一最短向量（USVP）：寻找NTRU格的唯一最短非零向量
对偶攻击：在NTRU格的对偶格中寻找短向量
技术特性分析：
循环矩阵结构：公钥矩阵具有循环性质，减少存储开销
致密格：NTRU格维度为2n，相比MLWE更紧凑
模数优势：q=12289支持快速数论变换（NTT）
混合攻击受限：由于不支持实例重随机化，部分混合攻击不适用
当前最优攻击：
BDD攻击：160.6比特，为最有效的攻击方法
攻击瓶颈：高维格基约简（β≈463）计算代价极高
归约安全性：
NTRU问题可归约为最坏情况下的理想格SVP问题
在量子归约框架下，保持多项式时间归约关系
与MLWE相比，NTRU具有更直接的几何解释

---

### 5. 风险评估与注意事项
签名特定风险：
评估基于加密模式，实际签名需考虑伪造攻击和密钥恢复攻击差异
Falcon使用哈希签名框架，需评估Gentry-Peikert-Vaikuntanathan框架安全
实现安全考虑：
侧信道攻击：高斯采样需恒定时间实现
故障攻击：需防护签名过程中的计算错误
密钥生成：需确保NTRU密钥对的正确生成
标准化状态：
已纳入NIST后量子密码标准化（PQC）第1级签名标准
IETF正在制定相关RFC标准

---

### 附录：评估说明
1. 本报告基于**经典计算安全性**（NIST FIPS 205合规核心要求），量子安全性仅作为扩展参考，未纳入合规判定；

2. 安全强度定义为**攻击操作数（rop）的log2值**，值越大表示算法抗攻击能力越强，最弱攻击向量为算法的实际安全强度；
3. NIST合规性判定**仅参考环格专属攻击**结果，通用格攻击结果仅作对比分析，因环格结构是Falcon的核心设计，也是实际攻击的主要方向；
4. 本报告未考虑侧信道攻击、实现层漏洞等非格基攻击，Falcon在实际工程部署中，需结合随机化签名、掩码技术、安全编码等侧信道防护措施；
5. 评估环境为SageMath 10.4 + lattice-estimator最新版，不同版本工具的计算结果可能存在微小精度差异（±0.5比特），但不影响合规性判定。


## 执行要求

1. **必须在SageMath环境中执行**：将代码保存为falcon_analysis.py，然后执行：sage falcon_analysis.py；并生成一个报告。
2. **必须使用完整评估**：
3. **必须报告所有攻击向量**：不能只报告部分结果
4. **必须基于经典安全性**：NIST合规性判定使用经典计算安全性，不考虑量子加速
. **必须处理异常情况**：特别是BKW攻击在NTRU结构中不适用的情况（会抛出"Rerandomizing NTRU instances is not supported yet"错误）
## 故障排除

如果遇到环境问题：
```bash
# 1. 验证SageMath安装与版本（推荐9.6+，兼容lattice-estimator最新版）
which sage  # 验证命令是否存在
sage --version  # 查看版本，低于9.6建议升级

```

## 允许的自由发挥内容

- 背景介绍和技术原理说明
- 攻击路径和归约技术分析
- 安全建议和部署指导
- 未来安全展望和风险评估
- 与其他后量子算法的比较
- 量子计算威胁分析（如果适用）