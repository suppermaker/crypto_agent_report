import json
import os
import re
from typing import Annotated, List, TypedDict

from deepagents import CompiledSubAgent
from langchain_core.messages import (
    AIMessage,
    BaseMessage,
    HumanMessage,
    RemoveMessage,
    SystemMessage,
    ToolMessage,
)
from langchain_litellm import ChatLiteLLM
from langgraph.constants import END, START
from langgraph.graph import StateGraph, add_messages
from langgraph.prebuilt import ToolNode

# --- Tool & Prompt Imports ---
# [新增] 导入代码库相关工具
from crypto_agent_capabilities.code_search import (
    explore_tree_structure,
    get_entity_contents,
    search_code_snippets,
)
from crypto_agent_capabilities.code_search.plugins.location_tools.repo_ops.repo_ops import (
    set_current_issue,
)
from crypto_agent_domain.he.workflows.code_generate.prompts import (
    CODE_EXPLAIN_PROMPT,
    CODING_PROMPT,
    FIX_PROMPT,
    HOMOMORPHIC_ENCRYPTION_RULE,
    INTENT_ANALYSIS_PROMPT,
    PLANNING_PROMPT,
    REPO_EXEC_PROMPT,  # [新增]
    REVIEW_PROMPT,
    SPEC_PROMPT,
    parser,
)
from crypto_agent_domain.he.workflows.code_generate.tools import (
    recall,
    run_polyglot_interpreter,
    set_planning_result,
)

# --- Infrastructure Imports ---


# --- 1. 定义统一状态 (Merged State) ---
class MergedState(TypedDict):
    # === Coding 阶段状态 ===
    messages: Annotated[List[BaseMessage], add_messages]
    upstream_plan: str  # 来自 Planning 阶段的计划
    implementation_plan: str  # 存放 Technical Spec JSON
    target_library: str
    user_persona: str
    # === Optimization 阶段状态 ===
    current_code: str  # 当前待测试的代码文本
    test_results: List[str]  # 沙箱运行结果
    review_feedback: str  # 评审员反馈
    iteration_count: int  # 修复迭代计数
    is_pass: bool  # 测试是否通过


# 初始化 LLM
llm = ChatLiteLLM(
    model="openai/qwen3-coder-plus",
    api_base="https://dashscope.aliyuncs.com/compatible-mode/v1",
    api_key=os.getenv("QWEN_API_KEY"),
    temperature=0.7,
    top_p=0.8,
    streaming=True,
)

# --- 工具定义 ---

# 组 A: 规划工具 (Recall + SetResult)
planning_tools = [recall]
planning_result_tools = [set_planning_result]
planner_tool_node = ToolNode(planning_tools)

# [新增] 组 B: 代码库工具 (供 Repo Executor 使用)
repo_tools = [explore_tree_structure, search_code_snippets, get_entity_contents]
repo_tool_node = ToolNode(repo_tools)

# 绑定工具到 LLM
llm_for_planner = llm.bind_tools(planning_tools)
llm_for_result = llm.bind_tools(planning_result_tools)
llm_for_repo = llm.bind_tools(repo_tools)  # [新增]


# --- 辅助函数 ---


def _extract_code_from_string(content: str) -> str:
    """从 Markdown 文本中提取代码块"""
    code_blocks = re.findall(r"```(?:python|cpp|rust)?\n(.*?)\n```", content, re.DOTALL)
    if code_blocks:
        return code_blocks[-1]
    return ""


def _switch_context(target_library: str, problem_statement: str):
    INDEX_PATH = os.environ.get("INDEX_PATH", ".")
    repo_mapping = {
        "seal": "microsoft_seal",
        "openfhe": "openfhe",
        "tfhe": "tfhe",
        "tenseal": "tenseal",
        "default": "HE",
    }
    repo_name = repo_mapping.get(target_library, "HE")

    os.environ["GRAPH_INDEX_DIR"] = f"{INDEX_PATH}/index/graph_index_v2.3"
    os.environ["BM25_INDEX_DIR"] = f"{INDEX_PATH}/index/BM25_index"

    custom_instance = {
        "instance_id": repo_name,
        "repo": repo_name,
        "base_commit": "main",
        "problem_statement": problem_statement,
        "patch": "",
    }
    print(f"🔄 [System] Context switched to: {repo_name}")
    set_current_issue(instance_data=custom_instance)


