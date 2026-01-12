from abc import ABC, abstractmethod
from typing import Dict, Any, Optional

class BaseAgent(ABC):
    """
    Agent 基类。每个 Agent 对应 LangGraph 中的一个 Subgraph。
    """
    def __init__(self, llm, capabilities):
        self.llm = llm  # 基础模型
        self.capabilities = capabilities  # 能力/工具集
        self.graph = self.compile()  # 启动时自动构建流程图

    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @property
    @abstractmethod
    def input_schema(self) -> Any:
        """定义该 Agent 接受的输入状态结构 (State Schema)"""
        pass

    @abstractmethod
    def compile(self) -> Any:
        """
        编译并返回 LangGraph 的 CompiledGraph 对象。
        Runtime 层会调用这个方法来获取可执行的图。
        """
        pass

    @abstractmethod
    async def run(self, input_state: Dict[str, Any], config: Optional[Dict] = None):
        """直接运行 Agent 的快捷入口"""
        pass