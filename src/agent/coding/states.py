from typing import Optional, List, Dict, Any

from langgraph.graph import MessagesState


class AgentState(MessagesState):
    tools: Optional[List[Dict[str, Any]]]
    final_output: Optional[str]
    prompt_tokens: int
    completion_tokens: int
    iteration: int
    last_response: Optional[Any]
    error: Optional[str]
