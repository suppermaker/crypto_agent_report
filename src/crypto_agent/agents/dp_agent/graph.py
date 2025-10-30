from typing import TypedDict
from typing import Annotated
from crypto_agent.agents.dp_agent.coding.graph import coding_agent
from crypto_agent.agents.dp_agent.planning.graph import planning_agent
from langgraph.graph import StateGraph, add_messages
from dotenv import load_dotenv
from crypto_agent.agents.dp_agent.chating.graph import chating_agent
from crypto_agent.types import AgentCapability
load_dotenv()


class State(TypedDict):
    messages: Annotated[list, add_messages]
    graph_output: str
    code_snippets: str


def call_planning_agent(state: State) -> dict:
    planning_llm = planning_agent
    history = state["messages"]
    response = planning_llm.invoke({"messages": history})

    # 从响应中提取最终的AI消息内容和工具调用结果

    # return {
    #     "messages": [response] if hasattr(response, 'content') else [{"content": str(response)}]
    # }
# Ensure proper message formatting with role and content
    # if hasattr(response, 'content') and hasattr(response, 'role'):
    #     formatted_response = response
    # elif hasattr(response, 'content'):
    #     formatted_response = {"role": "assistant", "content": response.content}
    # else:
    #     formatted_response = {"role": "assistant", "content": str(response)}

    # return {
    #     "messages": [formatted_response]
    # }

    return response


def call_coding_agent(state: State) -> dict:
    coding_llm = coding_agent
    code_to_analyze = state.get("code_snippets", "")
    if code_to_analyze != "":
        prompt = f"user's codesnippets is following,: {code_to_analyze}"
        response = coding_llm.invoke(
            {"messages": state['messages']+[("user", prompt)]})
        print("+++++++++++++++++++++++++++/n" +
              str(response)+"+++++++++++++++++++++")
    else:
        response = coding_llm.invoke({"messages": state['messages']})
    # if "messages" in response:
    #     for message in reversed(response["messages"]):
    #         if hasattr(message, 'content') and message.content:
    #             # 将编码agent的分析结果添加到输出中
    #             state["graph_output"] += "\n\nCoding Analysis:\n" + message.content
    #             break

    return response


def call_chating_agent(state: State) -> dict:
    planning_llm = chating_agent
    history = state["messages"]
    response = planning_llm.invoke({"messages": history})

    # 从响应中提取最终的AI消息内容和工具调用结果

    # return {
    #     "messages": [response] if hasattr(response, 'content') else [{"content": str(response)}]
    # }
# Ensure proper message formatting with role and content
    # if hasattr(response, 'content') and hasattr(response, 'role'):
    #     formatted_response = response
    # elif hasattr(response, 'content'):
    #     formatted_response = {"role": "assistant", "content": response.content}
    # else:
    #     formatted_response = {"role": "assistant", "content": str(response)}

    # return {
    #     "messages": [formatted_response]
    # }

    return response


builder = StateGraph(State)

builder.add_node("call_planning_agent", call_planning_agent)
builder.add_node("call_coding_agent", call_coding_agent)
builder.add_node("call_chating_agent", call_chating_agent)
builder.set_entry_point("call_planning_agent")

# builder.add_edge("call_planning_agent", "call_coding_agent")
# builder.add_edge("call_planning_agent", "call_chating_agent")
# builder.add_edge( "call_chating_agent",END)


agent = builder.compile(name="Differential Privacy Code Implementation Expert")

capabilities: set[AgentCapability] = {"research", "coding"}
