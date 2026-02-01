from typing import Dict, List

from langchain_core.prompts import ChatPromptTemplate

from crypto_agent_infra.llm.completion.qwen import qwen3_max

from .utils import send_custom_content, send_end_thinking, send_start_thinking


def create_router_node(candidates: List[Dict[str, str]]):
    # candidates: [{"name": "agent_name", "description": "agent description"}]

    agent_names = [c["name"] for c in candidates]
    descriptions = "\n".join([f"{c['name']}: {c['description']}" for c in candidates])

    system_prompt = f"""You are a router. Your task is to route the conversation to the most appropriate agent based on the user's input.
Available agents:
{descriptions}

Select the agent that best fits the user's needs.
"""

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system_prompt),
            ("placeholder", "{messages}"),
        ]
    )

    route_schema = {
        "title": "Route",
        "description": "Route the user's query to the most appropriate agent.",
        "type": "object",
        "properties": {
            "next": {
                "title": "Next",
                "description": "The name of the agent to route to.",
                "enum": agent_names,
                "type": "string",
            }
        },
        "required": ["next"],
    }

    router = qwen3_max.with_structured_output(route_schema)
    chain = prompt | router

    async def router_node(state):
        messages = state["messages"]

        await send_start_thinking()
        result = await chain.ainvoke(
            {"messages": messages}, config={"tags": ["internal::progress"]}
        )

        match result:
            case {"next": "security_analysis"}:
                await send_custom_content("\n**正在路由至抗量子安全性分析智能体**\n")

        await send_end_thinking()

        return {"next": result["next"]}


    return router_node
