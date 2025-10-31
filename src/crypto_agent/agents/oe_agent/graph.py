from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, add_messages

from crypto_agent.agents.oe_agent.coding.graph import coding_agent
from crypto_agent.agents.oe_agent.planning.graph import planning_agent
from crypto_agent.agents.oe_agent.searching.graph import searching_agent


class State(TypedDict):
    messages: Annotated[list, add_messages]


builder = StateGraph(State)
builder.add_node("searching_agent", searching_agent)
builder.add_node("planning_agent", planning_agent)
builder.add_node("coding_agent", coding_agent)
builder.set_entry_point("searching_agent")

agent = builder.compile(name="Confidential Computing Expert")

description = "An AI agent specialized in confidential computing and trusted execution environments. It provides expertise in TPM (Trusted Platform Module), Intel SGX, ARM TrustZone, and other TEE technologies. Capable of answering questions about secure enclaves, attestation, and generating code for trusted computing scenarios."

capabilities = {"research", "coding"}
