"""ZKP 代码生成组合工作流（planning + coding）。

此模块将 planning_agent 和 coding_agent 组合成一个统一的 StateGraph，
使得 transfer_to_coding_agent 工具的 Command(goto="coding_agent") 可以正常工作。
"""
from typing import Literal

from langchain_core.runnables import RunnableConfig
from langgraph.graph import StateGraph, MessagesState
from langgraph.types import Command

from deepagents import CompiledSubAgent

# 导入两个独立的 agent
from crypto_agent_domain.zkp.workflows.code_generate.planning.graph import graph as planning_graph
from crypto_agent_domain.zkp.workflows.code_generate.coding.graph import coding_agent as coding_graph


def invoke_planning_agent(state) -> Command[Literal["planning_agent", "coding_agent"]]:
    """调用 planning agent 并处理其返回。
    
    关键修复：planning_graph.invoke() 返回的是状态字典，而非 Command。
    通过检查状态中的转交标记和消息内容来判断是否需要路由到 coding_agent。
    
    🔧 v3.1 修复：增加多种检测机制确保转交意图被正确识别
    """
    result = planning_graph.invoke(state)
    
    # 方案1：检查显式的转交标记（最可靠）
    if result.get("_transfer_to_coding"):
        print("[ZKP Graph] ✅ 检测到 _transfer_to_coding 标记，路由到 coding_agent")
        return Command(goto="coding_agent", update=result)
    
    # 方案2：检查最后几条消息中是否有 ToolMessage 调用了 transfer_to_coding_agent
    messages = result.get("messages", [])
    for msg in reversed(messages[-10:]):
        # 检查 AIMessage 的 tool_calls
        if hasattr(msg, 'tool_calls') and msg.tool_calls:
            for tc in msg.tool_calls:
                tool_name = tc.get('name', '') if isinstance(tc, dict) else getattr(tc, 'name', '')
                if tool_name == 'transfer_to_coding_agent':
                    print("[ZKP Graph] ✅ 检测到 transfer_to_coding_agent 工具调用，路由到 coding_agent")
                    return Command(goto="coding_agent", update=result)
        
        # 检查 ToolMessage 的名称
        msg_type = type(msg).__name__
        if msg_type == 'ToolMessage':
            tool_name = getattr(msg, 'name', '')
            if tool_name == 'transfer_to_coding_agent':
                print("[ZKP Graph] ✅ 检测到 ToolMessage(transfer_to_coding_agent)，路由到 coding_agent")
                return Command(goto="coding_agent", update=result)
    
    # 方案3：检查消息内容中的任务指令标记（兼容旧版本）
    for msg in reversed(messages[-5:]):
        msg_content = str(getattr(msg, 'content', ''))
        if any(keyword in msg_content for keyword in [
            "## 任务信息", "**目标库**:", "🔍 代码参考"
        ]):
            print("[ZKP Graph] ✅ 检测到任务指令关键词，路由到 coding_agent")
            return Command(goto="coding_agent", update=result)
    
    # 否则保持在 planning 或结束
    print("[ZKP Graph] ⚠️ 未检测到转交信号，保持在 planning 或结束")
    return result


def invoke_coding_agent(state) -> Command[Literal["coding_agent"]]:
    """调用 coding agent。"""
    result = coding_graph.invoke(state)
    return result


# 构建组合 StateGraph
builder = StateGraph(MessagesState)
builder.add_node("planning_agent", invoke_planning_agent)
builder.add_node("coding_agent", invoke_coding_agent)
builder.set_entry_point("planning_agent")

# 编译图
combined_graph = builder.compile()

# 默认配置
default_config = RunnableConfig(
    recursion_limit=500,
    configurable={"recursion_limit": 500}
)
combined_graph = combined_graph.with_config(default_config)

# 封装为 CompiledSubAgent，供 ZKPAgent 使用
code_generator = CompiledSubAgent(
    name="code_generator",
    description="ZKP 代码生成工作流（规划 + 编码）",
    runnable=combined_graph,
)
