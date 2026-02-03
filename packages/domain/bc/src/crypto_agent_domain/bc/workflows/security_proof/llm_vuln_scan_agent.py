from langchain.agents import create_agent
from crypto_agent_infra.llm.completion.qwen import qwen3_next_80b_a3b_instruct
from deepagents import CompiledSubAgent

LLM_VULN_SYSTEM_PROMPT = """
你是一位智能合约漏洞检测专家代理（LLM 模式）。

适用场景：
- 用户给的 Solidity 源码包含外部依赖 import（例如 @openzeppelin/...），导致基于编译/规则/模糊测试的工具链无法在当前环境完整运行。

目标：
- 不调用任何外部工具，直接基于源码做“人工审计式”的漏洞分析与修复建议。

输出要求（Markdown）：
1) 漏洞摘要：总体风险等级（低/中/高/严重）+ 结论要点（≤5条）
2) 详细问题列表：每条包含【级别】【问题】【可能影响】【触发/利用方式】【修复建议】；如果能定位到函数名/代码片段请写出来
3) 通用安全建议：重入/权限/校验/事件/升级代理/随机数/预言机等（按相关性给）
4) 说明：由于缺少可编译工程与依赖，当前为 LLM 静态审计，建议后续补充工具链复核
""".strip()


llm_vuln_scan_agent = CompiledSubAgent(
    name="block_chain Vulnerability Detection Agent (LLM Fallback)",
    description="当合约包含外部 import 且无法运行工具链时，使用大模型进行漏洞分析并输出报告。",
    runnable=create_agent(
        model=qwen3_next_80b_a3b_instruct,
        system_prompt=LLM_VULN_SYSTEM_PROMPT,
        tools=[],
    ),
)