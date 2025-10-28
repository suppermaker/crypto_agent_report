from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, add_messages


from crypto_agent.agents.he_agent.coding.graph import coding_agent
from crypto_agent.agents.he_agent.planning.graph import planning_agent

from crypto_agent.agents.he_agent.searching.graph import searching_agent
class State(TypedDict):
    messages: Annotated[list, add_messages]

builder = StateGraph(State)
builder.add_node("searching_agent", searching_agent)
builder.add_node("planning_agent", planning_agent)
builder.add_node("coding_agent", coding_agent)
builder.set_entry_point("searching_agent")
agent = builder.compile(name="Homomorphic Encryption Code Implementation Expert")

description = "An AI agent specialized in homomorphic encryption (HE). It intelligently recommends cryptographic parameters, optimizes noise control and bootstrapping strategies, and provides in-depth explanations of HE schemes and mathematical foundations. Capable of generating robust homomorphic encryption code and offering comprehensive technical support, it serves as an end-to-end assistant for both research and implementation in privacy-preserving computation."
capabilities = {"research", "coding"}
