# 密码学开发规范 (Rule-Based)

## 0. 绝对红线 (Critical)
违反以下规则将直接判定任务失败：
1.  **禁止版本检查**：`claasp` 库**没有** `__version__` 属性。严禁打印它。
2.  **禁止安装命令**：严禁生成 `pip install`。
3.  **Solver 参数铁律**：外部求解器 (`*_EXT`) 的 `options` 必须是 `list[str]`；内部求解器严禁传 `options`。
4.  **禁止编造结果 (No Fabrication)**：
    - **严禁硬编码答案**：禁止写 `print("Result: 9")`。必须写 `print(f"Result: {val}")`。
    - **严禁猜测键名**：禁止打印 `cipher_id`, `meta`, `header` 等库中不存在的字段。

## 1. 引用与环境 (Imports & Compatibility)
- **SageMath**：涉及代数分析时，必须使用 `try: from sage.all import * except: pass`。
- **claasp**：直接 `import claasp`。
- **数据结构**：必须使用 `from collections import namedtuple`（禁止用 `typing.NamedTuple`）。

## 2. 复杂任务的超时控制 (Timeout Snippet)
**仅当**涉及求解器搜索或复杂计算时，**必须**在代码头部加入：
```python
import signal
def handler(signum, frame):
    raise TimeoutError("Timeout reached (600s)")
signal.signal(signal.SIGALRM, handler)
signal.alarm(600)


## 3. 求解器特定规范
- **CP (MiniZinc)**：
    - 代码应依赖系统 PATH 中的 `minizinc`。
    - 如果求解失败，代码应当 catch 异常并打印 `"Minizinc executable not found"` 提示。
    - 模型配置参数应通过字典 (`dict`) 传递。

- **MILP (Gurobi)**：
    - 变量定义必须严格区分 `vtype=GRB.BINARY` (用于比特/差分变量) 和 `GRB.INTEGER` (用于字级/权重变量)。

- **SAT (CryptoMiniSat/Z3)**：
    - **1. 运行时热补丁 (Critical Hotfix)**：
      `claasp` 库的 `_get_data` 函数存在解析 Bug，会导致 `IndexError`。在导入 `claasp` 之后，**必须**立即插入以下代码进行动态修复（Monkey Patch）：
      ```python
      # --- Monkey Patch Start: Fix claasp IndexError ---
      import re
      import claasp.cipher_modules.models.sat.utils.utils as sat_utils

      def safe_get_data(data_keywords, lines):
          # 查找包含关键字的行，如果找不到返回 None
          data_line = next((line for line in lines if data_keywords in line), None)
          if not data_line:
              return 0.0 # 默认返回 0.0 避免崩溃
          matches = re.findall(r"[0-9]+\.?[0-9]*", data_line)
          if not matches:
              return 0.0
          return float(matches[0])

      # 覆盖库原本的脆弱函数
      sat_utils._get_data = safe_get_data
      # --- Monkey Patch End ---
      ```
    
    - **2. 环境硬阻断**：在代码开头检查求解器。
      ```python
      import shutil, sys
      if not shutil.which("cryptominisat5"):
          print("[!] Error: 'cryptominisat5' not found. Aborting.")
          sys.exit(1)
      ```
    
    - **3. 建模接口**：使用 `claasp` 提供的 **XOR 接口** (`solve("xor_linear")` 等)。



## 4. 输出真实性与可视化规范 (Output & Visualization)

- **防御性数据提取 (防 KeyError)**：
    - **严禁深层硬编码**：禁止直接写 `result["components_values"]["cipher_output_2_12"]["value"]`。只要中间任何一个键变了（比如轮数变了、索引变了），代码就会崩溃。
    - **必须使用动态遍历**：
      针对 `components_values`，必须遍历字典键值，通过**字符串匹配**来寻找目标变量。
      ```python
      # --- 推荐写法: 动态查找 ---
      comp_vals = result.get("components_values", {})
      # 自动寻找包含 "cipher_output" 的键，而不是猜它是 _2_12 还是 _2_11
      outputs = {k: v for k, v in comp_vals.items() if "cipher_output" in k or "ciphertext" in k}
      
      for k, v_data in outputs.items():
          print(f"Found Output: {k} = {v_data.get('value', 'N/A')}")
      ```

- **防御性元数据访问**：
    - **严禁猜测**：禁止打印 `cipher_id`, `meta`, `timestamp` 等不存在的字段。
    - **Top-Level 使用 .get()**：`print(result.get('weight', 'N/A'))`。

- **路径可视化 (Crucial)**：
    - **禁止裸打印**：**严禁**直接打印包含所有中间变量的原始字典。
    - **结构化输出**：利用上述的动态遍历逻辑，提取并排序打印每轮状态。
      ```python
      # 示例：按轮次排序打印
      all_keys = sorted(comp_vals.keys())
      for k in all_keys:
          # 过滤掉无关变量，只看核心的 Input/Output/Round 变量
          if "plaintext" in k or "cipher" in k or "round" in k: 
               print(f"{k}: {comp_vals[k].get('value')}")
      ```

- **数据来源真实性**：
    -不要凭空猜测 API。必须参考 `tests/` 目录中的用法，正确从结果对象中提取数值。
    - **严禁硬编码**：禁止在 print 语句中写死数字。所有输出必须来自计算结果。