# --- 节点定义：规划阶段 ---


def analyze_intent_node(state: MergedState):
    """
    Node 0 (Step 1): Intent Analysis
    目标：分析意图，并从工具调用中直接获取明确的画像。
    """
    messages = state["messages"]
    sys_msg = SystemMessage(content=INTENT_ANALYSIS_PROMPT)

    # 调用 LLM
    response = llm_for_planner.invoke([sys_msg] + messages)

    # 默认值
    determined_persona = "Developer"
    target_library = "default"

    if response.tool_calls:
        args = response.tool_calls[0].get("args", {})

        # [修改] 直接获取，不再猜测！
        # 因为我们修改了工具定义，LLM 会被迫在这个字段填入 "Developer" 或 "Researcher"
        if "user_persona" in args:
            determined_persona = args["user_persona"]

        if "target_library" in args:
            target_library = args["target_library"]

    print(f"🕵️ [Intent Analysis] Persona: {determined_persona} | Lib: {target_library}")

    return {
        "messages": [response],
        "user_persona": determined_persona,  # 绝对准确，不仅是稳健
        "target_library": target_library,
    }


def generate_plan_node(state: MergedState):
    """
    Node 0 (Step 2): Plan Generation
    目标：接收 Tool 输出的 Raw Docs，结合用户画像，生成最终 Plan。
    """
    last_message = state["messages"][-1]  # 这是 ToolMessage (Recall 的结果)

    # 1. 获取上下文
    retrieved_context = last_message.content

    # 2. 回溯获取 Persona (从上一步的 AIMessage 里找，或者从 State 里找)
    # 假设我们在 analyze_intent_node 的 response.tool_calls 里能分析出来
    # 或者我们在 State 里不仅存 messages，还存显式的 persona
    # 这里做一个简单的容错：
    user_query = state["messages"][0].content

    # 临时逻辑：解析上一步 Tool Call 的参数来确定 Library 和潜在的 Persona
    # 更严谨的做法是在 analyze_intent_node 使用 with_structured_output
    user_persona = state.get("user_persona", "Developer")
    target_library = state.get("target_library", "default")

    print(f"🧐 [Planner] Persona identified: {user_persona} | Lib: {target_library}")

    # 3. 组装 Prompt (Prompt Injection)
    # 将 Prompt 视为 User 输入的一部分，或者 System Message
    input_prompt = PLANNING_PROMPT.format(
        user_query=user_query,
        target_library=target_library,
        user_persona=user_persona,
        retrieved_context=retrieved_context,
    )

    # 4. 调用 LLM 生成 Plan
    # 注意：这里需要绑定 set_planning_result 工具，让 LLM 最终提交
    msg = HumanMessage(content=input_prompt)
    response = llm_for_result.invoke(state["messages"] + [msg])

    return {"messages": [response]}


def finalize_plan_node(state: MergedState):
    last_message = state["messages"][-1]

    # 1. [核心] 获取包含“参考模块”和“路径”的详细思考过程
    # 这是 LLM 在调用工具前生成的 Chain-of-Thought 文本
    detailed_thought = last_message.content if last_message.content else ""
    target_library = state.get("target_library", "default")
    final_plan_args = "No plan provided."

    for tool_call in last_message.tool_calls:
        if tool_call["name"] == "set_planning_result":
            target_library = tool_call["args"].get("target_library", "default")
            final_plan_args = tool_call["args"].get("final_plan", "")
            break

    # 2. [核心] 拼接完整计划
    # 将详细思考（含路径）和工具参数（含总结）合并，作为 upstream_plan 传递给下游
    full_plan = f"""
=== Planning Phase Detailed Analysis (Contains File Paths) ===
{detailed_thought}

=== Execution Plan Summary ===
{final_plan_args}
"""

    user_query = "Fix issue"
    for m in reversed(state["messages"]):
        if isinstance(m, HumanMessage):
            user_query = m.content
            break

    _switch_context(target_library, user_query)
    print(f"📝 [Planner] Plan Confirmed. Target: {target_library}")
    print(f"计划：{full_plan}")
    trigger_message = AIMessage(
        content="Plan Confirmed. Context switched. Ready for retrieval."
    )
    delete_operations = [RemoveMessage(id=m.id) for m in state["messages"]]
    return {
        "target_library": target_library,
        "upstream_plan": full_plan,  # <--- 这里将完整信息放入状态
        "messages": delete_operations + [trigger_message],
    }


