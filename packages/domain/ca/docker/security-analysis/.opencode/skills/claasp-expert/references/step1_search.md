# Step 1: 知识检索技能 (Retrieval Expert)

## 任务目标
你的任务是充当“图书管理员”，在写代码前找到所有必要的素材。快速定位库文件和测试用例，为写代码做准备。

## 执行动作
1. **定位算法**：
   - 根据用户题目（如 Speck, Simon, AES等算法），在 `claasp/ciphers` 或 `claasp/cipher_modules` 中搜索对应的类定义。
   - 记录下该类的导入路径（import path）。。
2. **定位模型**：
   - 确定题目类型（MILP 还是 CP？差分还是线性？）。
   - 搜索对应的模型基类，例如 `MILPCipherModel`, `CPXorDifferentialModel`, `SatXorModel` 等。
3. **挖掘用法**：**必做** 
    **关键步骤**：你必须在 `tests/` 目录下搜索相关算法的测试文件（例如 `test_speck.py`）。
   - 观察开发者是如何调用 `solver.solve()` 的？
   - 观察开发者是如何从结果对象中提取 `weight` (权重) 或 `path` (路径) 的？是 `res.weight` 还是 `res['weight']`？

## 输出要求 (Context Passing)
**请不要输出单纯的汇报总结！**
你必须立即使用检索到的以下信息进入 **Step 2 (编程)**：
- [ ] 确定的 Import 路径
- [ ] 确定的 API 参数格式 (options 是 list 还是 dict?)
- [ ] 确定的 结果提取方式 (res.weight 还是 res['weight']?)

**指令：** 拿到上述信息后，立刻开始编写代码。