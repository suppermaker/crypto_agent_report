import importlib
import sys
from pathlib import Path
from typing import Any, Dict, Optional

class SubAgentRegistry(dict):
    def register_instances(
            self,
            base_dir: str,
            module_name: str = "graph",
            instance_name: str = "agent"
    ) -> Dict[str, Any]:
        """
        注册指定目录一级子包中的subagent实例
        Args:
            base_dir: 基础目录路径
            module_name: 目标模块名称，默认为"graph"
            instance_name: 目标实例名称，默认为"agent"
        """
        base_path = Path(base_dir).resolve()

        if str(base_path) not in sys.path:
            sys.path.insert(0, str(base_path))

        for item in base_path.iterdir():
            if item.is_dir():
                target_file = item / f"{module_name}.py"
                if target_file.exists():
                    self._register_instance(str(item), base_path, module_name, instance_name)

        return self

    def _register_instance(
            self,
            module_dir: str,
            base_path: Path,
            module_name: str,
            instance_name: str
    ) -> None:
        # 计算相对路径（一级子目录）
        rel_path = str(Path(module_dir).relative_to(base_path))
        # 构建模块导入路径
        if module_name == "__init__":
            # 对于__init__模块，直接使用包名
            module_import_path = rel_path
        else:
            # 对于其他模块，使用包名.模块名
            module_import_path = ".".join([rel_path, module_name])
        try:
            # 导入模块
            module = importlib.import_module(module_import_path)

            if hasattr(module, instance_name):
                instance = getattr(module, instance_name)
                self[instance.name] = instance
                print(f"✓ 成功注册Agent实例: {module_import_path}.{instance_name} -> {instance.name}")
            else:
                print(f"⚠️  模块 {module_import_path} 中未找到实例 {instance_name}")

        except ImportError as e:
            print(f"❌ 导入失败 {module_import_path}: {e}")
        except Exception as e:
            print(f"❌ 处理 {module_import_path} 时出错: {e}")

subagent_registry = SubAgentRegistry()

subagent_registry.register_instances(
    base_dir="src/agents",
    module_name="graph",
    instance_name="agent"
)

print(f"\n注册结果: {len(subagent_registry)} 个 Agent 实例被注册")
