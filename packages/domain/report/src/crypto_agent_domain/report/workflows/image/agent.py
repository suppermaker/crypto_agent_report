from langgraph.graph import StateGraph, END
from .nodes.vision_node import vision_node
from ...state import ReportState

name = "IMAGE Agent"
description = "Image Analysis Agent"
builder = StateGraph(ReportState)
builder.add_node("vision_processor", vision_node)
builder.set_entry_point("vision_processor")
builder.add_edge("vision_processor", END)

agent = builder.compile(
    # None allows the parent report graph checkpointer to be inherited.
    checkpointer=None,
    name="Image Analysis Agent"
)