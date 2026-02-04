#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os
import math
import argparse
from math import inf
from typing import Any, Dict, List, Optional, Tuple

# ==============================================================================
# 1. 动态加载库与环境检查
# ==============================================================================
try:
    import pandas as pd
    # 简单测试 pandas 是否可用
    _ = pd.DataFrame() 
    HAS_PANDAS = True
except (ImportError, AttributeError, RuntimeError):
    HAS_PANDAS = False

def setup_path():
    # If running from project root, cryptographic_estimators should be importable
    # if it is in the current directory.
    current_dir = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, current_dir)

setup_path()

try:
    from cryptographic_estimators.SDEstimator import SDEstimator
except ImportError:
    # Fallback: try to add the current directory explicitly if not already added
    sys.path.append(os.getcwd())
    try:
        from cryptographic_estimators.SDEstimator import SDEstimator
    except ImportError:
        print("[!] Error: Cannot import 'cryptographic_estimators'. Please check path.")
        sys.exit(1)

# ==============================================================================
# 2. HQC 参数
# ==============================================================================
HQC_PARAMS = {
    128: {"n": 17669, "omega": 66,  "omega_r": 75},
    192: {"n": 35851, "omega": 100, "omega_r": 114},
    256: {"n": 57637, "omega": 131, "omega_r": 149}
}

DEFAULT_ATTACKS = ["Prange", "Stern", "Dumer", "MayOzerov", "BothMay"]
HEAVY_ALGOS = {"BallCollision", "BJMM", "BJMMplus", "BJMMdw", "BJMMpdw"}

def qcsd_to_sd(mode: int, n: int, omega: int, omega_r: int) -> Tuple[int, int, int]:
    if mode == 2: return 2 * n, n, 2 * omega
    elif mode == 3: return 3 * n, n, 3 * omega_r
    raise ValueError("Mode must be 2 or 3")

# ==============================================================================
# 3. 核心工具函数 (提取 Time 和 Memory)
# ==============================================================================

def get_algo_map(E: Any) -> Dict[str, Any]:
    algos = getattr(E, "algorithms", [])
    if callable(algos): algos = algos()
    mapping = {}
    for a in algos:
        name = getattr(a, "name", a.__class__.__name__)
        mapping[str(name)] = a.__class__
    return mapping

def extract_time_bits(obj: Any) -> Optional[float]:
    """提取 Time Complexity (log2)"""
    if obj is None: return None
    if isinstance(obj, (int, float)): return float(obj)
    
    keys = ["time_bits", "log2_time", "log_time", "time_complexity_bits"]
    if isinstance(obj, dict):
        for k in keys:
            if k in obj: return float(obj[k])
        if "time" in obj: return float(obj["time"])

    for k in keys:
        if hasattr(obj, k): return float(getattr(obj, k))
    
    if hasattr(obj, "time"): return float(obj.time)

    # 递归搜索
    if hasattr(obj, "values"):
        try:
            for v in obj.values():
                res = extract_time_bits(v)
                if res is not None: return res
        except: pass
    return None

def extract_memory_bits(obj: Any) -> Optional[float]:
    """提取 Memory Complexity (log2)"""
    if obj is None: return None
    if isinstance(obj, (int, float)): return float(obj)
    
    # 常见的内存键名
    keys = ["memory_bits", "log2_memory", "log_memory", "memory_complexity_bits"]
    
    if isinstance(obj, dict):
        for k in keys:
            if k in obj: return float(obj[k])
        if "memory" in obj: return float(obj["memory"])

    for k in keys:
        if hasattr(obj, k): return float(getattr(obj, k))
    
    if hasattr(obj, "memory"): return float(obj.memory)

    # 递归搜索
    if hasattr(obj, "values"):
        try:
            for v in obj.values():
                res = extract_memory_bits(v)
                if res is not None: return res
        except: pass
    return None

# ==============================================================================
# 4. 主逻辑
# ==============================================================================

