import importlib
import logging
from collections import UserDict
from pathlib import Path
from typing import Iterable

from pydantic import ValidationError

from crypto_agent.types import AgentCapability, CryptoSubAgent

logger = logging.getLogger(__name__)


class SubAgentRegistry(UserDict[str, CryptoSubAgent]):
    """
    基于文件系统自动发现子智能体，收集元信息并持有真实智能体实例的注册器。
    初始化时会扫描目标目录下的一层子包，存储智能体的名称、描述、能力与实例引用。
    """

    def __init__(
        self,
        root_path: Path,
        relative_glob_patterns: tuple[str],
        instance_name: str = "agent",
        description_export_name: str = "description",
        capabilities_export_name: str = "capabilities",
        default_capabilities: Iterable[AgentCapability] | None = None,
    ) -> None:
        super().__init__()
        self._root_path = root_path
        self._relative_patterns = tuple(relative_glob_patterns)
        self._instance_name = instance_name
        self._description_export_name = description_export_name
        self._capabilities_export_name = capabilities_export_name
        self._default_capabilities = set(default_capabilities or {"coding"})

        self._populate()

    def _populate(self) -> None:
        self.data.clear()

        for pattern in self._relative_patterns:
            for file_path in self._root_path.glob(pattern):
                if not file_path.is_file():
                    continue
                agent = self.load_agent(
                    module_base_path=self._root_path,
                    file_path=file_path,
                    instance_name=self._instance_name,
                    description_export_name=self._description_export_name,
                    capabilities_export_name=self._capabilities_export_name,
                    default_capabilities=self._default_capabilities,
                )
                if agent is None:
                    continue
                self.data[agent.name] = agent
        logger.info("📦 共注册 %d 个子智能体", len(self.data))

    @staticmethod
    def load_agent(
        module_base_path: Path,
        file_path: Path,
        instance_name: str,
        description_export_name: str,
        capabilities_export_name: str,
        default_capabilities: Iterable[AgentCapability],
    ) -> CryptoSubAgent | None:
        module_import_path = SubAgentRegistry.path_to_import(
            file_path=file_path, base_path=module_base_path
        )

        agent_name = file_path.parent.name  # 目录名作为 Agent Name

        try:
            module = importlib.import_module(module_import_path)
        except ImportError as exc:
            logger.error("❌ 导入模块失败：%s，错误：%s", module_import_path, exc)
            return None
        if not hasattr(module, instance_name):
            logger.warning(
                "⚠️ 模块 %s 未找到实例 %s，已跳过", module_import_path, instance_name
            )
            return None
        agent_instance = getattr(module, instance_name)
        description = getattr(
            module,
            description_export_name,
            getattr(agent_instance, "name", "(not provided)"),
        )

        fallback_capabilities = set(default_capabilities)
        capabilities = getattr(module, capabilities_export_name, fallback_capabilities)

        try:
            crypto_agent = CryptoSubAgent(
                name=agent_name,
                description=description,
                capabilities=capabilities,
                agent=agent_instance,
            )
        except ValidationError as exc:
            logger.error("❌ 智能体 %s 元信息验证失败：%s", agent_name, exc)
            return None
        logger.info("✅ 成功注册子智能体：%s（目录：%s）", agent_name, file_path.parent)
        return crypto_agent

    @staticmethod
    def path_to_import(file_path: str | Path, base_path: str | Path) -> str:
        """
        将绝对文件路径转换为相对于 base_path 的 Python 导入路径。（不考虑 __init__.py）
        例如：
            /home/user/project/src/utils/helper.py
        相对 /home/user/project/src -> utils.helper
        """
        file_path = Path(file_path).resolve()
        base_path = Path(base_path).resolve()

        rel_path = file_path.relative_to(base_path)

        # 去掉文件扩展名
        rel_path = rel_path.with_suffix("")

        # 转为 import path 格式（路径分隔符 -> 点）
        parts = rel_path.parts
        import_path = ".".join(parts)

        return import_path
