---
name: crypto-code-generate
description: 面向密码学领域的通用代码生成技能，将自然语言的密码学问题转化为可执行、可复现的代码，支持分析、实验、模拟与验证，优先保证正确性与工程可控性。
---


# Crypto CodeGenerate Skill


（通用密码学代码生成 Skill）
强制约束：所有输出文本（注释、说明、报错信息、打印日志）必须使用中文，代码标识符可保留英文规范，依赖声明、功能说明统一采用中文表述。
------

## 1. 基本信息

```
name: crypto-code-generate
type: code_generation
domain: cryptography
version: 1.1
capabilities:
  - pure_python
  - optional_claasp
  - optional_sagemath
```

------

## 2. Skill 定位（Purpose）

**crypto-code-generate** 是一个面向密码学领域的**通用代码生成 Skill**，用于：

- 直接理解用户给出的自然语言密码学问题
- 将抽象的密码学描述转化为 **可执行、可复现的代码**
- 支持分析、实验、模拟、验证等工程化需求

> 本 Skill 的关注重点是：
>  **“从自然语言正确生成密码学相关代码”**
>  而不是对密码算法或系统的安全性做最终评估。

------

## 3. 设计原则（Design Principles）

### 3.1 自然语言优先

- Skill 直接接收用户的原始自然语言输入
- 不要求调用方预先完成形式化建模

------

### 3.2 问题无关性

- 不绑定特定密码体制（RSA / ECC / SPN / ARX / LWE 等）
- 不假设具体攻击模型或安全假设

------

### 3.3 可执行性优先

- 输出必须是 **完整、可运行的代码**
- 避免只给伪代码或论文级推导

------

### 3.4 工程可控性

- 不擅自补全关键密码参数
- 不引入未声明的第三方依赖
- 不隐式改变用户问题假设

------

### 3.5 密码学库感知与使用策略（Library Awareness & Policy）

Skill 能够**感知并使用当前运行环境中已安装的密码学相关库**，并根据问题类型选择合适的实现路径。

#### 3.5.1 当前环境中默认可用的密码学库

在标准运行环境中，以下库被视为 **默认可用**：

- **`SageMath`**
  - 作为主要数学与密码学建模系统
  - 用于有限域、代数结构、ECC、LWE 等分析
- **`claasp`**
  - 用于对称密码（SPN / ARX）的结构化建模
  - 支持轮函数、组件、约束模型的自动生成
- **`cryptographic_estimators`**
  - 用于密码参数的安全级别与复杂度估计
- **`lattice-estimator`**
  - 用于格密码相关攻击成本建模

Skill 在生成代码时 **可以默认使用上述库**，无需额外确认。

------

#### 3.5.2 非默认提供的外部求解器（Optional / External）

以下库 **不被假定为已安装**，仅在用户明确要求或显式声明环境支持时使用：

- `z3`
- `pysat`
- 其他 SAT / SMT / MILP 求解器

若生成代码依赖这些库，**必须显式声明依赖并说明用途**。

------

## 4. 适用场景（When to Use）

当用户提出以下类型需求时，应调用本 Skill：

- “帮我实现一个密码学相关的计算或实验”
- “根据这些参数写一段分析代码”
- “把某个密码学模型用代码实现出来”
- “验证某个密码学假设或结论”

------

## 5. 非目标（Out of Scope）

本 Skill **不负责**：

- 与用户反复澄清需求
- 主观猜测或补全关键密码参数
- 对系统安全性给出最终背书
- 教学型、科普型长篇解释

------

## 6. 输入规范（Input Contract）

### 6.1 输入形式

Skill 直接接收用户原始自然语言输入，例如：

- 自然语言描述
- 数学公式（LaTeX / 文本）
- 参数列表混合描述
- 简要背景 + 明确任务指令

**示例输入：**

> 用 claasp 建模 Speck 的第 0 轮轮函数组件，只做结构建模

------

### 6.2 输入处理要求（Skill 内部）

