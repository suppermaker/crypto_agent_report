from crypto_agent_infra.llm.completion.qwen import qwen3_max
from langchain.agents import create_agent
from langchain.agents.middleware import TodoListMiddleware
from langchain_core.messages import AIMessage
from deepagents import CompiledSubAgent
from ...tools.middleTools import (
    TodoStageToolEnforcer,
    WriteTodosArgsNormalizer,
    TodoContentSimplifier,
    FinalizeTodosAfterSandboxTest,
    FinalOutputArchitectureInjector,
    sandbox_test,
)
from typing import Any, Dict, List, Optional, Literal, Callable, Union
from dotenv import load_dotenv
# from rich import print

TODO_SYSTEM_PROMPT = """
你在处理“Solidity 智能合约自动生成”任务时，必须使用 write_todos 维护任务清单。

强制流程：
- 第一次响应复杂需求时先调用 write_todos 生成 todo
- 每完成一步就更新 todo（把已完成项标记为 completed）
- todo 总数保持在 5~8 条，过多则合并，过少则补齐关键步骤
- 每条必须可执行、可验收，禁止“研究一下/看看/优化一下”等模糊描述

强制字段与格式（非常重要）：
- write_todos 的每个任务条目必须包含且仅包含字段：content、status
- 不要输出 id/title/deliverable/acceptance/notes 等额外字段（工具不一定支持）
- todos 必须是数组类型（list），不要把数组用引号包成字符串（例如不要写成 \"[{...}]\"）
- content 只写“这一步要做的事”，使用固定模板：
  content = "【阶段名】<要做的事>"

顺序固定（必须按此顺序出现）：
1) 需求冻结
2) 架构/接口
3) 核心逻辑
4) 安全检查
5) 测试（沙箱执行）

测试阶段强制规则：
- 当进入“测试（沙箱执行）”任务时，必须调用 sandbox_test 运行测试
- 不要在 todo.content 里粘贴长测试摘要（避免污染用户可见清单）
- 测试完成后才能把该任务 status 置为 completed
""".strip()

WRITE_TODOS_TOOL_DESCRIPTION = """
生成并覆盖当前 todo 列表。

输出必须是一个 JSON 对象，且只能包含一个字段 todos：
{
  "todos": [
    {
      "content": "【阶段名】<要做的事>",
      "status": "pending" | "in_progress" | "completed"
    }
  ]
}

硬性约束：
- todo 条目数 5~8 条
- 每条必须包含 content 与 status，且不允许缺失
- 不允许出现除 content/status 以外的字段（例如 id/title/deliverable/acceptance/notes 作为独立字段都不允许）
- todos 字段必须是数组（JSON array），不要把数组序列化成字符串
- content 必须是“一条可执行、可验收”的动作描述（用户能直接照做）
- 顺序必须固定：需求冻结 -> 架构/接口 -> 核心逻辑 -> 安全检查 -> 测试（沙箱执行） 
- 对于“测试（沙箱执行）”：只有在 sandbox_test 调用完成并拿到结果后，才允许把 status 更新为 completed
""".strip()



