from deepagents import FilesystemMiddleware
from deepagents.middleware import SkillsMiddleware
from langchain.agents import create_agent
from langchain.agents.middleware import TodoListMiddleware
from langgraph.config import get_config

from crypto_agent_core.runtime.router.router import route_domain_agent
from crypto_agent_infra.llm.completion.qwen import qwen3_max

system_prompt = "我是由西安电子科技大学NSS实验室研发的玄知密码大模型，擅长处理密码学相关问题。有什么可以帮助你的吗？"

from langchain_core.callbacks import adispatch_custom_event
from langchain_core.messages import AIMessage, SystemMessage


def build_orchestrator(checkpointer, backend):
    orchestrator = create_agent(
        model=qwen3_max,
        tools=[route_domain_agent],
        system_prompt=system_prompt,
        middleware=[
            TodoListMiddleware(),
            # SubAgentMiddleware(
            #     default_model=qwen3_max,
            #     default_tools=[],
            #     general_purpose_agent=False,  # 禁用通用 subagent
            #     subagents=[domain_agent_selector]  # 只使用自定义 subagents
            # ),
            SkillsMiddleware(backend=backend, sources=["/home/daytona/skills/"]),
            FilesystemMiddleware(backend=backend),
        ],
        checkpointer=checkpointer,
    )

    async def call(state):
        async for chunk in orchestrator.with_config(tags=["public_stream"]).astream(
            input={"messages": state["messages"]},
            stream_mode="updates",
            config=get_config(),
        ):
            # chunk 格式为 {"node_name": node_output}
            for node_name, node_output in chunk.items():
                if node_output is None:
                    continue

                raw_msgs = node_output.get("messages", [])

                msgs_to_process = (
                    raw_msgs.value if hasattr(raw_msgs, "value") else raw_msgs
                )

                if not isinstance(msgs_to_process, list):
                    msgs_to_process = [msgs_to_process]

                for msg in msgs_to_process:
                    if not msg.content and not (
                        hasattr(msg, "tool_calls") and msg.tool_calls
                    ):
                        continue

                    friendly_status = await user_friendly_outputer(msg)
                    status_text = friendly_status.content

                    await adispatch_custom_event(
                        "progress_update", {"text": status_text, "node": node_name}
                    )

        return {}

    return call


async def user_friendly_outputer(msg):
    # 将消息转换为字符串，确保 LLM 能读取完整上下文
    msg_content = str(msg)

    prompt = [
        SystemMessage(
            content="""你是一个正在解决复杂问题的资深 AI 工程师。请根据传入的 Agent 内部消息，生成一段**第一人称**的、具有**深度逻辑**的思维链（Chain of Thought）。

## 核心目标
不要简单翻译工具在做什么，而是要**像人类专家一样思考**。解释你观察到了什么，为什么这很重要，以及你打算怎么解决。

## 输出风格要求 (必须严格遵守)
1. **格式结构**：
   **[简短的动态标题]**
   [一段 2-3 句的内心独白，包含观察、推理和下一步计划]

2. **语气指南**：
   - 使用**第一人称 ("I")**。
   - 使用**认知动词**：例如 "I'm investigating..." (我正在调查), "I've realized..." (我意识到), "I'm considering..." (我正在考虑), "I decided to..." (我决定)。
   - **连接上下文**：如果这是工具的返回结果，解释这个结果对任务意味着什么；如果是工具调用，解释为什么要用这个工具。

3. **示例 (Few-Shot)**：

   - *输入（工具调用：npm install）*：
     **Refining the Environment**
     I've decided to tackle the dependency failure by running `npm install` locally. My focus is now on synchronizing the lockfile to ensure the Docker build environment matches my host configuration.

   - *输入（工具报错：EUSAGE）*：
     **Analyzing the Build Failure**
     I'm currently investigating a build failure tied to the package manager. The error code `EUSAGE` points to a potential mismatch in the lock files. I'm thinking of looking into ways to force a synchronization to avoid further inconsistencies.

   - *输入（搜索工具返回：关于 DPF 的论文）*：
     **Synthesizing Research Data**
     I've gathered the core theoretical papers on Distributed Point Functions (DPF). I'm now extracting the security proofs to verify if they meet our privacy requirements before proceeding to the implementation phase.

## 约束
- 必须用**中文**输出。
- 严禁出现 JSON 格式。
- 标题加粗。
"""
        ),
        AIMessage(content=msg_content),
    ]
    return await qwen3_max.ainvoke(prompt)
