---
name: crypto-sd-reduction-analyzer
description: 分析用户提供的密码算法或数学问题，将其归约为一般的伴随式译码（Syndrome Decoding, SD）问题，生成 Python 代码计算攻击复杂度，执行并返回分析报告。主要用于分析密码算法对已知攻击的比特安全性。当用户只要求计算攻击复杂度时，选择该skill。
---

# 密码算法 SD 归约与安全性分析 (Crypto SD Reduction & Analysis)

本 Skill 用于处理基于编码理论（Code-based）或可归约为 SD 问题的密码算法（如 BIKE, HQC, McEliece, 或用户自定义的 LWE/LPN 变体）。

## 处理流程 (Process)
1.  **分析用户需求**：
    * **安全等级 (Levels)**：从用户输入中提取等级参数（如 128, 192, 256）。如果用户未指定或提到“全部”，则默认为 "全部"。
    * **攻击算法 (Attacks)**：提取用户想使用的特定 ISD 算法（如 Prange, Stern, Dumer 等）。如果未指定，则默认为"全部"。

2.  **数学分析与归约 (Analysis & Reduction)**：
    * **理解算法**：分析用户输入的算法结构（生成矩阵 $G$，校验矩阵 $H$，错误权重 $w$ 等）。
    * **参数映射**：将该算法的具体参数 $(n, k, \dots)$ 映射为标准 SD 问题参数三元组 $(N, K, W)$。
        * $N$: 码长 (Code length)
        * $K$: 维度 (Dimension)
        * $W$: 错误权重 (Error weight)
    * **输出解释**：在生成代码前，**必须**先向用户解释归约过程（例如：“对于 $HQC-128$，由于是准循环结构，SD 长度 $N$ 归约为 $2n$...”）。

3.  **代码构建 (Code Construction)**：
    * 基于分析出的参数，参考`hqc_estimator.py`代码编写代码，然后运行。
    * 代码需包含：依赖检查、SD 实例构造、SDEstimator 调用、结果解析。
    * 代码必须保存至 `./code`。

4.  **运行与分析 (Execution & Reporting)**：
    * 执行生成的脚本，每次运行脚本的时间限为5min。
    * 捕获输出，提取“比特安全性 (Time complexity in bits)”。
    * 向用户总结最终的安全等级并提供比特安全性结果。
    * 若脚本运行时间超时，则向用户提供代码，并告知用户运行脚本所需的环境以及步骤。如果用户要求代码，则必须提供已经写出的代码文件。