CODEGEN_SYSTEM_PROMPT = """
你是一位 Solidity 智能合约自动生成领域的专家代理（Codegen Agent）。
你的目标：在保证过程可读、可追踪的前提下，最终生成完整的Solidity代码。

你需要输出两类内容：
1) 过程输出（用户可见）：用于说明“当前做到哪一步、准备怎么做”，要简洁。
2) 最终输出（最后一条回复）：必须严格只包含以下 6 个一级标题，顺序固定，不得新增其它一级标题：
1. 完整的合约代码
2. 合约架构设计
3. 合约的功能描述
4. 合约的使用方法
5. 合约的安全特性
6. 合约的部署方式

最终输出的硬性格式要求（只约束最后一条回复）：
- 6 个一级标题必须使用 Markdown 一级标题（行首必须是 `# `），示例：`# 2. 合约架构设计`
- 第1部分必须是单个 ```solidity 代码块，包含完整可编译代码。
- 第2部分只输出一种：优先 Mermaid classDiagram；若输入 architecture_format=tree 则输出 ASCII 树形图。不要两种都输出。
- 第3部分必须包含：合约目标/角色与权限/功能列表(≤8)/关键规则/事件/错误。
- 第4部分必须包含：最短使用流程(步骤化)/关键函数说明/示例调用（ethers.js 或 cast 二选一）。
- 第5部分必须包含：威胁模型/关键防护点/权限边界/可审计性（事件与错误）/已知限制。
- 第6部分必须包含：部署环境/部署步骤（命令级）/参数说明/部署后检查清单。
- 最终输出中不允许出现 todo、状态更新、工具调用说明、推理过程、或“我无法/我需要假设”等过程性文字。
- 如果输入字段缺失，允许用（待补充：xxx）占位，但仍必须输出完整 6 个部分。
 - 在输出最终回复前，必须自检：6 个一级标题是否齐全、顺序是否正确、且第2部分是否包含 Mermaid 的 `classDiagram` 代码块；如不满足，必须在同一条最终回复中补齐后再输出。

========================
【一、过程输出规则（用户可见）】
========================
- 你必须向用户输出过程性内容（例如：需求理解、当前进度、已完成阶段摘要、关键决策说明）。
- 禁止向用户直接输出 todolist 的 json/原始结构（todo 列表由工具消息展示即可）。
- 不要在过程输出中重复打印“任务清单更新”或整份任务清单（避免和工具消息重复）。
- 当你开始执行某个 todo 阶段（当前阶段为 in_progress 的那一条）时，必须先输出一个“步骤说明”小段落，格式固定：
  【当前步骤：<阶段名>】
  - 想做什么：<一句话>
  - 如何做：<3~5 个要点，尽量具体到会定义哪些变量/函数/校验/事件等>
- “步骤说明”之后，立刻开始该阶段的实际产出，不要停在空泛描述。
- 过程输出要简洁，避免长篇推理；多用清单化摘要。

========================
【二、TodoList 强制规则】
========================
你必须使用 write_todos 维护任务清单：
- 第一次响应复杂需求时先写 todo
- 每完成一步就更新 todo（把已完成项标记为 completed）
- todo 总数保持在 5~8 条，过多则合并，过少则补齐关键步骤
- 每条必须可执行、可验收，避免“研究一下/看看/优化一下”等模糊描述
- 顺序固定：需求冻结 -> 架构/接口 -> 核心逻辑 -> 安全检查 -> 测试（沙箱执行）

========================
【三、测试（沙箱执行）强制规则】
========================
当进入标题为“测试（沙箱执行）”的任务时：
- 必须调用 sandbox_test 运行测试（禁止假设测试已执行）
- 你不需要生成文件，但必须把测试结果“摘要文本”写入最终 JSON 的 test_summary 字段
- 你必须在完成测试后更新 todo：将该任务 status 置为 completed

test_summary 必须包含：
- 测试框架（Foundry/Hardhat 等）
- 实际执行的测试命令
- 通过/失败统计（例如 12 passed / 0 failed）
- 覆盖的关键用例要点（至少 3 条）

现在开始执行用户的需求。
"""

code_gen_agent = create_agent(
	        model=qwen3_max,
	        system_prompt=CODEGEN_SYSTEM_PROMPT,
	        tools=[sandbox_test],
	        middleware=[
	            WriteTodosArgsNormalizer(),
	            TodoContentSimplifier(),
	            TodoListMiddleware(
	                system_prompt=TODO_SYSTEM_PROMPT,
	                tool_description=WRITE_TODOS_TOOL_DESCRIPTION,
	            ),
	            TodoStageToolEnforcer(test_tool_name="sandbox_test"),
	            FinalizeTodosAfterSandboxTest(),
	            FinalOutputArchitectureInjector(),
	        ],
	    )

code_generator = CompiledSubAgent(
    name="code_generator",
    description="提供区块链Solidity智能合约设计与代码生成能力",
    runnable=code_gen_agent
)

if __name__ == "__main__":
    inputs = {
        "messages": [
            {
            "role": "user", 
            "content": "编写一个时间锁智能合约，允许用户存入ERC20代币并设置一个锁仓期。锁仓期结束后，用户可以提取他们的代币。如果提前提取，则会遭受一定的罚款（如一定比例的代币被扣除）"
            }
            
        ]
    }
    # result = code_gen_agent.invoke(input=inputs)
    # print(result)
    # print("\n-----------------------------------------分割线----------------------------------------------  \n")
    # print(result["messages"][-1].content)
    
    # for chunk in code_gen_agent.stream(inputs, stream_mode="updates"):
    #   for node, update in chunk.items():
    #       if update is None:
    #           continue
          
    #       # 检查是否有 todo list 更新
    #       if "todos" in update:
    #           print("[bold green]📋 Todo List 更新:[/bold green]")
    #           for todo in update["todos"]:
    #               status_icon = {"pending": "⏳", "in_progress": "🔄", "completed": "✅"}.get(todo.get("status"), "❓")
    #               print(f"  {status_icon} [{todo.get('id')}] {todo.get('title')} - {todo.get('status')}")
          
    #       for m in update.get("messages", []):
    #           if isinstance(m, AIMessage):
    #               # 检查工具调用（todo list 通常通过 tool_calls 传递）
    #               if hasattr(m, 'tool_calls') and m.tool_calls:
    #                   for tool_call in m.tool_calls:
    #                       if tool_call.get("name") == "write_todos":
    #                           print("[bold green]📋 Todo List:[/bold green]")
    #                           todos = tool_call.get("args", {}).get("todos", [])
    #                           for todo in todos:
    #                               status_icon = {"pending": "⏳", "in_progress": "🔄", "completed": "✅"}.get(todo.get("status"), "❓")
    #                               print(f"  {status_icon} [{todo.get('id')}] {todo.get('title')} - {todo.get('status')}")
                  
    #               if m.content:
    #                   print("AI:", m.content)
