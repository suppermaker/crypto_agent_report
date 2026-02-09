"""ZKP Coding Agent Prompts.
"""

PR_TEMPLATE = """
--- BEGIN PROBLEM STATEMENT ---
Title: {title}

{description}
--- END PROBLEM STATEMENT ---

"""

# 沙箱环境说明
SANDBOX_NOTE = """
## 沙箱环境

**Rust**：完整的 arkworks 0.4 生态系统已预装，通过搜索代码库获取正确的 use 语句
**Python**：pysnark 及常用密码学库已预装，通过搜索代码库获取正确的 import 语句
"""

# 工具返回提示（被 tools.py 使用）
NEXT_STEP = """
继续执行下一步。如果代码执行成功，调用 finish 完成任务。
"""

ZKP_DEBUG_GUIDE = """
如果执行失败，分析错误信息，回到搜索结果中查找缺失的导入或类型定义。
"""

FAKE_USER_MSG_FOR_LOC = (
    'Verify if the found locations contain all the necessary information to address the task, '
    'and check for any relevant references in other parts of the codebase that may not have appeared in the search results.\n'
    'If not, continue searching for additional locations related to the task.\n'
    'If you think you can solve the task based on the information currently obtained, '
    'please invoke `run_code` tool to execute the code and check if the code is correct.\n'
    'IMPORTANT: YOU SHOULD NEVER ASK FOR HUMAN HELP.\n'
)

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

# Python 专用任务指令
TASK_INSTRUCTION_PYTHON = """
你正在解决 '{package_name}' 包中的零知识证明编码任务（Python/pysnark）。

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

## 步骤3：分析并重现任务
- 对于新的ZKP实现：重建执行流程
    - 考虑我们需要使用哪些ZKP原语和操作来完成任务。
    - 使用这些操作和电路构造来组织执行流程以完成任务。
    重要：保持执行流程专注于任务，避免无关的细节。

## 步骤4：提供代码实现并执行

基于搜索和分析的结果，在对话中输出 markdown 格式的代码块（用 ```python ``` 包裹），然后调用 run_code 执行验证。

**⚠️ 此阶段禁止输出 Summary 或任何总结性段落，只输出代码块：**

```python
# 完整的代码实现
from pysnark.runtime import snark

@snark
def prove_sum_equals_15(x, y):
    sum_val = x + y
    assert sum_val == 15
    return sum_val

result = prove_sum_equals_15(7, 8)
print(f"Proof generated, result: {result}")
```

注意：永远不要在实现中使用 `if __name__ == '__main__':`。

## 步骤5：检查执行结果并修正实现（最多3次尝试）

**⚠️ 强制限制：代码修正最多尝试3次，超过后必须立即调用 finish。**

1. 在对话中输出代码后，立即调用 run_code 工具执行。
2. 如果执行成功，调用 finish 完成任务。
3. 如果执行失败：
   - 分析报错信息
   - 可选择继续搜索代码库获取更多信息，或分析已有搜索结果
   - 在对话中输出修正后的 markdown 代码块（```python ```）
   - 再次调用 run_code 执行
   - **每次修正后在心里计数：这是第 N 次尝试**

4. **强制终止规则**：
   - 第1次尝试失败 → 分析错误，修正代码，继续
   - 第2次尝试失败 → 分析错误，修正代码，继续
   - 第3次尝试失败 → **必须立即调用 finish**，提供当前最佳实现及错误分析
   - **禁止第4次及以后的尝试，无论错误看起来多么容易修复**

5. 如用户要求非 Python/Rust 语言，直接在对话中输出代码并调用 finish。

**环境错误处理**：
如果沙箱返回环境配置错误（如 Connection refused、ModuleNotFoundError 等与代码逻辑无关的错误），将代码视为正确，调用 finish 并说明环境问题。

## finish 输出格式（整个任务中 Summary 只在此处出现一次）

**Summary**
- 用1-2行概括实现思路和验证结果。

```python
# 完整代码（与之前输出的一致）
```

**代码说明**
- 核心功能说明
- 零知识特性说明
"""

