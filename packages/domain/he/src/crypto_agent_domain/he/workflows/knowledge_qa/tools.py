# ----------------- [新增] 专业咨询工具集 (开启 return_direct=True) -----------------
import math
from typing import List

from langchain_core.tools import tool

# ----------------- [新增] 内部辅助逻辑: EVA Lite 算法复刻 -----------------

# 同态加密安全标准表 (128-bit Security, Ternary Secret)
# Key: PolyModulusDegree (N)
# Value: Max CoeffModulusBitCount (Total LogQ)
HE_STD_128_BIT = {4096: 109, 8192: 218, 16384: 438, 32768: 881}


class CiphertextSimulator:
    """
    模拟密文对象，不进行真实计算，只追踪乘法深度。
    用于替代 EVA 编译器的深度分析功能。
    """

    def __init__(self, depth=0, scale_bits=40):
        self.depth = depth
        self.scale_bits = scale_bits

    def __add__(self, other):
        # 加法不增加深度，取两者最大深度
        other_depth = other.depth if isinstance(other, CiphertextSimulator) else 0
        return CiphertextSimulator(max(self.depth, other_depth), self.scale_bits)

    def __sub__(self, other):
        return self.__add__(other)

    def __mul__(self, other):
        # 如果是乘以常数 (int/float)，通常视为不增加深度 (或消耗极小)
        if not isinstance(other, CiphertextSimulator):
            return CiphertextSimulator(self.depth, self.scale_bits)

        # 密文 * 密文：深度 + 1 (模拟 Rescaling 操作)
        new_depth = max(self.depth, other.depth) + 1
        return CiphertextSimulator(new_depth, self.scale_bits)

    def __pow__(self, power):
        # 幂运算深度增加 ceil(log2(power))
        if isinstance(power, int):
            added_depth = math.ceil(math.log2(power))
            return CiphertextSimulator(self.depth + added_depth, self.scale_bits)
        # 非整数幂保守估计 +1
        return CiphertextSimulator(self.depth + 1, self.scale_bits)

    # 支持常数左乘/左加 (如 3 * x)
    def __radd__(self, other):
        return self.__add__(other)

    def __rsub__(self, other):
        return self.__add__(other)

    def __rmul__(self, other):
        # 常数乘法不增加深度
        return CiphertextSimulator(self.depth, self.scale_bits)


@tool(return_direct=False)
def recommend_ckks_parameters(expression: str):
    """
    Analyzes a mathematical expression to recommend optimal CKKS encryption parameters (N, Q).
    Uses a static analysis method (EVA-Lite) to calculate multiplicative depth and modulus chain.

    Args:
        expression: A valid Python mathematical expression string using 'x' as the input variable.
                    Examples: "3*x**2 + 5*x - 2", "x**4 + x**2 + 1"

    Returns:
        A report containing the recommended PolyModulusDegree (N) and CoeffModulus (Q) chain.
    """
    print(f"--- [EVA-Lite Tool] Calculating parameters for: {expression} ---")
    try:
        # Step A: 静态分析深度
        # 模拟输入 x，假设初始 Scale 为 40
        x = CiphertextSimulator(depth=0, scale_bits=40)

        # 在沙箱中评估表达式
        # 仅允许访问 x 和基本数学函数，确保安全
        safe_dict = {"x": x, "__builtins__": None}
        try:
            result_obj = eval(expression, safe_dict)
        except NameError as ne:
            # 尝试处理 math.exp 等情况，虽然 CKKS 原生不支持非多项式，但防报错
            return f"Error: Expression contains unsupported functions. Please use polynomial approximation (e.g., Taylor series). Details: {ne}"

        if isinstance(result_obj, CiphertextSimulator):
            depth = result_obj.depth
        else:
            depth = 0  # 结果是常数

        # Step B: 组装模数链 (参考 EVA C++ 逻辑)
        # 1. 关键素数 (Key Prime) - 通常 60 bit
        # 2. 输出素数 (Output Prime) - 60 bit (包含 Scale 40 + Range 20)
        # 3. 中间层 (Rescaling Primes) - 每一层深度对应一个 Scale 位宽的素数 (40 bit)

        scale = 40
        first_mod = 60
        last_mod = 60

        # Q_chain = [First, Middle..., Last]
        # 这里的顺序对应 SEAL 的 coefficient modulus 定义
        # 注意：深度为0时，至少需要 [60, 60]
        if depth == 0:
            q_chain_bits = [first_mod, last_mod]
        else:
            q_chain_bits = [first_mod] + [scale] * depth + [last_mod]

        total_bits = sum(q_chain_bits)

        # Step C: 选择 N (查表法)
        recommended_N = 32768  # 默认兜底
        found_N = False
        for n_val, max_bits in sorted(HE_STD_128_BIT.items()):
            if total_bits <= max_bits:
                recommended_N = n_val
                found_N = True
                break

        if not found_N:
            return f"Warning: The expression depth ({depth}) is too high. Required {total_bits} bits, but max supported is {HE_STD_128_BIT[32768]}. Please reduce complexity."

        # Step D: 生成报告
        report = (
            f"### EVA Parameter Recommendation Report (Lite)\n"
            f"Based on the multiplicative depth of `{expression}`:\n"
            f"- **Calculated Depth**: {depth}\n"
            f"- **PolyModulusDegree (N)**: {recommended_N}\n"
            f"- **CoeffModulus Chain (Q)**: {q_chain_bits}\n"
            f"- **Total Security Bits**: {total_bits}\n"
            f"--------------------------------------------------\n"
            f"**INSTRUCTION FOR CODING AGENT**:\n"
            f"Use these EXACT parameters when initializing the encryption context.\n"
            f"Do NOT guess the modulus chain. Use `vector<int>{{{str(q_chain_bits)[1:-1]}}}`."
        )
        return report

    except Exception as e:
        return f"Parameter calculation failed: {str(e)}. Please check the expression syntax (e.g., use 'x**2' not 'x^2')."


