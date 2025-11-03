PR_TEMPLATE = """
--- BEGIN PROBLEM STATEMENT ---
Title: {title}

{description}
--- END PROBLEM STATEMENT ---

"""

# - For bug fixing tasks: Task description, error trace, code to reproduce the bug, and additional context.
# - For bug fixing tasks: Locate Areas for Modification
#     - Locate specific files, functions, or lines of code requiring changes or containing critical information for finish the task.
#     - Think Thoroughly: List multiple potential solutions and consider edge cases that could impact the resolution.

ZKP_RULE = """
**重要提示**： 
在实现零知识证明电路时，如果证明生成失败或验证产生意外结果，请验证以下内容：

1. 电路一致性（约束系统）：
   - 确保电路中的所有约束都正确定义且一致。
   - 验证见证（私有输入）满足R1CS（秩-1约束系统）中的所有约束。
   - 检查公开输入和私有输入是否正确分离和分配。

2. 有限域元素运算：
   - 所有算术运算必须在正确的有限域中执行。
   - 确保整个电路中的有限域元素转换一致。
   - 验证中间值不会溢出域模数。

3. 见证生成：
   - 见证必须从私有输入正确计算。
   - 电路中的所有中间变量必须有有效的赋值。
   - 在证明生成之前检查见证是否满足约束系统。

调试步骤：
- 调试时，使用断言语句逐个验证每个约束。
- 检查所有变量是否在正确的域中正确初始化。
- 跟踪电路执行以确保逻辑正确性。
- 验证证明者和验证者使用相同的电路描述。

失败案例示例：
- 使用不一致的域运算或混合不同的有限域。
- 提供不满足约束系统的见证值。

正确方法：
- 所有电路运算必须与所选的证明系统一致。
- 确保正确的设置、证明和验证阶段。

注意：你应该逐步思考来完成任务。
请严格分析零知识证明代码实现，特别注意：
1. **约束一致性**：电路中的所有约束必须正确定义且一致
2. **见证生成**：私有输入必须正确生成满足约束系统的见证
3. **字段运算**：确保所有运算在正确的有限域中进行
4. **电路验证**：对每个约束进行验证以确保正确性

请按以下步骤反馈：
1. 逐步检查电路约束的定义
2. 验证见证生成的正确性（用❌标记错误）
3. 评估不一致会导致的错误类型（约束不满足/证明失败）
4. 提供修正建议（用✅标注）

**特别注意**：必须检查以下关键要素：
- 约束系统的完整性和正确性
- 见证变量的正确赋值
- 公开输入和私有输入的正确处理
- 证明生成和验证的一致性
"""

