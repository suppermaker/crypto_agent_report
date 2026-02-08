# Step 2: 规范编程技能 (Coding Expert)

## 核心法则：模仿胜于创造
你必须像一个“抄作业”的学生一样，从 `tests/` 目录中找到标准答案并修改。

## 强制执行清单

### 1. 测试用例优先
- 必须检索 `tests/` 下同类算法的测试文件。
- **指令**：注释中注明：“本代码参考了 tests/xxx.py 的调用逻辑”。

### 2. API 调用铁律
- **参数**：严格照搬测试用例格式（如 `options` 必须是列表）。
- **返回**：看测试用例怎么断言结果（是 `res.x` 还是 `res['x']`），不要猜。

### 3. 防御性编程
- 使用 `result.get('key')` 而非 `result['key']`。
- 所有 Solver 调用必须包裹在 `try...except` 中。

### 4. 禁止事项
- 🚫 严禁猜测类属性（如 `result.cipher_id`）。
- 🚫 严禁在没有检索 `tests/` 的情况下直接实例化复杂模型。

### 5. 结果导向输出规范 (Result-Oriented Output) —— [关键修改]
**你必须根据题目类型，在脚本末尾编写专门的“答案提取代码”：**

- **类型 A：求最值/计数 (Optimization/Counting)**
  - *题目特征*：“最小权重是多少”、“有多少条路径”。
  - *提取逻辑*：
    ```python
    # 针对 Gurobi/MILP
    if 'model' in locals() and hasattr(model, 'Status') and model.Status == 2: # GRB.OPTIMAL
    print(f"FINAL_RESULT: Optimization Finished. Min Weight = {model.ObjVal}")
    # 针对 SAT/CP (通用)
    elif 'result' in locals() and result and result.get('status') == True:
    print(f"FINAL_RESULT: Optimization Finished. Total Weight = {result.get('weight', 'N/A')}")
    ```

- **类型 B：求具体路径 (Path Search)**
  - *题目特征*：“给出一条差分路径”、“打印详细步骤”。
  - *提取逻辑*：
  ```python
    if result and result.get('status') == True:
        print("FINAL_RESULT: Differential Path Found:")
        # 必须编写循环，严禁直接打印巨大的 result 字典
        # 请根据实际的模型变量名(如 x_i, y_i, val_i)修改下方提取逻辑
        for r in range(rounds):
            # 伪代码示例：从 result['components_values'] 或 model 变量中提取
            # x_val = get_val_from_result(f"x_{r}") 
            print(f"Round {r}: Input=..., Output=...") 
    else:
        print("FINAL_RESULT: No Path Found.")
  ```
    - 必须编写 `for r in range(rounds):` 循环。
    - 必须打印每一轮的核心状态（如 $L_i, R_i$）。
    - 格式：`print(f"Round {r}: Input=0x{...}, Output=0x{...}")`。

- **类型 C：验证存在性/不可能差分 (Existence/Impossible)**
  - *题目特征*：“是否存在”、“验证不可能差分”。
  - *提取逻辑*：
    - **SAT (有解)** -> 打印 `【最终结果】结论: 存在 (Possible)`。
    - **UNSAT (无解)** -> 打印 `【最终结果】结论: 不存在/不可能 (Impossible)`。
    - **寻找矛盾** -> 打印 `【最终结果】在第 X bit 发现矛盾 (Contradiction found at bit X)`。
  ```python
  # 这里的 status/is_satisfiable 需根据 Solver 返回值确定
    if status == True:
        print("FINAL_RESULT: Possible (Path Exists - Not an Impossible Differential)")
    else:
        print("FINAL_RESULT: Impossible (Contradiction Found)")
    # 如果是在循环比特寻找矛盾，请打印具体位置：
    # print(f"FINAL_RESULT: Contradiction found at bit {bit_index}")
  ```