Skill 内部应完成：

1. 提取数学对象与参数
2. 判断信息是否足以生成代码
3. 若关键信息缺失：
   - 明确报错
   - 不自行补全

------

## 7. 输出规范（Output Contract）

### 7.1 通用要求

- 输出 **完整、可执行代码**
- 明确语言（Python / SageMath）
- 明确所有外部依赖

------

### 7.2 使用 CLAASP 时的额外要求

若生成代码 **使用了 CLAASP**，必须：

1. 在代码顶部声明依赖
2. 明确 CLAASP 的作用范围
3. 不依赖隐式全局状态

**示例：**

```
# Requires: claasp >= 0.4
# CLAASP is used only for cipher structure modeling
```

------

## 8. 代码生成示例（Examples）

------

### 示例 A：不使用 CLAASP（纯 Python）

#### 任务描述

> 生成 TEA（Tiny Encryption Algorithm）的常数组件初始化代码，
>  并验证生成的代码字符串非空，且包含十六进制常量。

------

#### 生成代码

```
import re
from typing import List


class TEAConstantCodeGenerator:
    """
    Code generation module for TEA constant initialization.
    Generates Python code as a string.
    """

    DELTA = 0x9E3779B9

    def __init__(self, key: List[int] | None = None):
        if key is None:
            self.key = [
                0xA56BABCD,
                0x0000FFFF,
                0xDEADBEEF,
                0x01234567,
            ]
        else:
            if len(key) != 4:
                raise ValueError("TEA key must contain exactly 4 words")
            self.key = key

    def generate_code(self) -> str:
        code = f'''
# TEA constant initialization

DELTA = 0x{self.DELTA:08X}

TEA_KEY = [
    0x{self.key[0]:08X},
    0x{self.key[1]:08X},
    0x{self.key[2]:08X},
    0x{self.key[3]:08X},
]
'''
        return code.strip()


def validate_generated_code(code: str):
    if not code.strip():
        raise AssertionError("Generated code is empty")
    if not re.search(r"0x[0-9A-Fa-f]+", code):
        raise AssertionError("No hexadecimal constant found")


if __name__ == "__main__":
    gen = TEAConstantCodeGenerator()
    code = gen.generate_code()
    print(code)
    validate_generated_code(code)
```

------

### 示例 B：使用 CLAASP（可选能力）

#### 任务描述

> 使用 claasp 建模 Speck 的第 0 轮组件，
>  仅用于 cipher 结构分析。

------

#### 生成代码

```
# Requires: claasp >= 0.4
# CLAASP is used only for cipher structure modeling

from claasp.ciphers.block_ciphers.speck_block_cipher import SpeckBlockCipher


def build_speck_round0_model():
    cipher = SpeckBlockCipher(
        block_bit_size=32,
        key_bit_size=64,
        number_of_rounds=1
    )

    round0 = cipher.rounds[0]

    print("=== Speck Round 0 Components ===")
    for comp in round0.components:
        print(f"- {comp.name}: {type(comp).__name__}")

    return cipher


if __name__ == "__main__":
    build_speck_round0_model()
```

------

#### 说明

- CLAASP **仅用于**：
  - Cipher / Round / Component 建模
- 不涉及：
  - 自动攻击
  - MILP / SAT 求解
- 可被纯 Python 实现替代

------

## 9. 内部决策逻辑（非对外接口）

```
1. 用户是否明确要求使用 claasp？
   ├─ 是 → 使用 claasp
   └─ 否 →
        2. 是否属于 cipher / component / trail 建模？
           ├─ 是 → 可选使用 claasp（需显式声明）
           └─ 否 → 纯 Python / SageMath
```

------

## 10. 总结

- **crypto-code-generate** 是密码学智能体的基础代码生成能力
- CLAASP 是 **可选加速器，而非强依赖**
- Skill 始终以：
  - 正确性
  - 可执行性
  - 工程可控性
     为第一优先级