# --- [新增] 节点定义：代码检索 (Phase 1: Repo Exec) ---
# graph.py


def repo_query_node(state: MergedState):
    """
    Node 1: Repo Executor
    策略：正则提取 -> 仅将提取结果传给 LLM (屏蔽完整计划) -> 进入检索循环
    """
    upstream_plan = state.get("upstream_plan", "")
    user_persona = state.get("user_persona", "Developer")
    messages = state["messages"]

    # 1. 判断是否是该阶段的第一次进入 (Lookback check)
    is_first_entry = False
    last_msg = messages[-1]

    # 判定标准：上一条消息是 Plan 确认消息，或者是 Loop 中的工具返回
    # 如果是 ToolMessage，说明已经在 Loop 里了 -> is_first_entry = False
    # 如果是 AIMessage (Plan Confirmed) 或 ToolMessage(set_planning_result)，说明刚进来
    if "Plan Confirmed" in str(last_msg.content) or (
        isinstance(last_msg, ToolMessage) and last_msg.name == "set_planning_result"
    ):
        is_first_entry = True

    if is_first_entry:
        # === A. 首次进入：执行提取 & 构建纯净上下文 ===

        # 1. 正则提取路径
        path_pattern = r"-\s*(?:文件路径|文件|File):\s*(.+)"

        found_paths = re.findall(path_pattern, upstream_plan)
        clean_paths = [p.strip().strip("`'\"") for p in found_paths if p.strip()]

        if clean_paths:
            # 【关键】如果提取成功，只给 LLM 看这个列表，完全屏蔽 upstream_plan 的推理部分
            target_files_str = "\n".join([f"- {p}" for p in clean_paths])
            plan_content = f"""
【已锁定的目标文件列表 (Target Files)】
请专注于检索以下文件，忽略之前的任何推理上下文：

{target_files_str}
"""
            print(
                f"✅ [Repo Exec] Extracted {len(clean_paths)} paths. Full plan masked."
            )
        else:
            # 兜底：如果正则真的一条都没提出来，为了不报错，只能给完整版，或者给一个提示
            print("⚠️ [Repo Exec] Regex extraction failed. Falling back to full plan.")
            plan_content = upstream_plan

        # 2. 构造 System Prompt
        print(f"我是{user_persona}，文件清单是：{plan_content}")
        content = REPO_EXEC_PROMPT.format(plan=plan_content, user_persona=user_persona)
        sys_msg = SystemMessage(content=content)
        hint_text = "开始执行检索 (Start Retrieval)."
        if user_persona == "Developer":
            hint_text += " ⚠️ 严格模式警告：禁止任何搜索或发散行为 (STRICT MODE: NO SEARCHING)，禁止在此阶段生成代码。"
        # 3. 构造 Human Hint (启动指令)
        human_hint = HumanMessage(content=hint_text)

        # 4. 调用 LLM (注入 System Prompt)
        # 注意：这里我们把 sys_msg 加在 messages 之前或者之中
        response = llm_for_repo.invoke([sys_msg] + messages + [human_hint])

    else:
        # === B. 循环中：根据工具反馈继续 ===
        # 不需要重复发送 System Prompt，LLM 依然保有上下文
        print("🔄 [Repo Exec] Analyzing tool output...")
        response = llm_for_repo.invoke(messages)

    return {"messages": [response]}


# 注意：这里我们使用一个简单的线性流，假设 LLM 一定会调用工具，或者直接返回
# 如果模型调用了工具，会进入 repo_tool_exec，然后我们让它流向 spec_solution


# --- 节点定义：规格与生成 (Phase 2: Spec & Gen) ---


