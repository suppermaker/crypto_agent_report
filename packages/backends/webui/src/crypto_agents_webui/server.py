import ast
import re
from typing import List, Dict, TypedDict, Annotated
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
import uvicorn
from langgraph.graph import add_messages
from pydantic import BaseModel
import json

from dotenv import load_dotenv
from langchain_core.messages import convert_to_openai_messages, message_chunk_to_message, ToolMessage
# 你的LangGraph Agent
from crypto_agent_core import agent
from crypto_agent_mpc import MPCAgent

agent_instance = agent.init()

load_dotenv()


# OpenAI兼容的数据模型
class ChatCompletionMessage(BaseModel):
    role: str  # "system", "user", "assistant"
    content: str
    name: str = None


class ChatCompletionRequest(BaseModel):
    model: str = "langgraph-agent"
    messages: List[ChatCompletionMessage]
    stream: bool = False
    temperature: float = 0.7
    max_tokens: int = 2000


app = FastAPI(
    title="LangGraph Agent OpenAI API",
    description="LangGraph Agent的OpenAI兼容接口",
    version="1.0.0"
)


def convert_to_agent_messages(openai_messages: List[ChatCompletionMessage]) -> List[Dict]:
    """将OpenAI格式消息转换为Agent格式"""
    return [
        {"role": msg.role, "content": msg.content}
        for msg in openai_messages
    ]


def convert_todo_to_markdown(todo_string):
    """
    更灵活的版本，可以处理Python字典格式的字符串
    """
    try:
        # 尝试提取列表部分
        match = re.search(r'\[.*\]', todo_string, re.DOTALL)
        if not match:
            return "无法找到待办事项列表"

        # 使用ast.literal_eval安全地解析Python表达式
        todo_list = ast.literal_eval(match.group())

        markdown = "### 任务清单更新\n\n"

        for i, item in enumerate(todo_list, 1):
            content = item.get('content', '')
            status = item.get('status', 'pending')

            # 根据状态选择复选框
            if status == 'completed':
                checkbox = "- [x]"
            elif status == 'in_progress':
                checkbox = "- [ ]"
            else:  # pending, todo 或其他状态
                checkbox = "- [ ]"

            markdown += f"{checkbox} {i}. {content}\n"

        return markdown

    except (SyntaxError, ValueError) as e:
        return f"解析错误: {e}"


class State(TypedDict):
    chat_id: str
    messages: Annotated[list, add_messages]


@app.post("/openwebui-pipelines/api/stream")
async def stream(inputs: State):
    async def event_stream():
        # try:
        print(inputs['chat_id'])
        # print(f"\nReceived inputs: {inputs}\n")
        async for event in agent_instance.astream(input=inputs, stream_mode="messages", subgraphs=True,
                                         config={"recursion_limit": 60, "thread_id": inputs["chat_id"]}):
            # print(f"\nReceived event: {event}\n")
            # get first element of tuple
            message = message_chunk_to_message(event[1][0])
            if isinstance(message, ToolMessage):
                if convert_to_openai_messages(message)['content'] == 'Task completed. No further action required.':
                    yield '</thinking>'
                else:
                    yield "\n> - `🛠️` 工具调用成功\n"
                continue
            # print(f"\nConverted event: {message}\n")

            yield convert_to_openai_messages(message)['content']
        # except Exception as e:
        #     print(f"An error occurred: {e}")

    return StreamingResponse(event_stream(), media_type="application/json")


