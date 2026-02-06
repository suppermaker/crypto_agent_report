import os

from daytona import CreateSandboxFromImageParams, Daytona, DaytonaConfig


def main():
    api_key = os.getenv("DAYTONA_API_KEY")
    if not api_key:
        pass  # 或者手动填入

    config = DaytonaConfig(api_key=api_key)
    daytona = Daytona(config=config)

    print("正在启动 FHE 专用沙箱...")

    # 1. 创建沙箱
    sandbox_params = CreateSandboxFromImageParams(image="dcims/fhe-env:v1")
    sandbox = daytona.create(sandbox_params)
    print(f"沙箱已创建，ID: {sandbox.id}")

    try:
        # --- 测试 TenSEAL (Python) ---
        print("\n[测试 1] 验证 TenSEAL:")
        code_tenseal = """
import tenseal as ts
context = ts.context(ts.SCHEME_TYPE.CKKS, poly_modulus_degree=8192, coeff_mod_bit_sizes=[60, 40, 40, 60])
context.global_scale = 2**40
v1 = [0, 1, 2, 3, 4]
enc_v1 = ts.ckks_vector(context, v1)
print(f"TenSEAL 加密向量创建成功，大小: {enc_v1.size()}")
"""
        res1 = sandbox.process.code_run(code_tenseal)
        print("运行结果:", res1.result)

        # [修复] 使用 exit_code 判断成功与否
        if res1.exit_code != 0:
            print(f"❌ TenSEAL 测试失败 (Code: {res1.exit_code})")
        else:
            print("✅ TenSEAL 测试通过")

        # --- 测试 OpenFHE (C++ 验证) ---
        print("\n[测试 2] 验证 OpenFHE 安装:")
        res2 = sandbox.process.exec("ls /usr/local/include/openfhe")

        # 同样检查退出码
        if res2.exit_code == 0 and "pke" in res2.result:
            print("✅ OpenFHE 头文件检测存在。")
        else:
            print(f"❌ OpenFHE 未找到 (Code: {res2.exit_code})")
            print("Output:", res2.result)

    finally:
        print("\n正在清理资源...")
        if hasattr(daytona, "remove"):
            daytona.remove(sandbox.id)
        elif hasattr(daytona, "remove_sandbox"):
            daytona.remove_sandbox(sandbox.id)
        print("清理完成。")


if __name__ == "__main__":
    main()
