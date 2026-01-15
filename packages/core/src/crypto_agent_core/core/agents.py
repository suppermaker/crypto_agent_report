from abc import ABC, abstractmethod
from typing import Dict, Any, Optional

from langchain_core.runnables import Runnable


class DomainAgent(ABC):
    """
    Agent 基类。每个 Agent 对应 LangGraph 中的一个 Subgraph。
    """
    name: str
    description: str
    capabilities: Dict[str, Any]  # 定义该 Agent 可用的能力/工具
    runnable: Runnable  # 定义该 Agent 的可执行计算图