@app.post("/v1/chat/completions")
async def chat_completions(request: ChatCompletionRequest):
    """OpenAI兼容的聊天补全接口"""

    # 准备Agent输入
    agent_input = {
        "messages": convert_to_agent_messages(request.messages)
    }

    if request.stream:
        # async def stream_generator():
        #     """SSE流生成器"""
        #     # try:
        #     async for event in agent.astream(
        #             input=agent_input,
        #             stream_mode="messages",
        #             subgraphs=True,
        #             config={"recursion_limit": 50}
        #     ):
        #         message = message_chunk_to_message(event[1][0])
        #
        #         # # 跳过工具消息（或者根据需求处理）
        #         if isinstance(message, ToolMessage) and message.name == "write_todos":
        #             content = f"\n\n---\n{convert_todo_to_markdown(convert_to_openai_messages(message)['content'])}\n---\n\n"
        #         else:
        #             content = convert_to_openai_messages(message)['content']
        #         print(content, end='')
        #         # OpenAI SSE格式
        #         data = {
        #             "id": "chatcmpl-" + str(hash(str(event))),
        #             "object": "chat.completion.chunk",
        #             "created": 1677652288,
        #             "model": request.model,
        #             "choices": [{
        #                 "index": 0,
        #                 "delta": {"content": content},
        #                 "finish_reason": None
        #             }]
        #         }
        #
        #         yield f"data: {json.dumps(data)}\n\n"
        async def stream_generator():
            """SSE流生成器"""
            subagent_tool_calls = set()  # 跟踪 subagent 的 tool_call_id

            async for event in agent_instance.astream(
                    input=agent_input,
                    stream_mode="messages",
                    subgraphs=True,
                    config={"recursion_limit": 50}
            ):
                message = message_chunk_to_message(event[1][0])

                if isinstance(message, ToolMessage) and message.name == "write_todos":
                    content = f"\n\n---\n{convert_todo_to_markdown(convert_to_openai_messages(message)['content'])}\n---\n\n"
                else:
                    content = convert_to_openai_messages(message)['content']

                if (isinstance(message, ToolMessage) and
                        hasattr(message, 'tool_call_id') and
                        message.tool_call_id in subagent_tool_calls):
                    content = "\n"

                    # 记录 subagent 的 tool 调用
                if (hasattr(message, 'tool_calls') and
                        any(tc.get('name') == 'task' for tc in message.tool_calls or [])):
                    for tc in message.tool_calls or []:
                        if tc.get('name') == 'task':
                            subagent_tool_calls.add(tc.get('id'))

                if content:
                    print(content, end='')
                    data = {
                        "id": "chatcmpl-" + str(hash(str(event))),
                        "object": "chat.completion.chunk",
                        "created": 1677652288,
                        "model": request.model,
                        "choices": [{
                            "index": 0,
                            "delta": {"content": content},
                            "finish_reason": None
                        }]
                    }
                    yield f"data: {json.dumps(data)}\n\n"

            yield "data: [DONE]\n\n"

            #     # 发送结束标志
            #     yield "data: [DONE]\n\n"
            #
            # except Exception as e:
            #     print(f"Stream error: {e}")
            #     error_data = {
            #         "error": {"message": str(e)},
            #         "choices": [{
            #             "index": 0,
            #             "delta": {"content": f"错误: {str(e)}"},
            #             "finish_reason": "error"
            #         }]
            #     }
            #     yield f"data: {json.dumps(error_data)}\n\n"
            #     yield "data: [DONE]\n\n"

        return StreamingResponse(
            stream_generator(),
            media_type="text/event-stream",
            headers={
                'Cache-Control': 'no-cache',
                'Connection': 'keep-alive',
            }
        )

    else:
        # 非流式响应
        try:
            full_response = ""
            async for event in agent.astream(
                    input=agent_input,
                    stream_mode="messages",
                    subgraphs=True,
                    config={"recursion_limit": 50}
            ):
                message = message_chunk_to_message(event[1][0])
                if not isinstance(message, ToolMessage):
                    content = convert_to_openai_messages(message)['content']
                    full_response += content

            return {
                "id": "chatcmpl-" + str(hash(str(agent_input))),
                "object": "chat.completion",
                "created": 1677652288,
                "model": request.model,
                "choices": [{
                    "index": 0,
                    "message": {
                        "role": "assistant",
                        "content": full_response
                    },
                    "finish_reason": "stop"
                }],
                "usage": {
                    "prompt_tokens": 0,
                    "completion_tokens": 0,
                    "total_tokens": 0
                }
            }

        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))


@app.get("/v1/models")
async def list_models():
    """返回支持的模型列表（OpenAI兼容）"""
    return {
        "object": "list",
        "data": [
            {
                "id": "v3",
                "object": "model",
                "created": 1677610602,
                "owned_by": "custom"
            }
        ]
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    print("""
    ========================================
    LangGraph Agent OpenAI 兼容接口已启动！

    使用方法：
    1. 在OpenWebUI中添加自定义模型：
       - 模型ID: langgraph-agent
       - API Base URL: http://localhost:8000/v1
       - 选择 "OpenAI" 格式

    2. 直接调用API：
       curl -X POST http://localhost:8000/v1/chat/completions \\
         -H "Content-Type: application/json" \\
         -d '{
           "model": "langgraph-agent",
           "messages": [{"role": "user", "content": "你好"}],
           "stream": false
         }'

    服务器运行在: http://localhost:8000
    ========================================
    """)

    uvicorn.run(app, host="0.0.0.0", port=8000)