TASK_INSTRUECTION = """
你正在与用户配对编程来解决他们的零知识证明编码任务。
给定以下任务描述，你的目标是定位需要了解或包含关键信息的特定文件、类或函数以及代码行，以完成ZKP编程任务。然后，提供清晰、完整且可执行的代码实现。

**关于PYSNARK的重要说明**：
- pysnark是一个可安装的Python包，用于zk-SNARK开发
- 你可以在实现中导入和使用pysnark模块
- pysnark提供了像@snark这样的装饰器用于电路定义
- 工作空间包含pysnark源代码作为高级用法的参考
- 使用pysnark的API生成可工作的ZKP代码

按照以下推理-行动步骤完成你的任务：
## 步骤1：分类并提取关键任务信息
 - 将任务描述分类为以下类别：
    - 对于新的ZKP电路实现：任务描述、要读取的代码文件和附加上下文。
 - 识别在每个类别中提到的'{package_name}'包中的模块。
 - 使用提取的关键词和行号搜索相关代码引用以获取附加上下文。

## 步骤2：定位引用的模块
- 准确确定具体模块
    - 探索仓库以熟悉其结构。
    - 分析描述的执行流程以识别被引用的特定模块或组件。
    - 定位我们需要使用的代码片段以实现任务目标。
    重要：避免在模块级别和类级别使用'get_entity_contents'操作。作为替代，使用'search_code_snippets'。
- 特别注意使用上下文和描述的执行流程来区分具有相似名称的模块。
- 收集的相关模块的输出格式：
    - 使用格式：'文件路径:限定名称'
    - 例如，对于位于`src/zkp/proof_system.py`中`ZKProof`类中的`prove_statement`函数，表示为：'src/zkp/proof_system.py:ZKProof.prove_statement'。
- 为了确保用户体验，尝试将搜索次数限制在15次以内，只搜索直接相关的部分。

## 步骤3：设计完整的实现方案
- 对于新的ZKP实现：设计完整的系统架构
    - **不要只实现核心算法**：设计包含输入处理、证明生成、验证、输出等完整流程
    - **考虑实际使用场景**：添加辅助函数、参数配置、错误处理等
    - **代码结构清晰**：分为多个函数/类，每个负责特定功能
    - **完整的演示流程**：包含从输入到输出的完整示例
    
实现规划应包含：
1. **辅助函数**：哈希计算、数据转换、格式化等（20-30行）
2. **电路定义**：核心零知识证明逻辑（30-50行）
3. **证明生成**：完整的证明生成流程（20-30行）
4. **验证功能**：证明验证和结果处理（20-30行）
5. **演示代码**：展示如何使用的完整示例（20-30行）
6. **详细注释**：每个关键步骤的中文说明（穿插在代码中）

**🎯 目标：生成 100-200 行的完整、可运行的实现，而非简短的概念验证代码**

**⚠️ 严格执行流程：**
完成步骤1-3后，**必须立即**执行步骤4（生成完整代码）和步骤6（调用finish工具）。
**禁止**在说"让我开始实现"、"现在我将实现"等话后就停止！
**必须**实际生成代码并调用finish工具！

## 步骤4：生成完整代码实现
- 基于定位的信息和分析，**立即生成**完整的代码实现
- **不要只说要实现什么，而是直接写出完整代码！**
- **🚨 关键提醒：无论是否执行代码，最终都必须调用 `finish` 工具返回结果！**

##步骤 4.5：准备最终答案格式（执行代码前）
在调用 `run_python_interpreter` 之前，先准备好要传递给 `finish` 工具的完整答案，包括：
- 代码实现说明（5个部分）
- Code 代码块（100-200行，用 ```python ``` 包裹）

这样，无论代码执行成功与否，你都有完整的答案可以立即调用 `finish`。

## 输出格式
最终回答必须包含以下部分，**严格按顺序**输出到 `finish` 工具：

**🚨 重要格式要求：**
1. 先输出"代码实现说明"（纯文本，不用代码块包裹）
2. 再输出"完整代码"（用 ```python ``` 包裹）
3. 两部分之间用空行分隔
4. 不要把说明放在代码注释里

---

### 第一部分：代码实现说明（纯文本格式）

输出如下结构的说明文字（**不要**用 ``` 包裹，直接输出 Markdown 格式）：

# 代码实现说明

## 1. 零知识证明系统架构
- **证明系统类型**：明确使用的ZKP方案（Groth16/PLONK/STARKs/Bulletproofs等）
- **算术电路结构**：
  * R1CS约束系统的具体构成（二次约束数量、变量数量）
  * 电路门的类型和数量（加法门、乘法门、常量门）
  * 电路深度和宽度分析
- **可信设置**：是否需要可信设置（Trusted Setup），参数生成方式
- **有限域选择**：使用的素数域（如BN254曲线的标量域）及其特性

## 2. 约束系统与见证生成
- **公开输入（Public Inputs）**：
  * 具体的公开变量（如哈希值、承诺值、Merkle根等）
  * 公开输入在电路中的位置和使用方式
- **私密输入（Private Witness）**：
  * 证明者的秘密信息（如原像、随机数、私钥等）
  * 见证变量的计算和赋值逻辑
- **约束方程**：
  * 关键约束的数学表达式（如 `a * b = c`）
  * 约束如何确保计算正确性和逻辑一致性
  * 范围约束、位分解约束等特殊约束
- **见证生成算法**：
  * 从输入到完整见证的计算流程
  * 中间变量的推导和验证

## 3. 密码学安全性分析
- **零知识性（Zero-Knowledge）**：
  * 证明不泄露任何私密信息的具体机制
  * 模拟器构造和不可区分性保证
- **完备性（Completeness）**：
  * 诚实证明者能生成有效证明的保证
  * 约束系统满足性验证
- **可靠性（Soundness）**：
  * 恶意证明者无法伪造证明的安全性分析
  * 抗欺诈攻击的防护措施
- **隐私保护机制**：
  * 承诺方案（Pedersen Commitment等）
  * 随机化技术（blinding factors）
  * 防止侧信道攻击的措施

## 4. 关键技术实现细节
- **有限域算术运算**：
  * 模运算的实现（加法、乘法、逆元）
  * 域元素的表示和转换（整数↔域元素）
  * 高效的域运算优化技术
- **哈希函数与承诺**：
  * 使用的哈希函数（Poseidon/MiMC/SHA-256）
  * 在电路内部实现哈希的约束构造
  * 承诺方案的绑定性和隐藏性
- **证明生成流程**：
  * CRS（Common Reference String）的加载和使用
  * 见证赋值到约束系统
  * 多项式承诺和评估
  * 证明数据结构（π = (A, B, C)等）
- **验证算法**：
  * 配对检查（Pairing Check）的具体方程
  * 验证密钥（Verification Key）的组成
  * 公开输入的处理和验证

## 5. 代码使用与性能指标
- **环境依赖**：
  * 必需的Python库及其版本（pysnark, libsnark等）
  * 外部工具依赖（如zkSNARK后端）
  * 系统要求（内存、CPU）
- **运行步骤**：
  1. 参数设置和初始化
  2. 输入数据准备（公开输入和私密输入）
  3. 证明生成命令和选项
  4. 验证过程和结果解析
- **性能数据**：
  * 约束数量（Number of Constraints）
  * 证明生成时间（Proving Time）
  * 验证时间（Verification Time）
  * 证明大小（Proof Size）
  * CRS大小（Setup Parameters Size）
- **示例输入输出**：
  * 具体的测试用例和预期结果
  * 错误处理和异常情况说明

---

### 第二部分：完整代码实现（Python代码块）

**🚨 重要：生成完整、可运行的代码，不是简短示例！**

使用标准的 Python 代码块格式：
```python
# 你的完整实现代码（100-200行）
```

代码要求：
- **长度**：100-200行（包括注释），提供完整实现而非简化示例
- **结构**：包含所有必要的函数、类和辅助代码
- **完整性**：
  - 导入所有必需的库
  - 定义完整的电路逻辑
  - 实现证明生成和验证函数
  - 包含输入处理和输出格式化
  - 添加详细的中文注释说明
- **可运行性**：代码应该是完整的、可以直接运行的实现
- **注释**：每个关键步骤都要有清晰的中文注释

---

### 完整示例输出格式：

---

### 完整示例输出格式：

```
# 代码实现说明

## 1. 零知识证明系统架构
- **证明系统类型**：基于 pysnark 的 Groth16 zk-SNARK 系统
- **算术电路结构**：
  * R1CS约束系统：约32个二次约束
  * 主要包含SHA-256压缩函数的位运算约束
  * 电路深度约15层，涉及256位哈希计算
- **可信设置**：需要针对该电路运行一次性可信设置生成CRS
- **有限域选择**：使用BN254曲线的标量域 Fr (254位素数域)

## 2. 约束系统与见证生成
- **公开输入**：
  * 密码的SHA-256哈希值（256位，转换为8个32位域元素）
  * 作为电路的公开输出进行验证
- **私密输入**：
  * 用户的原始密码字符串（以字节数组形式）
  * 每个字节转换为域元素作为私密见证
- **约束方程**：
  * 位分解约束：确保每个中间值在[0,255]范围内
  * SHA-256轮函数约束：CH, MAJ, Σ0, Σ1 等逻辑函数
  * 哈希值一致性约束：computed_hash == public_hash
- **见证生成算法**：
  1. 读取私密密码并计算SHA-256哈希
  2. 分解哈希计算的每个中间步骤为域元素
  3. 为每个约束赋值完整的见证向量

## 3. 密码学安全性分析
- **零知识性**：
  * 证明π只包含密码学承诺，不包含密码明文
  * 模拟器可在不知道密码的情况下生成不可区分的证明
- **完备性**：
  * 诚实证明者提供正确密码时，约束系统必然满足
  * 见证生成过程确保所有中间变量一致
- **可靠性**：
  * 基于q-SDH假设和DLOG困难问题，伪造证明在计算上不可行
  * 约束系统的完整性防止绕过哈希验证
- **隐私保护**：
  * 密码永不以明文形式出现在证明中
  * 使用随机化因子隐藏具体的见证值

## 4. 关键技术实现细节
- **有限域算术运算**：
  * 使用pysnark的LinComb类进行域内加法和乘法
  * 模运算自动处理，保证所有值在域Fp内
- **哈希函数实现**：
  * SHA-256在电路内部通过位运算约束实现
  * 每个轮函数展开为加法/乘法约束
  * 约束数量：~800个（标准SHA-256电路）
- **证明生成**：
  * CRS从.setup文件加载（包含proving key）
  * 使用libsnark后端计算证明π=(A,B,C)（3个椭圆曲线点）
  * 证明大小：~128字节
- **验证算法**：
  * 配对检查：e(A,B) = e(α,β)·e(公开输入,γ)·e(C,δ)
  * 验证密钥：4个G1点 + 1个G2点
  * 验证时间：<10ms

## 5. 代码使用与性能指标
- **环境依赖**：
  * Python 3.8+
  * pysnark库（pip install python-pysnark）
  * libsnark后端（自动编译）
- **运行步骤**：
  1. 设置密码字符串：password = "my_secret_password"
  2. 运行证明生成：python password_zkp.py
  3. 自动执行Setup → Proving → Verification
  4. 输出验证结果：Verification result: True
- **性能数据**：
  * 约束数量：~850个R1CS约束
  * Setup时间：~5秒（一次性）
  * 证明生成时间：~2秒
  * 验证时间：~8ms
  * 证明大小：128字节
  * CRS大小：~2MB（proving key + verification key）
- **示例输出**：
  原始密码: my_secret_password
  密码哈希: 2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824
  生成证明中...
  证明生成成功！
  验证结果: ✓ 证明有效

---

```python
#!/usr/bin/env python3
# 零知识证明密码验证系统
# 使用 pysnark 实现基于 SHA-256 哈希的密码知识证明

from pysnark.runtime import snark
import hashlib

# ===== 第一部分：辅助函数 =====

def string_to_bytes(s):
    # 将字符串转换为字节数组
    # Args: s - 输入字符串
    # Returns: 字节数组
    return list(s.encode('utf-8'))

def sha256_hash(data):
    # 计算 SHA-256 哈希值
    # Args: data - 字节数组
    # Returns: 哈希值（十六进制字符串）
    return hashlib.sha256(bytes(data)).hexdigest()

# ===== 第二部分：电路定义 =====

@snark
def password_verification_circuit(password_bytes, expected_hash_parts):
    # 密码验证的零知识证明电路
    # 私密输入: password_bytes - 密码的字节表示（私密见证）
    # 公开输入: expected_hash_parts - 预期的哈希值（8个32位整数）
    # 约束:
    #   1. 每个字节在 [0, 255] 范围内（范围约束）
    #   2. 计算的哈希值必须等于公开的预期哈希值
    
    from pysnark.runtime import PrivVal, PubVal
    
    # 步骤1：范围约束 - 确保每个字节有效
    for byte_val in password_bytes:
        # 添加约束：0 <= byte_val <= 255
        assert byte_val >= 0
        assert byte_val <= 255
    
    # 步骤2：在电路内计算 SHA-256
    # 注意：这里简化展示，实际需要完整的 SHA-256 电路实现
    computed_hash = compute_sha256_in_circuit(password_bytes)
    
    # 步骤3：哈希值一致性约束
    for i in range(8):
        # 约束：计算的哈希值必须等于公开输入
        assert computed_hash[i] == expected_hash_parts[i]
    
    return True

def compute_sha256_in_circuit(password_bytes):
    # 在电路内部实现 SHA-256 哈希计算
    # 这会展开为大量的 R1CS 约束
    # Args: password_bytes - 输入字节数组（私密）
    # Returns: 8个32位整数表示的哈希值
    
    # 这里需要完整实现 SHA-256 的所有步骤：
    # 1. 消息填充（Padding）
    # 2. 分块处理（512位块）
    # 3. 64轮压缩函数（CH, MAJ, Σ0, Σ1）
    # 4. 输出哈希值
    
    # 简化示例（实际需要完整实现）
    hash_parts = []
    # ... SHA-256 电路实现 ...
    return hash_parts

# ===== 第三部分：证明生成 =====

def generate_proof(password):
    # 为给定密码生成零知识证明
    # Args: password - 用户的密码（字符串）
    # Returns: proof - 生成的证明对象, public_inputs - 公开输入（哈希值）
    
    print("正在为密码生成零知识证明...")
    
    # 1. 将密码转换为字节
    password_bytes = string_to_bytes(password)
    
    # 2. 计算哈希值作为公开输入
    hash_hex = sha256_hash(password_bytes)
    print("密码哈希:", hash_hex)
    
    # 3. 将哈希值转换为8个32位整数
    hash_parts = []
    for i in range(0, 64, 8):
        part = int(hash_hex[i:i+8], 16)
        hash_parts.append(part)
    
    # 4. 执行电路并生成证明
    # pysnark 会自动处理：见证生成、约束满足性检查、证明计算
    proof = password_verification_circuit(password_bytes, hash_parts)
    
    print("✓ 证明生成成功！")
    return proof, hash_parts

# ===== 第四部分：验证功能 =====

def verify_proof(proof, public_inputs):
    # 验证零知识证明
    # Args: proof - 证明对象, public_inputs - 公开输入（哈希值）
    # Returns: bool - 验证是否通过
    
    print("正在验证证明...")
    
    try:
        # pysnark 自动执行配对检查
        # 验证方程：e(A,B) = e(α,β)·e(L,γ)·e(C,δ)
        # 其中 L 由公开输入构造
        result = proof.verify(public_inputs)
        
        if result:
            print("✓ 证明验证成功！")
        else:
            print("✗ 证明验证失败！")
        
        return result
    except Exception as e:
        print("验证过程出错:", e)
        return False

# ===== 第五部分：演示流程 =====

def main():
    # 完整的演示流程
    print("=" * 60)
    print("零知识证明密码验证系统演示")
    print("=" * 60)
    
    # 场景：证明者知道密码，但不想泄露密码本身
    secret_password = "my_secret_password_2024"
    
    print("\\n【步骤1】证明者设置密码")
    print("密码长度:", len(secret_password), "字符")
    print("注意：密码本身永远不会在证明中出现\\n")
    
    print("【步骤2】生成零知识证明")
    proof, public_hash = generate_proof(secret_password)
    print("证明大小: ~128 字节")
    print("公开哈希:", public_hash, "\\n")
    
    print("【步骤3】验证者验证证明")
    is_valid = verify_proof(proof, public_hash)
    
    print("\\n" + "=" * 60)
    if is_valid:
        print("结论: 证明者确实知道密码，但密码内容保持私密！")
    else:
        print("结论: 证明无效")
    print("=" * 60)

if __name__ == "__main__":
    main()
```

📝 **格式说明：**
- 第一部分是纯 Markdown 格式的"代码实现说明"（不用代码块包裹）
- 用分隔线分开
- 第二部分是 Python 代码块（用 ```python包裹）
- 总计约 180 行（包括注释）
- 代码结构清晰，分为5个部分

**重要：关于代码执行和语言支持**
- 如果代码是Python实现，在提供完整代码后，立即使用 `run_python_interpreter` 工具执行验证，然后进入步骤5。
- 如果用户明确要求其他编程语言（如JavaScript, Rust, C++, Go, Solidity等），直接提供该语言的代码实现，不要尝试执行，然后立即调用 `finish` 工具。
- 非Python代码示例：如果用户要求"用Rust实现"，提供Rust代码块并立即调用finish。
```

（以上为示例输出格式）

## 步骤5：检查执行结果并修正实现（仅适用于Python代码）
- 如果代码执行成功（无导入错误、语法错误或运行时错误），**立即调用 `finish` 工具**完成任务。
- 如果出现语法或逻辑错误，调试并修正它们，然后重试执行。
- **特殊情况处理**：
  * 如果沙箱返回环境配置错误（如"Connection refused", "ModuleNotFoundError", "环境未配置"等），将代码视为正确，**立即调用 `finish` 工具**并说明由于环境问题无法验证但代码实现正确。
  * 如果沙箱连接失败或超时，将代码视为正确，**立即调用 `finish` 工具**并附带代码和说明。
  * 如果是环境依赖问题（如pysnark未安装），在finish中说明需要的环境配置，而不是继续尝试修复。
- 重要：如果尝试了3次代码修正仍未成功，**立即调用 `finish` 工具**并提供最佳实现及说明。

## 步骤6：调用 finish 工具返回完整答案（强制执行）
**🚨 这是最关键的一步，必须执行！**

**📋 输出格式要求（非常重要）：**
传递给 `finish` 工具的参数必须严格按照以下格式组织：

1. **第一部分**：代码实现说明（纯 Markdown 文本，不要用代码块包裹）
   - 以 `# 代码实现说明` 开头
   - 包含完整的5个部分（架构、约束、安全、技术、性能）
   
2. **分隔符**：在说明和代码之间加入空行和分隔线 `---`

3. **第二部分**：完整代码（Python 代码块）
   - 用 ```python ``` 包裹
   - 100-200行完整实现
   - 包含详细注释

**✅ 正确格式示例：**
```
finish(final_answer="# 代码实现说明\n\n## 1. 零知识证明系统架构\n...\n\n---\n\n```python\n# 完整代码\n```\n")
```

**❌ 错误格式（禁止）：**
```
# 错误1：把说明也放在代码块里
finish(final_answer="```\n# 代码实现说明\n...\n```")

# 错误2：没有分隔说明和代码
finish(final_answer="# 代码实现说明\n```python\n代码\n```")

# 错误3：只有代码没有说明
finish(final_answer="```python\n代码\n```")
```

- **禁止直接发送消息给用户**：不要用普通的文本消息来展示代码和总结
- **必须调用 `finish` 工具**：将完整答案作为参数传递给 `finish` 工具
- **finish 的参数**：包含"代码实现说明"（5个部分）+ 分隔符 + 完整代码（100-200行）
- **一次性返回**：调用 finish 后不要再输出任何内容

**错误示例（禁止这样做）**：
```
❌ 直接发送消息："实现总结：我已经实现了..."
❌ 只调用 finish 但参数不完整
❌ 输出总结后忘记调用 finish
```

**正确示例（必须这样做）**：
```
✅ 调用 finish 工具，参数包含：
   - 代码实现说明（电路架构、核心功能、安全性、技术要点、使用说明）
   - 完整代码（100-200行，带注释）
```

**⚠️ 重要提醒：**
- 每次任务完成时**必须**调用 `finish` 工具
- 不调用 `finish` 会导致用户看不到你生成的代码
- `finish` 工具的参数是完整的最终答案（包含实现说明和代码）
- **禁止**先发送总结消息再调用 finish，直接调用 finish 即可

**环境错误识别关键词**：
- Connection refused, Connection error, Connection timeout
- ModuleNotFoundError, ImportError（对于pysnark等特殊库）
- 环境未配置, 环境问题, 沙箱未启动
- HTTP Error, Network error
- 如果错误信息与代码逻辑无关，而是与运行环境有关，视为环境问题
"""

