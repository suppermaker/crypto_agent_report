from typing import TypedDict, Annotated

from langgraph.graph import StateGraph, add_messages

from crypto_agent.agents.ce_agent.planning import planning_agent
from crypto_agent.agents.ce_agent.pes_analyzing import pes_analyzing_agent
from crypto_agent.agents.ce_agent.ncs_analyzing import ncs_analyzing_agent
from crypto_agent.agents.ce_agent.ecs_analyzing import ecs_analyzing_agent
from crypto_agent.agents.ce_agent.ads_analyzing import ads_analyzing_agent
from crypto_agent.agents.ce_agent.as_analyzing import as_analyzing_agent
from crypto_agent.agents.ce_agent.pm_analyzing import pm_analyzing_agent
from crypto_agent.agents.ce_agent.co_analyzing import co_analyzing_agent
from crypto_agent.agents.ce_agent.er_analyzing import er_analyzing_agent
from crypto_agent.agents.ce_agent.resulting import resulting_agent


import logging

# 配置日志：设置级别（INFO及以上会输出）、格式（包含时间、模块、日志内容）
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
# 创建当前模块的日志器（方便区分不同模块的日志）
logger = logging.getLogger("ce_agent")  # 名称可自定义，如"ce_agent"表示当前智能体模块

class State(TypedDict):
    messages: Annotated[list, add_messages]

builder = StateGraph(State)
builder.add_node("planning_agent", planning_agent)
builder.add_node("pes_analyzing_agent", pes_analyzing_agent)
builder.add_node("ncs_analyzing_agent", ncs_analyzing_agent)
builder.add_node("ecs_analyzing_agent", ecs_analyzing_agent)
builder.add_node("ads_analyzing_agent", ads_analyzing_agent)
builder.add_node("as_analyzing_agent", as_analyzing_agent)
builder.add_node("pm_analyzing_agent", pm_analyzing_agent)
builder.add_node("co_analyzing_agent", co_analyzing_agent)
builder.add_node("er_analyzing_agent", er_analyzing_agent)
builder.add_node("resulting_agent", resulting_agent)
builder.set_entry_point("planning_agent")

agent = builder.compile(name="Cryptographic Evaluation and Assessment Code Implementation Expert")

description = (
    "密码应用安全性评估专家。基于GB/T 39786-2021标准，对信息系统进行密码应用安全性评估，"
    "包括规划阶段、物理和环境安全、网络和通信安全、设备和计算安全、应用和数据安全、"
    "管理制度、人员管理、建设运行、应急处置等全方位的密码应用测评，并生成完整的评估报告。"
    "适用于密码测评、密码应用安全性评估、商用密码应用安全性评估等相关需求。"
)
capabilities = {"research"}