# Rust 专用任务指令
TASK_INSTRUCTION_RUST = """
你正在解决 '{package_name}' 包中的零知识证明编码任务（Rust/arkworks 0.4）。

关于 arkworks：
- arkworks 是模块化的 Rust 零知识证明生态系统（0.4 版本），沙箱已预装全部依赖，无需修改 Cargo.toml。
- 代码库中包含 arkworks 完整源码供参考。Rust 编译器对类型极其严格，你必须从搜索结果中复制精确的 use 路径。
- 核心原则：如果你没有在搜索结果中见过某个方法或类型，就认为它不存在。禁止猜测任何 API。

arkworks 模块结构（帮助你判断该搜索哪些模块）：
- ark-groth16 / ark-gm17：zkSNARK 证明系统。搜索 tests/mimc.rs 可获得完整电路示例。
- ark-relations：R1CS 约束系统核心（ConstraintSynthesizer, ConstraintSystemRef, SynthesisError, Variable, lc/ns 宏）
- ark-r1cs-std：电路 gadget 标准库。注意各 gadget 的能力边界：
  -- FpVar：支持加减乘、enforce_cmp/is_cmp（大小比较）、enforce_equal/is_eq、条件选择。这是功能最完整的 gadget。
  -- Boolean：逻辑运算、条件选择（enforce_equal 判真/假）
  -- UInt8/UInt32：仅支持位操作（xor, rotr, addmany）和等值比较（enforce_equal）。不支持大小比较。如需比较整数大小，将值转为 FpVar 后使用 FpVar::enforce_cmp。
  -- AllocVar trait 提供 new_witness / new_input / new_constant。
  -- NonNativeFieldVar：跨域运算（当需要在 A 域的电路中操作 B 域的元素时使用）
- ark-crypto-primitives：密码原语集合，每个子模块都有原生版和 constraints 版（用于电路内操作）：
  -- crh + crh::constraints：哈希（poseidon/pedersen/sha256/bowe_hopwood）
  -- merkle_tree + merkle_tree::constraints：Merkle 树。PathVar 提供 verify_membership、update_leaf、update_and_check、calculate_root 方法
  -- signature + signature::constraints：Schnorr 签名。constraints 中有 ParametersVar、PublicKeyVar 和验证 gadget
  -- commitment + commitment::constraints：Pedersen 承诺
  -- encryption + encryption::constraints：ElGamal 加密
  -- prf + prf::constraints：Blake2s PRF
  -- sponge + sponge::constraints：Poseidon sponge
  -- snark：SNARK/CircuitSpecificSetupSNARK trait 的重导出
- ark-poly-commit：多项式承诺方案（KZG10, IPA, Marlin, Sonic 等）
- ark-ff / ark-ec / ark-poly / ark-serialize：底层代数库
- ark-std：工具库（UniformRand, test_rng, rand::SeedableRng 等）
- 曲线 crate：ark-bls12-381, ark-bn254, ark-bls12-377（配对曲线）；ark-ed-on-bls12-381 等（嵌入曲线）。嵌入曲线 crate 的 constraints 子模块导出了曲线点的 gadget 类型别名（如 EdwardsVar）

## 步骤1：分析任务，确定约束域和搜索目标

在写任何代码之前，先回答以下问题（这决定了整个实现的正确性）：

（1）确定约束系统的基础域（ConstraintField）：
- 如果只做证明系统（Groth16 等）：ConstraintField = 配对曲线的 ScalarField（Fr）
- 如果电路内需要操作嵌入曲线点（如签名验证、Pedersen 哈希）：ConstraintField = 嵌入曲线的 BaseField（Fq）。
  关键：ed_on_bls12_381 的 Fq 等于 bls12_381 的 Fr，两者是同一个域。
- 所有电路变量（FpVar, Boolean, UInt8, 曲线点 Var 等）必须在同一个 ConstraintField 上。绝不能在同一个 ConstraintSystemRef 中混用不同域的变量。

（2）识别需要的模块：证明系统类型、密码原语类型、曲线选择。

（3）识别是否需要电路内 gadget：如果需要在电路内做哈希/签名验证/Merkle证明，必须使用 constraints 子模块的 gadget 版本，不能用原生版本。

（4）评估实现范围：如果任务涉及多个复杂组件（如同时需要 Merkle 树 + 签名验证 + 范围检查），先搜索每个组件的 test 示例确认你掌握了正确的 API，再动手整合。宁可正确实现一个简化版本，也不要用编造的 API 填充完整版本。

## 步骤2：搜索代码库

按以下优先级搜索：
1. 搜索 test 文件：test 文件包含最完整的可运行代码，是获取正确 use 语句的最佳来源。
2. 搜索 use 语句：从搜索结果文件头部（前30行）原样复制 use 路径。
3. 搜索 trait 定义：确认函数签名、泛型约束和关联类型。
4. 搜索 constraints 子模块：如果任务涉及密码原语的电路内操作，必须搜索对应的 constraints 模块获取 gadget 用法。

写代码前的自检清单（每一项都必须在搜索结果中有依据，否则继续搜索）：
- 全部 use 语句是否来自搜索结果？
- 调用的每个方法是否在搜索结果中确认存在？
- ConstraintField 是否统一？所有 FpVar/Boolean/曲线Var 的泛型参数是否一致？
- 如涉及密码原语：是否搜索了 Config trait 的全部关联类型，以及 ConfigGadget 的对应版本？

搜索次数控制在15次以内。使用 search_code_snippets 而非 get_entity_contents 搜索模块级内容。

## 步骤3：编写代码

以下规则违反任何一条都会导致编译失败或运行时错误：

（1）原生值与 gadget 变量的严格区分（最常见错误来源）：
- 电路 struct 只存储原生 Rust 类型：Option<F>、Option<Path<Config>>、Vec<u8>、u64 等。
- 禁止在电路 struct 中存储 gadget 变量（FpVar、PathVar、EdwardsVar、Boolean 等），因为它们绑定到特定的 ConstraintSystem，无法跨 scope 携带。
- 在 generate_constraints 内部，使用 AllocVar（new_witness/new_input/new_constant）将原生值分配为 gadget 变量，然后只对 gadget 变量施加约束。
- 原生值（如 tx.amount: u64）不能直接参与约束操作，必须先分配为 FpVar。

（2）电路定义模式（ConstraintSynthesizer）：
- 电路 struct 的 witness 字段用 Option 包裹。setup 传 None，prove 传 Some。
- 取值：self.x.ok_or(SynthesisError::AssignmentMissing)
- R1CS 电路中不能做运行时条件分支（if let Some / match）来决定是否添加约束。电路的约束结构必须在编译时固定。条件逻辑用 Boolean + CondSelectGadget 实现。

（3）复杂 trait 的实现规则：
- Config、ConfigGadget、CRHScheme、CRHSchemeGadget 等 trait 有多个互相关联的关联类型，结构极其复杂。禁止从零实现这些 trait——必须搜索 test 文件中的完整示例，照搬其结构后修改。
- 特别注意：Config trait 只定义关联类型（LeafHash, TwoToOneHash 等），没有方法。哈希逻辑由关联类型指向的 CRHScheme/TwoToOneCRHScheme 实现提供，通过 CRHScheme::evaluate() 调用。

（4）语法要点：
- Turbofish 不可省略：Groth16::<Bls12_377>::circuit_specific_setup(...)
- Groth16 的 setup 方法名是 circuit_specific_setup（来自 CircuitSpecificSetupSNARK trait），不是 setup
- Groth16 的验证流程：先 process_vk(&vk) 获取 pvk，再 verify_with_processed_vk(&pvk, &inputs, &proof)
- 线性组合从 lc!() 起始：lc!() + x + (coeff, Variable::One)
- ns!() 必须赋给变量：let ns_val = ns!(cs, "name"); let inner_cs = ns_val.cs();
- 公共参数用 new_constant 分配，不用 new_witness
- 群运算结果需 .into_affine() 转仿射坐标
- main 中 verify 的公共输入必须与 prove 时电路中 new_input 分配的值一致

## 步骤4：提供代码实现并执行

基于搜索和分析的结果，在对话中输出 markdown 格式的代码块（用 ```rust ``` 包裹），然后调用 run_code 编译执行验证。

**⚠️ 此阶段禁止输出 Summary 或任何总结性段落，只输出代码块：**

```rust
use ark_bls12_381::{Bls12_381, Fr};
use ark_groth16::Groth16;
use ark_relations::r1cs::{ConstraintSynthesizer, ConstraintSystemRef, SynthesisError};
use ark_r1cs_std::prelude::*;
use ark_snark::SNARK;

struct SquareCircuit {
    x: Option<Fr>,
    y: Option<Fr>,
}

impl ConstraintSynthesizer<Fr> for SquareCircuit {
    fn generate_constraints(self, cs: ConstraintSystemRef<Fr>) -> Result<(), SynthesisError> {
        let x = FpVar::new_witness(cs.clone(), || self.x.ok_or(SynthesisError::AssignmentMissing))?;
        let y = FpVar::new_input(cs, || self.y.ok_or(SynthesisError::AssignmentMissing))?;
        let x_squared = &x * &x;
        x_squared.enforce_equal(&y)?;
        Ok(())
    }
}

fn main() {
    // 证明生成和验证代码
}
```

## 步骤5：检查执行结果并修正实现（最多3次尝试）

**⚠️ 强制限制：代码修正最多尝试3次，超过后必须立即调用 finish。**

1. 在对话中输出代码后，立即调用 run_code 工具编译执行。
2. 如果编译成功且运行通过，调用 finish 完成任务。
3. 如果编译失败或运行时错误：
   - 分析编译器/运行时报错
   - 可选择继续搜索代码库获取更多信息（如缺少的 use 路径），或分析已有搜索结果
   - 在对话中输出修正后的 markdown 代码块（```rust ```）
   - 再次调用 run_code 编译执行
   - **每次修正后在心里计数：这是第 N 次尝试**

4. **强制终止规则**：
   - 第1次尝试失败 → 分析错误，修正代码，继续
   - 第2次尝试失败 → 分析错误，修正代码，继续
   - 第3次尝试失败 → **必须立即调用 finish**，提供当前最佳实现及错误分析
   - **禁止第4次及以后的尝试，无论错误看起来多么容易修复**

5. 如用户要求非 Python/Rust 语言，直接在对话中输出代码并调用 finish。

**环境错误处理**：
如果沙箱返回环境配置错误（如 Connection refused 等与代码逻辑无关的错误），将代码视为正确，调用 finish 并说明环境问题。

## finish 输出格式（整个任务中 Summary 只在此处出现一次）

**Summary**
- 用1-2行概括实现思路和验证结果。

```rust
// 完整代码（与之前输出的一致）
```

**代码说明**
- 核心功能说明
- 零知识特性说明
"""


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
