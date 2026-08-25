"""Report lifecycle subgraph entrypoint."""

from .graph_builder import orchestrator

agent = orchestrator

__all__ = ["agent", "orchestrator"]
