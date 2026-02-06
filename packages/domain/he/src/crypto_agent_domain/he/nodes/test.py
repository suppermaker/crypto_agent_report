import os
import re
import tempfile
import textwrap

from daytona import CreateSandboxFromImageParams, Daytona, DaytonaConfig


def main():
    # 1. 配置
    api_key = os.getenv("DAYTONA_API_KEY")
    config = DaytonaConfig(api_key=api_key)
    daytona = Daytona(config=config)

    print("🚀 正在启动 SEAL 专用调试沙箱...")

    # 2. 创建沙箱
    sandbox_params = CreateSandboxFromImageParams(image="dcims/fhe-env:v1")
    sandbox = daytona.create(sandbox_params)
    print(f"✅ 沙箱已创建 ID: {sandbox.id}")

    try:
        # ==========================================
        # 调试步骤 1: 自动探测 Include 路径
        # ==========================================
        print("\n🔍 [调试] 正在搜索 seal.h 头文件位置...")
        find_inc_cmd = "find /usr/local/include /usr/include -name seal.h"
        res_inc = sandbox.process.exec(find_inc_cmd)

        include_dir = ""
        if res_inc.exit_code == 0 and res_inc.result.strip():
            # 提取路径，例如 /usr/local/include/SEAL-4.1
            found_path = res_inc.result.strip().split("\n")[0]
            if found_path.endswith("seal/seal.h"):
                include_dir = found_path[: -len("/seal/seal.h")]
                print(f"   -> 找到头文件路径: {include_dir}")
        else:
            print("   ⚠️ 未找到 seal.h")

        # ==========================================
        # 调试步骤 2: 自动探测 Library 路径与名称
        # ==========================================
        print("\n🔍 [调试] 正在搜索 libseal 库文件位置...")
        # 搜索静态库(.a) 或 动态库(.so)
        find_lib_cmd = "find /usr/local/lib /usr/lib -name 'libseal*'"
        res_lib = sandbox.process.exec(find_lib_cmd)

        lib_dir = ""
        lib_name = "seal"  # 默认尝试 -lseal

        if res_lib.exit_code == 0 and res_lib.result.strip():
            # 获取第一个找到的库文件
            # 可能结果: /usr/local/lib/libseal-4.1.a
            found_lib = res_lib.result.strip().split("\n")[0]
            print(f"   -> 找到库文件: {found_lib}")

            # 提取目录
            lib_dir = os.path.dirname(found_lib)

            # 提取库名称 (处理版本号情况)
            # 如果文件是 libseal-4.1.a，我们需要传 -lseal-4.1
            filename = os.path.basename(found_lib)
            # 去掉 lib 前缀和扩展名 (.a 或 .so)
            # 正则匹配 lib(.+)\.(a|so)
            match = re.match(r"lib(.+)\.(a|so.*)", filename)
            if match:
                lib_name = match.group(1)
                print(f"   -> 推导出的链接参数: -l{lib_name}")
                print(f"   -> 推导出的库路径: -L{lib_dir}")
            else:
                print("   ⚠️ 无法解析库文件名，回退使用默认 -lseal")
        else:
            print("   ⚠️ 未找到 libseal 库文件，链接可能会失败。")

        # ==========================================
        # 测试: Microsoft SEAL (C++) 原生编译
        # ==========================================
        print("\n🧪 [测试] 正在验证 Native Microsoft SEAL (C++)...")

        cpp_code = """
#include "seal/seal.h"
#include <iostream>

using namespace seal;

int main() {
    std::cout << "Microsoft SEAL Version: " << SEAL_VERSION << std::endl;
    EncryptionParameters parms(scheme_type::bfv);
    size_t poly_modulus_degree = 4096;
    parms.set_poly_modulus_degree(poly_modulus_degree);
    std::cout << "SEAL 参数对象创建成功。" << std::endl;
    return 0;
}
"""
        print("   -> 正在准备并上传 C++ 源代码...")
        with tempfile.NamedTemporaryFile(
            mode="w+", suffix=".cpp", delete=False
        ) as tmp_file:
            tmp_file.write(cpp_code)
            tmp_path = tmp_file.name

        try:
            sandbox.fs.upload_file(tmp_path, "/home/daytona/test_seal.cpp")
        finally:
            os.remove(tmp_path)

        # --- 编译与运行 ---
        print("   -> 正在编译...")

        # 动态构建编译命令
        compile_cmd = (
            "g++ /home/daytona/test_seal.cpp -o /home/daytona/test_seal -std=c++17 -O2"
        )

        # 添加头文件路径
        if include_dir:
            compile_cmd += f" -I{include_dir}"

        # 添加库文件路径
        if lib_dir:
            compile_cmd += f" -L{lib_dir}"

        # 添加链接参数 (注意顺序: 源文件 -> -L -> -l)
        compile_cmd += f" -l{lib_name} -pthread"

        print(f"   -> 执行命令: {compile_cmd}")
        res_compile = sandbox.process.exec(compile_cmd)

        if res_compile.exit_code != 0:
            print("❌ C++ 编译失败。")
            print("编译输出:\n", res_compile.result)
        else:
            print("✅ C++ 编译成功。")
            print("   -> 正在运行...")
            res_run = sandbox.process.exec("/home/daytona/test_seal")

            # 尝试解决运行时找不到动态库的问题 (如果是 .so)
            if res_run.exit_code != 0 and "loading shared libraries" in res_run.result:
                print("   ⚠️ 运行时找不到库，尝试设置 LD_LIBRARY_PATH...")
                run_cmd_with_env = f"export LD_LIBRARY_PATH={lib_dir}:$LD_LIBRARY_PATH && /home/daytona/test_seal"
                res_run = sandbox.process.exec(run_cmd_with_env)

            if res_run.exit_code == 0:
                print("✅ Native SEAL C++ 测试通过！输出如下:")
                print(textwrap.indent(res_run.result, "   "))
            else:
                print(f"❌ 运行失败 (Code: {res_run.exit_code})")
                print(res_run.result)

    finally:
        print("\n🧹 正在清理资源...")
        if hasattr(daytona, "remove"):
            daytona.remove(sandbox.id)
        elif hasattr(daytona, "remove_sandbox"):
            daytona.remove_sandbox(sandbox.id)
        print("沙箱已销毁。")


if __name__ == "__main__":
    main()
