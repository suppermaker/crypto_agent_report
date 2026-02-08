#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys, os, signal, shutil, re, time

# [Env Fix 1] SageMath 兼容导入
try:
    from sage.all import *
except ImportError:
    pass

# [Env Fix 2] 动态修复 claasp 库的解析 Bug (Monkey Patch)
# Agent 无需操心此处，模板自动执行
try:
    import claasp
    import claasp.cipher_modules.models.sat.utils.utils as sat_utils
    def safe_get_data(kw, lines):
        line = next((l for l in lines if kw in l), None)
        if not line: return 0.0
        m = re.findall(r"[0-9]+\.?[0-9]*", line)
        return float(m[0]) if m else 0.0
    sat_utils._get_data = safe_get_data
except ImportError:
    pass

# [Env Fix 3] 超时控制 (10分钟)
def timeout_handler(signum, frame):
    raise TimeoutError("Calculation timed out (600s).")
signal.signal(signal.SIGALRM, timeout_handler)
signal.alarm(600)

def main():
    print("[*] Task Started.")
    # [Env Fix 4] 求解器预检
    if not shutil.which("cryptominisat5") and not shutil.which("minizinc"):
        print("[!] Warning: Solvers (cryptominisat5/minizinc) not found in PATH.")

    try:
        # ==========================================
        # [USER LOGIC START]
        # Agent 将在下方填充具体的建模与求解代码
        # ==========================================
         
        # 导入必要的模块
        from claasp.ciphers.block_ciphers.speck_block_cipher import SpeckBlockCipher
        from claasp.cipher_modules.models.milp.milp_models.milp_xor_differential_model import MilpXorDifferentialModel

        # 创建3轮的Speck实例 (使用默认参数: block=32, key=64)
        speck = SpeckBlockCipher(number_of_rounds=3)

        # 创建MILP差分模型
        milp = MilpXorDifferentialModel(speck)

        # 搜索任意一条有效差分路径
        result = milp.find_one_xor_differential_trail()

        # 输出结果
        print(f"Weight: {result['total_weight']}")
        print("Path found successfully.")

        # ==========================================
        # [USER LOGIC END]
        # ==========================================
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"[!] Critical Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()