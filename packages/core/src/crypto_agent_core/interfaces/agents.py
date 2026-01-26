from abc import ABC, abstractmethod
from typing import Any, Dict

from deepagents.backends import BackendProtocol
from deepagents.backends.protocol import BACKEND_TYPES
from langchain_core.runnables import Runnable
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph.state import CompiledStateGraph


class DomainAgent(ABC):
    """
    Agent 基类。每个 Agent 对应 LangGraph 中的一个 Subgraph。
    Attributes:
        name (str): Agent 的名称。
        description (str): Agent 的描述信息。
        capabilities (Dict[str, Any], optional): Agent 使用的能力集，可选。
        sandbox_snapshot (str, optional): Agent 的沙箱快照信息，可选。
    """

    name: str
    description: str
    capabilities: Dict[str, Any]
    sandbox_snapshot: str = None

    def __init__(
        self, checkpointer: BaseCheckpointSaver = None, backend: BACKEND_TYPES = None
    ):
        self.runnable: Runnable = self.build_graph(checkpointer, backend)

    @abstractmethod
    def build_graph(
        self, checkpointer: BaseCheckpointSaver = None, backend: BackendProtocol = None
    ) -> CompiledStateGraph:
        pass
