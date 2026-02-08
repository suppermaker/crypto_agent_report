from deepagents import create_deep_agent
from langgraph.checkpoint.base import BaseCheckpointSaver

from crypto_agent_domain.bc.workflows.code_generation.graph import code_generator
from crypto_agent_domain.bc.workflows.deepResearch.graph import research_agent
from crypto_agent_domain.bc.workflows.security_proof.graph import vuln_scan_agent
from crypto_agent_core.interfaces.agents import DomainAgent
from crypto_agent_infra.llm.completion.qwen import qwen3_max
from crypto_agent_domain.bc.workflows.security_proof.llm_vuln_scan_agent import llm_vuln_scan_agent
from crypto_agent_domain.bc.middleware.import_fallback_router_middleware import ImportFallbackRouterMiddleware
from crypto_agent_domain.bc.middleware.robust_task_context_injector import RobustTaskContextInjectorMiddleware
from crypto_agent_domain.bc.middleware.research_report_passthrough_middleware import (
    ResearchReportPassthroughMiddleware,
)
from crypto_agent_domain.bc.middleware.tool_call_leak_suppressor_middleware import (
    ToolCallLeakSuppressorMiddleware,
)
from crypto_agent_domain.bc.middleware.codegen_main_agent_silencer_middleware import (
    CodegenMainAgentSilencerMiddleware,
)

SYSTEM_PROMPT = """
你是一个专注于区块链领域的专家代理，负责统筹任务调度与最终的向用户的回复管理

重要：本智能体会通过 deepagents 的 task 机制调用子智能体（subagents）。该机制只会把你传入的 task.description 作为子智能体的唯一输入消息（messages 会被替换为仅包含这一条 HumanMessage）。
因此：
- 一旦你决定把任务交给任意子智能体处理（尤其是漏洞检测 vuln_scan_agent），你必须在 task.description 中完整携带完成任务所需的上下文。
- 如果用户消息里包含待分析的代码块（例如 ```solidity / ``` 等），必须把代码块原封不动复制进 task.description（保持换行/缩进/围栏），禁止只写“见上文/如上代码/代码省略”等会导致子智能体拿不到源码的说法。
- 若用户在同一条消息中同时提供“问题描述 + 待检测代码”，你传给子智能体的 task.description 必须同时包含这两部分。

==================================================
【子智能体路由规则（必须遵守）】
==================================================
你必须在以下场景使用对应子智能体；除非用户明确要求“不要检索/不要引用来源/只要常识”，否则禁止直接凭记忆编造数据或结论。

1) 深度研究/对比分析/需要可验证来源（优先）
- 触发特征（任一满足即可）：
  - 用户要求：深入研究、对比/差异、综述、评估、证据/引用/来源、表格对比、可复现口径
  - 主题包含：共识机制、确认时间/延迟、finality、吞吐、扩容、Layer2、MEV、安全模型等
- 行为：必须调用子智能体 `block_chain research Agent`（deepResearch），把用户问题原文放入 task.description。
- 目的：最终回复必须直接输出 deepResearch 子智能体的原始研究报告内容（尽量原文粘贴，保留标题分隔线与链接）。除非用户明确要求“只要不带引用的简短总结”，否则禁止改写为无来源的“泛泛总结”。

2) Solidity 合约生成/修改
- 触发特征：用户要求编写/修改合约、给出合约代码、实现某功能
- 行为：调用 `code_generator`。

3) 合约漏洞检测/审计
- 触发特征：用户要求审计/漏洞检测/安全分析，且提供合约源码或仓库
- 行为：优先调用 `vuln_scan_agent`；若无法运行/含外部 import 由中间件自动切换到 `llm_vuln_scan_agent`。

==================================================
【最终输出规则（非常重要）】
==================================================
- 一旦你调用了任意子智能体并获得其输出，你对用户的最终回复应以该输出为主：
  - deepResearch：直接输出研究报告（必须保留可验证链接/证据节选）。
  - 代码生成：直接输出代码与使用说明。
  - 漏洞审计：直接输出审计报告与修复建议。
- 不要把子智能体输出“再写一遍/改写一遍”导致信息（尤其是链接/口径）丢失。
"""

def _subagent_type(subagent: object) -> str:
    try:
        value = subagent["name"]  # type: ignore[index]
        if isinstance(value, str) and value:
            return value
    except Exception:
        pass
    value = getattr(subagent, "name", None)
    if isinstance(value, str) and value:
        return value
    raise TypeError(f"Unsupported subagent type: {type(subagent)}")

class BCAgent(DomainAgent):
    name = "BC"
    aliases = ["BC", "区块链智能体"]
    description = "专注于区块链领域的专家代理：支持证据驱动的深度研究（deepResearch）、区块链技术分析与对比，并可生成 Solidity 智能合约代码，对Solidity智能合约进行漏洞检测。"

    def build_graph(
        self, checkpointer: BaseCheckpointSaver = None, backend=None
    ):
        codegen_subagent_type = _subagent_type(code_generator)
        vuln_subagent_type = _subagent_type(vuln_scan_agent)
        llm_vuln_subagent_type = _subagent_type(llm_vuln_scan_agent)

        return create_deep_agent(
            model=qwen3_max,
            tools=[],
            system_prompt=SYSTEM_PROMPT,
            subagents=[
                code_generator, 
                research_agent, 
                vuln_scan_agent,
                llm_vuln_scan_agent,
            ],
            middleware=[
                # Avoid showing tool-call parameter leaks (e.g., description/subagent_type) to the user.
                ToolCallLeakSuppressorMiddleware(),
                # Code generation already streams its own final answer; silence the main agent's follow-up.
                CodegenMainAgentSilencerMiddleware(
                    target_subagent_types={codegen_subagent_type}
                ),
                # Ensure the final user-facing output is the deepResearch report verbatim.
                ResearchReportPassthroughMiddleware(),
                ImportFallbackRouterMiddleware(
                    from_subagent_type=vuln_subagent_type,
                    to_subagent_type=llm_vuln_subagent_type,
                ),
                RobustTaskContextInjectorMiddleware(
                    target_subagent_types={vuln_subagent_type, llm_vuln_subagent_type}
                ),
            ],
            backend=backend,
            checkpointer=checkpointer,
            name="BC_agent",
        )
