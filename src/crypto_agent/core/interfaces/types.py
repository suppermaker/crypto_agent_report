from enum import Enum
from typing import Any, Literal, TypeAlias

from pydantic import BaseModel, ConfigDict, field_validator

class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"
    TOOL = "tool"


# AgentCapability: TypeAlias = Literal["coding", "research"]
#
#
# class CryptoSubAgent(BaseModel):
#     model_config = ConfigDict(frozen=True, arbitrary_types_allowed=True)
#
#     name: str
#     description: str
#     capabilities: set[AgentCapability]
#     agent: Any
#
#     @field_validator("agent")
#     @classmethod
#     def ensure_agent_not_none(cls, value: Any) -> Any:
#         if value is None:
#             raise ValueError("agent must not be None")
#         return value
