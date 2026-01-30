import json
from typing import Dict, List

from dotenv import load_dotenv
from fastapi.responses import StreamingResponse
from langgraph.errors import GraphInterrupt
from langgraph.types import Command
from pydantic import BaseModel

from crypto_agent_core import agent
from crypto_agent_core.runtime.nodes import user_friendly_output_node

load_dotenv()


# OpenAI兼容的数据模型
class ChatCompletionMessage(BaseModel):
    role: str  # "system", "user", "assistant"
    content: str
    name: str = None


class ChatCompletionMetadata(BaseModel):
    chat_id: str = None
    user_id: str = None


class ChatCompletionRequest(BaseModel):
    model: str = "langgraph-agent"
    messages: List[ChatCompletionMessage]
    stream: bool = False
    temperature: float = 0.7
    max_tokens: int = 2000
    metadata: ChatCompletionMetadata = None


def convert_to_agent_messages(
    openai_messages: List[ChatCompletionMessage],
) -> List[Dict]:
    """将OpenAI格式消息转换为Agent格式"""
    return [{"role": msg.role, "content": msg.content} for msg in openai_messages]


def build_sse_chunk(run_id: str, content: str, model: str) -> str:
    """构建 SSE 数据包"""
    data = {
        "id": f"chatcmpl-{run_id}",
        "object": "chat.completion.chunk",
        "created": 1677652288,
        "model": model,
        "choices": [{"index": 0, "delta": {"content": content}, "finish_reason": None}],
    }
    return f"data: {json.dumps(data)}\n\n"


async def xuanzhi_v3_chat_completions(request: ChatCompletionRequest):
    """OpenAI兼容的聊天补全接口"""
    chat_id = request.metadata.chat_id
    agent_instance = agent.create_main_agent()

    prev_state = agent_instance.get_state({"configurable": {"thread_id": chat_id}})

    if prev_state.interrupts:
        agent_input = Command(
            resume=convert_to_agent_messages(request.messages)[-1]["content"]
        )
    else:
        agent_input = {
            "messages": convert_to_agent_messages(request.messages),
        }

    if request.stream:

        async def stream_generator():
            thinking_flag = False

            async for event in agent_instance.astream_events(
                input=agent_input,
                config={"recursion_limit": 50, "configurable": {"thread_id": chat_id}},
            ):
                content = ""

                if event["event"] == "on_tool_error":
                    error = event["data"].get(
                        "error", "An error occurred while executing the tool."
                    )
                    if isinstance(error, GraphInterrupt):
                        error_message = error.args[0][0].value
                    else:
                        error_message = str(error)
                    content = f"\n{error_message}\n"

                if event["event"] == "on_custom_event":
                    if event["name"] == "thinking::beginning":
                        thinking_flag = True
                        content = "<thinking>\n"
                    elif event["name"] == "thinking::ending":
                        thinking_flag = False
                        content = "</thinking>\n"

                elif event["event"] == "on_chat_model_stream":
                    chunk = event["data"].get("chunk")
                    if "internal::progress" in event.get("tags") and thinking_flag:
                        pass
                    else:
                        content = chunk.content

                elif event["event"] == "on_chat_model_end":
                    if "internal::progress" in event.get("tags") and thinking_flag:
                        async for chunk in user_friendly_output_node(
                            event["data"].get("output")
                        ):
                            yield build_sse_chunk(
                                event["run_id"], chunk.content, request.model
                            )

                elif event["event"] == "on_tool_end":
                    if event["name"] == "write_todos":
                        todo_list = event["data"].get("output").update["todos"]
                        content = "\n"

                        for i, item in enumerate(todo_list):
                            status = item.get("status", "pending")

                            if status == "completed":
                                continue
                            elif status == "in_progress":
                                if i == 0:
                                    thinking_flag = True
                                    content += "<thinking>\n"
                                content += f"### {item.get('content', '')}\n"
                                break
                            else:  # pending
                                continue
                        else:
                            if thinking_flag:
                                content += "</thinking>\n"
                                thinking_flag = False

                if content:
                    yield build_sse_chunk(event["run_id"], content, request.model)

            yield "data: [DONE]\n\n"

        return StreamingResponse(
            stream_generator(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
            },
        )

    else:
        raise NotImplementedError()