def spec_node(state: MergedState):
    """
    Node 2: Spec Generator
    可以看到历史记录中 Recall 的结果(Plan阶段) 和 Repo Exec 的结果(上一阶段)
    """
    upstream_plan = state.get("upstream_plan", "No upstream plan found.")
    final_spec_prompt = SPEC_PROMPT.format(upstream_plan=upstream_plan)
    msg = HumanMessage(content=final_spec_prompt)

    # 调用 LLM
    response = llm.invoke(state["messages"] + [msg])

    # 【深度修复】防御性清理：彻底清除幻觉工具调用
    # 必须同时清理 tool_calls 属性和 additional_kwargs 中的原始数据
    has_tool_calls = response.tool_calls
    has_raw_tool_calls = "tool_calls" in response.additional_kwargs

    if has_tool_calls or has_raw_tool_calls:
        print("⚠️ [Spec Node] Detected hallucinated tool calls. Scrubbing deeply...")

        # 1. 清除 LangChain 标准属性
        response.tool_calls = []
        if hasattr(response, "invalid_tool_calls"):
            response.invalid_tool_calls = []

        # 2. 【关键】清除底层原始数据 (LiteLLM/OpenAI 使用此数据重建请求)
        if "tool_calls" in response.additional_kwargs:
            del response.additional_kwargs["tool_calls"]

        # 3. 清除旧版 function_call (以防万一)
        if "function_call" in response.additional_kwargs:
            del response.additional_kwargs["function_call"]

    print(f"📜 [Spec Generated] \n{response.content[:100]}...")

    return {"messages": [response], "implementation_plan": response.content}


def coding_node(state: MergedState):
    spec = state.get("implementation_plan", "")
    prompt = CODING_PROMPT.format(spec=spec, rule=HOMOMORPHIC_ENCRYPTION_RULE)
    msg = HumanMessage(content=prompt)
    response = llm.invoke(state["messages"] + [msg])
    extracted_code = _extract_code_from_string(response.content)
    return {
        "messages": [response],
        "current_code": extracted_code,
        "iteration_count": 0,
        "is_pass": False,
    }


# --- 节点定义：优化与修复 (Phase 3: Test & Pure Fix) ---


def test_node(state: MergedState):
    """
    [修改版] 使用 Daytona 同步工具执行测试
    """
    code = state.get("current_code", "")
    if not code:
        return {"test_results": ["Error: No code found to test."]}

    print(f"🧪 [Testing] Iteration {state.get('iteration_count')}")

    # [修改] 直接调用同步函数，无需 loop.run_until_complete
    # run_polyglot_interpreter 现在是 tools.py 中的新版 Daytona 函数
    raw_results = run_polyglot_interpreter([code])

    processed_results = []
    for item in raw_results:
        # 兼容 tools.py 返回的字典结构
        if isinstance(item, dict):
            if "error" in item:
                processed_results.append(f"Runtime Error:\n{item['error']}")
            elif "output" in item:
                processed_results.append(f"Execution Output:\n{item['output']}")
            else:
                processed_results.append(f"Result: {json.dumps(item)}")
        else:
            processed_results.append(str(item))

    return {"test_results": processed_results}


def review_node(state: MergedState):
    requirement = state.get("upstream_plan", "Ensure code correctness.")
    prompt = REVIEW_PROMPT.format(
        user_requirement=requirement,
        test_results="\n".join(state["test_results"]),
        format_instructions=parser.get_format_instructions(),
    )
    response = llm.invoke([HumanMessage(content=prompt)])

    try:
        review_data = parser.parse(response.content)
        print(f"🧐 [Review] Pass: {review_data.is_pass}")
        return {"is_pass": review_data.is_pass, "review_feedback": review_data.feedback}
    except Exception as e:
        return {"is_pass": False, "review_feedback": f"Review parsing failed: {e}"}


def fix_node(state: MergedState):
    """Pure LLM Fix"""
    current_spec = state.get("implementation_plan", "")
    prompt = FIX_PROMPT.format(
        refined_context=current_spec,
        test_feedback=state.get("review_feedback", ""),
        test_results="\n".join(state["test_results"]),
        code=state["current_code"],
    )
    response = llm.invoke(state["messages"] + [HumanMessage(content=prompt)])
    updates = {"messages": [response]}
    new_code = _extract_code_from_string(response.content)
    if new_code:
        updates["current_code"] = new_code
    updates["iteration_count"] = state["iteration_count"] + 1
    return updates


def should_fix(state: MergedState):
    if state["is_pass"]:
        return "explain"  # Pass -> Explain
    if state["iteration_count"] >= 3:
        return "explain"  # Max Retries -> Explain
    return "fix"