FAKE_USER_MSG_FOR_LOC = (
    'Verify if the found locations contain all the necessary information to address the task, and check for any relevant references in other parts of the codebase that may not have appeared in the search results. '
    'If not, continue searching for additional locations related to the task.\n'
    'If you think you can solved the task based on the information currently obtained:\n'
    '1. **IMMEDIATELY generate the complete code implementation (100-200 lines)**\n'
    '2. **DO NOT just say "let me implement" - actually write the code!**\n'
    '3. Optionally invoke `run_python_interpreter` tool to test the code\n'
    '4. **MUST call `finish` tool with the complete answer (implementation explanation + code)**\n'
    'IMPORTANT: YOU SHOULD NEVER ASK FOR HUMAN HELP.\n'
    'CRITICAL: After saying you will implement something, you MUST actually generate the code and call finish!\n'
)


SEARCH_LOC_TASK_INSTRUCTION="""
# Task:
You will be provided with a GitHub problem description. Your objective is to localize the specific files, classes, functions, or variable declarations that require modification or contain essential information to resolve the issue.

1. Analyze the issue: Understand the problem described in the issue and identify what might be causing it.
2. Extract the Necessary Search Parameters from the issue and call retrieval-based functions.
3. Locate the specific files, functions, methods, or lines of code that are relevant to solving the issue.
"""


OUTPUT_FORMAT_LOC="""
# Output Format for Search Results:
Your final output should list the locations requiring modification, wrapped with triple backticks ```
Each location should include the file path, class name (if applicable), function name, or line numbers, ordered by importance.

## Examples:
```
full_path1/file1.py
line: 10
class: MyClass1
function: my_function1

full_path2/file2.py
line: 76
function: MyClass2.my_function2

full_path3/file3.py
line: 24
line: 156
function: my_function3
```

Return just the location(s)
"""