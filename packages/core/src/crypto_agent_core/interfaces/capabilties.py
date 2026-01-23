from abc import ABC, abstractmethod
from typing import List, Any


class BaseCapability(ABC):
    """
    所有 Capability 的基类。
    例如：CodeSearchCapability, WebResearchCapability
    """

    name: str
    description: str

    @abstractmethod
    def get_tools(self) -> List[Any]:
        """
        返回该能力包含的一组工具。
        类型设为 Any 是为了兼容 LangChain Tool 或 Pydantic Tool，
        但在实现时应返回 LangGraph 可识别的 Tool 对象。
        """
        pass

    @abstractmethod
    def setup(self, config: dict) -> None:
        """初始化能力所需的资源（如加载索引、建立连接）"""
        pass
