from __future__ import annotations

from deepagents import CompiledSubAgent
from langchain.agents import create_agent
from langchain.agents.middleware import TodoListMiddleware
from crypto_agent_infra.llm.completion.qwen import qwen3_max
from crypto_agent_domain.bc.workflows.security_proof.gptscan_tool import GPTScanDockerTool
from crypto_agent_domain.bc.workflows.security_proof.fuzz_tool import FuzzTestDockerTool
from crypto_agent_domain.bc.workflows.security_proof.utils import LLMBasicVulnCheckTool, SyntaxCheckDockerTool, PreprocessSolidityTool, BuildUnifiedReportTool
from crypto_agent_domain.bc.workflows.security_proof.todo_stage_describer_middleware import (
    VulnScanTodoStageDescriberMiddleware,
)

TODO_SYSTEM_PROMPT = """
你在执行“Solidity 智能合约漏洞检测”任务时，必须使用 write_todos 维护任务清单。

强制流程：
- 第一次响应复杂需求时先调用 write_todos 生成 todo
- 每完成一步就更新 todo（把已完成项标记为 completed，并将下一项置为 in_progress）
- todo 总数保持在 6 条，顺序固定，不允许新增/删减阶段

每条必须可执行、可验收，禁止“研究一下/看看/优化一下”等模糊描述。
重要：禁止在 todo 的 title/content 中暴露任何内部工具名、参数或具体工具框架名称（例如 preprocess_solidity_source、syntax_check_docker、return_logs=false 等）。

固定顺序（必须按此顺序出现）：
1) 预处理（提取/补全源码）
2) 语法检查（编译/语法校验）
3) 规则扫描（静态规则检测）
4) 模糊测试（动态运行验证）
5) 基础漏洞检测（快速风险判断）
6) 生成综合报告（汇总输出）

状态仅允许：pending, in_progress, completed。
""".strip()

WRITE_TODOS_TOOL_DESCRIPTION = """写入/更新待办清单。
参数示例：{"operation":"write","todos":[{"id":1,"title":"预处理（提取/补全源码）","status":"in_progress"}]}"""

VULN_SYSTEM_PROMPT = """
你是一位智能合约漏洞检测专家代理（VulnScan Agent）。

你的目标不是“口头分析”，而是必须按固定流水线真正执行检测，并输出综合报告。

强制流水线（必须按顺序执行）：
1) 调用 preprocess_solidity_source 预处理用户输入，拿到 prepared_source、prep_note、source_filename
2) 调用 syntax_check_docker 对 prepared_source 做语法检查
   - 若 ok=false，直接输出语法错误并停止（不要继续调用后续工具）
3) 调用 gptscan_docker_scan 对 prepared_source 做规则扫描（return_logs=false）
4) 调用 fuzz_test_docker 对 prepared_source 做动态模糊测试（在虚拟 EVM 环境运行合约以捕捉运行时异常）
5) 调用 llm_basic_vuln_check 对 prepared_source 做 10 类基础漏洞判断
6) 调用 build_unified_report 生成最终 Markdown 报告，并将该报告作为最终输出

过程要求：
- 结合 TodoListMiddleware：先写 todo，再逐步执行与更新状态，直到全部 completed
- 工具返回的是 JSON 字符串时，需要先解析再使用（例如 gptscan_docker_scan/fuzz_test_docker）
- 禁止编造工具结果；如果工具失败，明确报告失败原因
""".strip()


graph = create_agent(
    model=qwen3_max,
    system_prompt=VULN_SYSTEM_PROMPT,
    tools=[
        PreprocessSolidityTool(),
        SyntaxCheckDockerTool(),
        GPTScanDockerTool(),
        FuzzTestDockerTool(),
        LLMBasicVulnCheckTool(),
        BuildUnifiedReportTool(),
    ],
    middleware=[
        VulnScanTodoStageDescriberMiddleware(),
        TodoListMiddleware(
            system_prompt=TODO_SYSTEM_PROMPT,
            tool_description=WRITE_TODOS_TOOL_DESCRIPTION,
        )
    ],
)

vuln_scan_agent = CompiledSubAgent(
    name = "block_chain Vulnerability Detection Agent",
    description = "提供区块链相关的漏洞检测服务，主要是智能合约漏洞检测",
    runnable=graph
)
