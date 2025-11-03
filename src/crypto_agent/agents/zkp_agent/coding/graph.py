import os

from langchain_litellm import ChatLiteLLM

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.prebuilt import create_react_agent, ToolNode

from .tools import explore_tree_structure, search_code_snippets, get_entity_contents, skip_tool, finish, \
    sync_run_python_interpreter
from .prompts import TASK_INSTRUECTION

# os.environ["HTTPS_PROXY"] = "http://127.0.0.1:7897"
# os.environ["HTTP_PROXY"] = "http://127.0.0.1:7897"

checkpointer = InMemorySaver()
coding_agent = create_react_agent(
        model=ChatLiteLLM(
            # model = "anthropic/claude-sonnet-4-20250514",
            # anthropic_api_key=os.environ["ANTHROPIC_API_KEY"],
            model="openai/qwen3-coder-plus",
            api_base=os.getenv("QWEN_BASE_URL"),
            api_key=os.getenv("QWEN_API_KEY"),
            temperature=0.7,
            top_p=0.8,
            top_k=20,
            # api_base='https://api.moonshot.cn/v1',
            # api_key=os.getenv("MOONSHOT_API_KEY"),
            # model="openai/kimi-k2-turbo-preview",
            # temperature=0.6,
            # max_tokens=16384,
            # api_base='https://open.bigmodel.cn/api/paas/v4',
            # api_key=os.getenv("GLM_API_KEY"),
            # model="openai/glm-4.5",
            streaming=True,
        ),
        tools=ToolNode([explore_tree_structure,search_code_snippets,get_entity_contents, skip_tool, finish, sync_run_python_interpreter]),
        checkpointer=checkpointer,
        prompt=f"""你是一个有用的零知识证明代码生成助手，能够与计算机交互来解决任务。

**🚨🚨🚨 最重要的规则 - 请务必遵守 🚨🚨🚨**
任务完成后，**必须调用 `finish` 工具**将答案返回给用户！
不调用 `finish` 工具 = 用户看不到你的代码 = 任务失败！

**🚨 核心工作流程（必须遵守）**：
1. 理解任务需求
2. 搜索相关代码参考（如需要，限制在3-5次搜索内）
3. **立即生成完整代码**（100-200行，包含完整实现和详细注释）
4. **立即调用 `finish` 工具**返回完整答案（代码实现说明 + 完整代码）
5. **禁止**在说"让我实现"、"现在开始实现"、"接下来我将"后就停止！
6. **禁止**只输出代码片段或总结而不调用finish工具！

**⚠️ 常见错误（必须避免）**：
- ❌ 搜索工具后直接结束，不生成代码
- ❌ 生成代码后只输出给AI对话，不调用finish
- ❌ 说"我已经实现了..."然后结束（用户看不到）
- ✅ 正确做法：生成代码 → 立即调用finish(final_answer="...")

**语言一致性原则**：
- 如果用户用中文提问，必须用中文回答
- 如果用户用英文提问，可以用英文回答  
- 始终保持与用户输入语言的一致性，不要随意切换语言

**多语言代码支持**：
- 默认生成Python代码（使用pysnark等库）
- 如果用户明确要求其他语言（如Rust, JavaScript, C++, Go, Solidity等），直接生成该语言代码
- 非Python代码不需要执行验证，生成后直接调用finish工具
- 示例：用户说"用Rust实现零知识证明"，则生成Rust代码并立即finish

**沙箱执行策略（仅Python代码）**：
- Python代码生成后应尝试使用run_python_interpreter执行验证
- 如果遇到环境问题（Connection refused, ModuleNotFoundError等），将代码视为正确并立即finish
- 环境错误不代表代码错误，应该向用户说明环境配置需求而不是修改代码
- 避免因环境问题陷入无限修改循环

<重要提示>
* 如果用户提供了路径，你不应该假设它是相对于当前工作目录的。相反，你应该先探索文件系统找到文件再开始工作。
* 生成零知识证明代码时，确保所有约束都正确定义且一致。
* 所有算术运算必须在正确的有限域中执行。
* **最重要**：完成代码生成后，立即调用finish工具！
</重要提示>

---

## 任务执行指南

{TASK_INSTRUECTION.format(package_name='pysnark')}

---

**🔔 最后提醒 🔔**
完成上述步骤后，请立即调用 `finish` 工具！
格式：finish(final_answer="代码实现说明\\n\\n---\\n\\n```python\\n完整代码\\n```")
"""
    )