@tool(return_direct=False)
def evaluate_context_metrics(poly_modulus_degree: int, coeff_modulus_bits: List[int]):
    """
    Audits security and estimates memory usage for HE parameters.
    Args:
        poly_modulus_degree: N (e.g., 8192)
        coeff_modulus_bits: List of prime bit sizes (e.g., [60, 40, 40, 60]).
    """
    N = poly_modulus_degree
    total_bits = sum(coeff_modulus_bits)
    # 获取该 N 下的最大安全位宽
    limit = HE_STD_128_BIT.get(N, 0)
    # 如果 N > 32768，做一个简单的估算
    if N > 32768:
        limit = 2000

    sec_status = (
        "✅ PASS (128-bit Secure)"
        if total_bits <= limit
        else f"❌ INSECURE (Total {total_bits} > Max {limit} bits)"
    )

    # 估算密钥大小 (Relin + Galois + Public)
    # 粗略公式: N * num_primes * 8 bytes * 30 (倍数因子)
    mem_mb = (N * len(coeff_modulus_bits) * 8 * 30) / (1024 * 1024)

    return (
        f"### Security & Resource Audit\n"
        f"- **Security Status**: {sec_status}\n"
        f"- **Est. Key Memory**: ~{mem_mb:.1f} MB\n"
        f"- **Recommendation**: {'Proceed' if 'PASS' in sec_status else 'Reduce parameters immediately'}"
    )


@tool(return_direct=False)
def select_he_scheme(
    data_type: str, req_operation: str, precision: str = "approximate"
):
    """
    Recommends the appropriate Homomorphic Encryption scheme (CKKS, BFV/BGV, TFHE)
    based on data type and required operations.

    Args:
        data_type: 'float' (real numbers), 'int' (integers), or 'bool' (binary).
        req_operation: Main operation type ('arithmetic', 'comparison', 'bitwise', 'lookup').
        precision: 'approximate' (allow small error, e.g. 1e-5) or 'exact' (no error allowed).
    """
    data_type = data_type.lower()
    req_operation = req_operation.lower()
    precision = precision.lower()

    recommendation = ""
    reasoning = ""
    libraries = []

    # --- 决策逻辑树 ---

    # 分支 1: 浮点数/实数数据
    if "float" in data_type:
        if req_operation in ["comparison", "bitwise", "lookup"]:
            return (
                "❌ **CRITICAL CONFLICT**: CKKS scheme handles floats but CANNOT perform efficient comparison, "
                "bitwise operations, or table lookups. \n"
                "**Solution**: \n"
                "1. Change logic to polynomial approximation (use `approximate_non_linear_func`).\n"
                "2. Or perform these operations on the client side after decryption.\n"
                "3. Or use MPC-HE hybrid protocols (complex)."
            )
        else:
            recommendation = "CKKS"
            reasoning = "CKKS is the ONLY standard scheme that natively supports approximate arithmetic on real/complex numbers via scaling factors."
            libraries = ["Microsoft SEAL", "OpenFHE", "TenSEAL", "Lattigo"]

    # 分支 2: 整数数据
    elif "int" in data_type:
        # 子分支: 需要算术运算 (加减乘)
        if req_operation == "arithmetic":
            if precision == "exact":
                recommendation = "BFV or BGV"
                reasoning = "Modular arithmetic schemes (BFV/BGV) guarantee exact results for integers, ideal for financial/counting tasks."
                libraries = [
                    "Microsoft SEAL (BFV)",
                    "OpenFHE (BFV/BGV)",
                    "Lattigo (BFV/BGV)",
                ]
            else:
                recommendation = "CKKS (Quantized)"
                reasoning = "If small errors are acceptable, treating integers as floats in CKKS can sometimes be more efficient for deep computations, but BFV is safer."
                libraries = ["Microsoft SEAL", "OpenFHE"]

        # 子分支: 需要比较/位运算/查表
        elif req_operation in ["comparison", "bitwise", "lookup"]:
            recommendation = "TFHE or FHEW"
            reasoning = "Standard HE (CKKS/BFV) cannot efficiently handle non-linear operations like 'a > b'. TFHE uses programmable bootstrapping to implement exact boolean/lookup gates."
            libraries = ["TFHE-rs", "OpenFHE (BinFHE)", "Concrete"]

    # 分支 3: 布尔/二进制数据
    elif "bool" in data_type:
        recommendation = "TFHE or FHEW"
        reasoning = "These schemes are optimized for binary logic gates (AND, OR, XOR) and are much faster than BFV for pure boolean circuits."
        libraries = ["TFHE-rs", "OpenFHE (BinFHE)"]

    else:
        return f"❓ Unknown data type: {data_type}. Supported: int, float, bool."

    return (
        f"### HE Scheme Selection Advisor\n"
        f"- **Recommended Scheme**: **{recommendation}**\n"
        f"- **Reasoning**: {reasoning}\n"
        f"- **Suggested Libraries**: {', '.join(libraries)}\n"
        f"--------------------------------------------------\n"
        f"**INSTRUCTION FOR CODING AGENT**:\n"
        f"Strictly use the **{recommendation}** scheme. \n"
        f"Do NOT attempt to use incompatible schemes (e.g., do not use CKKS for integer comparisons or BFV for floating point data)."
    )