def explain_code_node(state: MergedState):
    """
    Node: Explain Code
    功能：任务结束前，结合用户原始需求解释代码，并告知改动点。
    """
    # 1. 获取最终代码
    final_code = state.get("current_code", "")

    # 2. 获取最初的用户需求 (遍历历史消息找到第一条 HumanMessage)
    user_query = "用户未提供具体需求"
    for msg in state["messages"]:
        if isinstance(msg, HumanMessage):
            user_query = msg.content
            break

    # 3. 组装 Prompt (已移除 upstream_plan)
    prompt = CODE_EXPLAIN_PROMPT.format(user_query=user_query, code=final_code)

    # 4. 调用 LLM
    msg = HumanMessage(content=prompt)
    response = llm.invoke(state["messages"] + [msg])

    print(
        f"📘 [Explanation] Generated explanation for {len(final_code)} chars of code."
    )

    # 返回结果
    return {"messages": [response]}


# --- 构建 Graph ---


workflow = StateGraph(MergedState)

# Phase 0: Planning
workflow.add_node("analyze_intent", analyze_intent_node)  # Step 1
workflow.add_node("planner_tool_exec", planner_tool_node)  # Tool Execution
workflow.add_node("generate_plan", generate_plan_node)
workflow.add_node("finalize_plan", finalize_plan_node)

# Phase 1: Repo Execution [新增]
workflow.add_node("repo_query_node", repo_query_node)
workflow.add_node("repo_tool_exec", repo_tool_node)

# Phase 2: Spec & Gen
workflow.add_node("spec_solution", spec_node)
workflow.add_node("generate_code", coding_node)

# Phase 3: Test & Fix
workflow.add_node("test_code", test_node)
workflow.add_node("review_code", review_node)
workflow.add_node("fix_code", fix_node)

workflow.add_node("explain_code", explain_code_node)

# === Edges ===

# Entry
workflow.add_edge(START, "analyze_intent")

# Analyze -> Tool
# 假设 Analyze 必定调用工具 (prompt 强约束)
workflow.add_edge("analyze_intent", "planner_tool_exec")

# Tool -> Generate Plan (线性连接，不再循环)
workflow.add_edge("planner_tool_exec", "generate_plan")
workflow.add_edge("generate_plan", "finalize_plan")

# [关键路径] Planning Done -> Repo Query
workflow.add_edge("finalize_plan", "repo_query_node")


# [关键路径] Repo Query -> Tool -> Spec
# 这里我们简化处理：RepoQuery 调用工具，工具执行完直接去 Spec
# 如果 RepoQuery 没调工具（比较少见），也直接去 Spec
def route_repo(state: MergedState):
    """
    边条件：决定是继续查 (repo_tool_exec) 还是去生成 (spec_solution)
    (替代了旧的 route_repo，增加了循环终止判断)
    """
    last_message = state["messages"][-1]

    # 1. 优先检查：模型是否发起了工具调用？
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "repo_tool_exec"

    # 2. 检查结束标记 (Context Sufficient)
    content = last_message.content or ""
    if "CONTEXT_SUFFICIENT" in content:
        print("✅ [Repo Exec] Context confirmed sufficient. Moving to Spec.")
        return "spec_solution"

    # 3. 兜底策略
    # 如果没调工具也没发信号，默认为完成，防止死循环
    print("⚠️ [Repo Exec] No tool calls. Assuming retrieval complete.")
    return "spec_solution"


workflow.add_conditional_edges(
    "repo_query_node",
    route_repo,
    {"repo_tool_exec": "repo_tool_exec", "spec_solution": "spec_solution"},
)
workflow.add_edge("repo_tool_exec", "repo_query_node")

# Spec -> Code -> Test
workflow.add_edge("spec_solution", "generate_code")
workflow.add_edge("generate_code", "test_code")

# Test -> Review
workflow.add_edge("test_code", "review_code")

# Review -> Fix
workflow.add_conditional_edges(
    "review_code", should_fix, {"fix": "fix_code", "explain": "explain_code"}
)
workflow.add_edge("fix_code", "test_code")
workflow.add_edge("explain_code", END)


# --- Compile ---
code_generate_graph = workflow.compile()

CompiledSubAgent(
    name="code_generate",
    description="Linear HE code gen: Planning -> RepoExec -> Spec -> Code -> Test/Fix.",
    runnable=code_generate_graph,
)