def main():
    parser = argparse.ArgumentParser(description="HQC Estimator (Time & Memory)")
    parser.add_argument("--levels", nargs="+", type=str, default=["all"])
    parser.add_argument("--attacks", nargs="+", type=str, default=None)
    parser.add_argument("--include-heavy", action="store_true")
    parser.add_argument("--no-best", action="store_true")
    args = parser.parse_args()

    # --- 解析参数 ---
    if "all" in [str(x).lower() for x in args.levels]:
        target_levels = [128, 192, 256]
    else:
        target_levels = [int(x) for x in args.levels if int(x) in HQC_PARAMS]

    base_est = SDEstimator(n=1000, k=500, w=10)
    name2cls = get_algo_map(base_est)
    all_names = list(name2cls.keys())

    if args.attacks is None:
        target_attacks = DEFAULT_ATTACKS
    elif "all" in [x.lower() for x in args.attacks]:
        target_attacks = all_names if args.include_heavy else [n for n in all_names if n not in HEAVY_ALGOS]
    else:
        target_attacks = args.attacks

    print(f"[*] Calculating for Levels: {target_levels}")
    print(f"[*] Algorithms: {target_attacks}")
    print(f"[*] Output Format: {'Pandas DataFrame' if HAS_PANDAS else 'Text Table'}")
    print("-" * 60)

    table_data = []

    for level in target_levels:
        p = HQC_PARAMS[level]
        n_param = p['n']
        
        for mode in [2, 3]:
            # HQC parameters reduction to SD:
            # Mode 2 (PKE): n = 2*n_param, k = n_param, w = 2*omega
            # Mode 3 (KEM): n = 3*n_param, k = n_param, w = 3*omega_r
            # Note: HQC spec usually defines n1=n2=n. 
            # Reference: https://pqc-hqc.org/doc/hqc-specification_2022-10-25.pdf
            # Public key h = (h1, h2) where h1, h2 are in R.
            # Ciphertext c = (u, v) where u = r1 + h1*e, v = m + r2 + h2*e.
            # This can be viewed as decoding problem.
            
            # Re-checking the reduction logic in the original script:
            # if mode == 2: return 2 * n, n, 2 * omega
            # if mode == 3: return 3 * n, n, 3 * omega_r
            
            # This seems to correspond to specific analysis contexts (e.g. key recovery vs message recovery).
            # Usually HQC security relies on solving (A, sA + e) where A is public, s is secret, e is error.
            # This is standard Syndrome Decoding.
            # Code parameters are [2n, n] (Quasi-cyclic).
            
            N_sd, K_sd, w_sd = qcsd_to_sd(mode, n_param, p['omega'], p['omega_r'])
            doom_correction = 0.5 * math.log2(n_param)
            
            # 1. 运行指定算法
            for alg_name in target_attacks:
                real_name = next((k for k in name2cls.keys() if k.lower() == alg_name.lower()), None)
                if not real_name: continue

                try:
                    exclusions = [cls for nm, cls in name2cls.items() if nm != real_name]
                    runner = SDEstimator(n=N_sd, k=K_sd, w=w_sd, excluded_algorithms=exclusions)
                    
                    est_val = None
                    if hasattr(runner, "estimate"): est_val = runner.estimate()
                    elif hasattr(runner, "best_estimate"): est_val = runner.best_estimate()

                    tb = extract_time_bits(est_val)
                    mb = extract_memory_bits(est_val) # 获取内存
                    
                    row = {
                        "Level": f"HQC-{level}",
                        "Mode": mode,
                        "Algorithm": real_name,
                        "Correction": round(doom_correction, 2),
                    }

                    if tb is not None:
                        row["SD Time (bit)"] = round(tb, 2)
                        row["HQC Time (bit)"] = round(tb - doom_correction, 2)
                    else:
                        row["SD Time (bit)"] = "Error"
                        row["HQC Time (bit)"] = "Error"
                        
                    if mb is not None:
                        row["Mem Cost (bit)"] = round(mb, 2)
                    else:
                        row["Mem Cost (bit)"] = "-" # 某些算法可能不返回内存

                    table_data.append(row)

                except Exception:
                    pass

            # 2. 运行 Best
            if not args.no_best:
                try:
                    exclusions_heavy = [cls for nm, cls in name2cls.items() if nm in HEAVY_ALGOS]
                    runner_best = SDEstimator(n=N_sd, k=K_sd, w=w_sd, excluded_algorithms=exclusions_heavy)
                    
                    est_val = None
                    if hasattr(runner_best, "estimate"): est_val = runner_best.estimate()
                    else: est_val = runner_best.best_estimate()

                    tb = extract_time_bits(est_val)
                    mb = extract_memory_bits(est_val)

                    if tb:
                        row = {
                            "Level": f"HQC-{level}",
                            "Mode": mode,
                            "Algorithm": "** BEST **",
                            "Correction": round(doom_correction, 2),
                            "SD Time (bit)": round(tb, 2),
                            "HQC Time (bit)": round(tb - doom_correction, 2),
                            "Mem Cost (bit)": round(mb, 2) if mb else "-"
                        }
                        table_data.append(row)
                except Exception:
                    pass

    # --- 表格输出 ---
    print("\n" + "="*35 + " FINAL REPORT " + "="*35)
    
    # 定义显示的列
    display_cols = ["Level", "Mode", "Algorithm", "SD Time (bit)", "Correction", "HQC Time (bit)", "Mem Cost (bit)"]

    if HAS_PANDAS and table_data:
        df = pd.DataFrame(table_data)
        # 确保列存在且顺序正确
        final_cols = [c for c in display_cols if c in df.columns]
        df = df[final_cols]
        print(df.to_string(index=False))
    elif table_data:
        # 手动打印表格
        header = f"{'Level':<10} | {'Mode':<5} | {'Algorithm':<15} | {'SD Time':<10} | {'HQC Time':<10} | {'Mem Cost':<10}"
        print(header)
        print("-" * len(header))
        for row in table_data:
            t_sd = str(row.get('SD Time (bit)', '-'))
            t_hqc = str(row.get('HQC Time (bit)', '-'))
            m_cost = str(row.get('Mem Cost (bit)', '-'))
            print(f"{row['Level']:<10} | {row['Mode']:<5} | {row['Algorithm']:<15} | {t_sd:<10} | {t_hqc:<10} | {m_cost:<10}")
    else:
        print("No results generated.")
    
    print("="*84)
    print("Note: HQC Time = SD Time - Correction (Correction = 0.5 * log2(n))")

if __name__ == "__main__":
    main()
