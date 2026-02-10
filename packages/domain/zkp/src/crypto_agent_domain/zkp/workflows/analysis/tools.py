"""ZKP 协议分析工具集。

从 V2 zkp_analysis 整合，包含：
- verify_circuit_with_z3: Z3 形式化验证工具（核心）
- 支持本地执行和 Daytona 沙箱执行两种模式

工具设计原则：
1. 保持 V2 的核心逻辑不变
2. 增加对 V3 Daytona 沙箱的支持
3. 增强错误处理和超时控制
"""

import os
import sys
import subprocess
from typing import Optional

from langchain_core.tools import tool


@tool
def verify_circuit_with_z3(python_script: str) -> str:
    """使用 Z3 求解器验证 ZKP 电路/协议的安全性。
    
    执行代理生成的 Python + Z3 验证代码，用于：
    - 证明协议漏洞存在（SAT = 找到攻击向量）
    - 验证修复方案有效（UNSAT = 无法攻击）
    
    **重要警告**：
    - 代理必须提供完整、可执行的 Python 代码
    - 此工具不会自动添加 import 或修复语法错误
    - 代码必须遵循 Z3 Coding Guidelines
    
    Args:
        python_script: 完整的 Python + Z3 验证代码
        
    Returns:
        执行结果，包含：
        - ✅ 成功输出（SAT/UNSAT 及模型）
        - ❌ 错误信息（语法错误、超时等）
        
    Example:
        ```python
        from z3 import *
        solver = Solver()
        p = 97
        x, r, s, c = Ints('x r s c')
        # ... constraints ...
        result = solver.check()
        print(f"Result: {result}")
        if result == sat:
            print(f"Model: {solver.model()}")
        ```
    """
    # Step 1: 清理 Markdown 代码块包裹
    raw_code = python_script.strip()
    if raw_code.startswith("```"):
        lines = raw_code.split("\n")
        # 去掉第一行 (```python) 和最后一行 (```)
        if len(lines) >= 2:
            # 找到结束的 ```
            end_idx = len(lines) - 1
            for i in range(len(lines) - 1, 0, -1):
                if lines[i].strip() == "```":
                    end_idx = i
                    break
            raw_code = "\n".join(lines[1:end_idx])
    
    # Step 2: 调试日志
    print(f"\n[Z3 Verification] Running code (first 150 chars):\n{raw_code[:150]}...\n")
    
    # Step 3: 写入临时文件并执行
    file_name = "temp_z3_verification.py"
    try:
        with open(file_name, "w", encoding="utf-8") as f:
            f.write(raw_code)
        
        # 执行 Z3 验证代码
        result = subprocess.run(
            [sys.executable, file_name],
            capture_output=True,
            text=True,
            timeout=45,  # 45秒超时限制
            encoding="utf-8",
            errors="replace",
            env={**os.environ, "PYTHONIOENCODING": "utf-8"}
        )
        
        if result.returncode == 0:
            output = result.stdout.strip()
            if output:
                return f"✅ Z3 Verification Output:\n{output}"
            else:
                return "⚠️ Verification completed but no output. Please add print statements to show results."
        else:
            # 返回原始错误，让 LLM 自己修复
            error_msg = result.stderr.strip()
            return f"❌ Z3 Verification Error:\n{error_msg}"
    
    except subprocess.TimeoutExpired:
        return "❌ Timeout Error: Z3 verification took too long (>45 seconds). Consider simplifying the constraints or using a smaller prime field."
    
    except FileNotFoundError:
        return "❌ System Error: Python interpreter not found. Please check the environment."
    
    except Exception as e:
        return f"❌ System Error: {str(e)}"
    
    finally:
        # 清理临时文件
        if os.path.exists(file_name):
            try:
                os.remove(file_name)
            except Exception:
                pass


@tool
def analyze_protocol_structure(protocol_description: str) -> str:
    """分析 ZKP 协议的结构，提取关键组件。
    
    帮助代理理解协议的基本结构，包括：
    - 公共输入 (Public Inputs)
    - 私有见证 (Private Witness)
    - 约束系统 (Constraint System)
    - 验证方程 (Verification Equation)
    
    Args:
        protocol_description: 协议的文字描述或伪代码
        
    Returns:
        结构化的协议分析结果
    """
    # 这是一个辅助工具，主要依赖 LLM 的分析能力
    # 返回一个分析模板，引导 LLM 进行结构化分析
    
    analysis_template = f"""
## 协议结构分析模板

### 输入协议描述
```
{protocol_description}
```

### 请按以下结构分析：

#### 1. 协议类型识别
- [ ] Sigma Protocol (交互式)
- [ ] zk-SNARK (非交互式)
- [ ] zk-STARK (透明设置)
- [ ] Bulletproof (范围证明)
- [ ] 其他: _______

#### 2. 公共输入 (Instance)
列出所有公开的参数和值：
- 

#### 3. 私有见证 (Witness)
列出证明者知道但不公开的秘密：
-

#### 4. 约束系统
列出所有需要满足的约束条件：
- 

#### 5. 验证方程
写出验证者检查的核心方程：
$$
V(x, \\pi) = ?
$$

#### 6. 安全假设
协议依赖的密码学假设：
-

请根据以上模板完成分析。
"""
    return analysis_template


# 导出工具列表（供 graph.py 使用）
ANALYSIS_TOOLS = [
    verify_circuit_with_z3,
    analyze_protocol_structure,
]

__all__ = [
    "verify_circuit_with_z3",
    "analyze_protocol_structure",
    "ANALYSIS_TOOLS",
]
