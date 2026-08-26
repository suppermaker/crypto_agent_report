from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Dict

from deepagents.backends import BackendProtocol
from deepagents.backends.protocol import BACKEND_TYPES
from langchain_core.runnables import Runnable
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph.state import CompiledStateGraph


@dataclass(frozen=True)
class AgentOperation:
    id: str
    description: str


@dataclass(frozen=True)
class AgentPermission:
    id: str
    required: bool
    description: str


@dataclass(frozen=True)
class AgentCapabilityManifest:
    manifest_version: str
    agent_version: str
    input_types: tuple[str, ...]
    operations: tuple[AgentOperation, ...]
    permissions: tuple[AgentPermission, ...]
    output_types: tuple[str, ...]

    def model_dump(self) -> Dict[str, Any]:
        return {
            "manifest_version": self.manifest_version,
            "agent_version": self.agent_version,
            "input_types": list(self.input_types),
            "operations": [
                {"id": operation.id, "description": operation.description}
                for operation in self.operations
            ],
            "permissions": [
                {
                    "id": permission.id,
                    "required": permission.required,
                    "description": permission.description,
                }
                for permission in self.permissions
            ],
            "output_types": list(self.output_types),
        }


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
    capabilities: Dict[str, Any] = {}
    capability_manifest: AgentCapabilityManifest | None = None
    sandbox_snapshot: str = None

    @classmethod
    def capability_metadata(cls) -> Dict[str, Any]:
        if cls.capability_manifest is not None:
            return cls.capability_manifest.model_dump()
        return dict(cls.capabilities)

    def __init__(
        self, checkpointer: BaseCheckpointSaver = None, backend: BACKEND_TYPES = None
    ):
        self.runnable: Runnable = self.build_graph(checkpointer, backend)

    @abstractmethod
    def build_graph(
        self, checkpointer: BaseCheckpointSaver = None, backend: BackendProtocol = None
    ) -> CompiledStateGraph:
        pass
