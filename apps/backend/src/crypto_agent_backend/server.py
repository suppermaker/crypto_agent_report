import json
from typing import Dict, List

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import StreamingResponse, Response, FileResponse
from fastapi.staticfiles import StaticFiles
from langgraph.types import Command
from pydantic import BaseModel
import os
from crypto_agent_core import agent
import time
from langchain_openai import ChatOpenAI     
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage

load_dotenv()

script_path = os.path.abspath(__file__)
script_dir = os.path.dirname(script_path)
STATIC_DIR = os.path.join(script_dir, "../../../../static/report_agent_static")
node_titles = {
    # "preprocessor": "正在预处理系统信息...",
    "planner": "正在规划报告章节结构...",
    "writer": "正在生成报告正文内容..."
}
<<<<<<< HEAD
=======

class ForceDownloadStaticFiles(StaticFiles):
    async def get_response(self, path: str, scope) -> Response:
        # 获取原始文件响应
        response = await super().get_response(path, scope)
        if isinstance(response, FileResponse):
            filename = os.path.basename(path)
            response.headers["Content-Disposition"] = f"attachment; filename={filename}"
        
        return response
>>>>>>> v3.x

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


app = FastAPI(
    title="LangGraph Agent OpenAI API",
    description="LangGraph Agent的OpenAI兼容接口",
    version="1.0.0",
)
#挂载报告文件静态目录
print(f"静态文件目录: {STATIC_DIR}")
app.mount("/static", ForceDownloadStaticFiles(directory=STATIC_DIR), name="static")


# --- 新增：专门处理标题生成的辅助函数 ---
async def generate_title_stream(messages: List[ChatCompletionMessage], model_name: str):
    """
    使用轻量级 LLM 生成标题，不经过 Agent 复杂逻辑。
    """
    prompt_content = "\n".join([msg.content for msg in messages[-2:]])
    
    # 2. 初始化一个简单的 LLM (使用环境变量中的 KEY)
    # 你可以根据需要调整 model，比如用 gpt-3.5-turbo 或 gpt-4o-mini
    llm = ChatOpenAI(
        model="qwen-max", 
        base_url=os.getenv("QWEN_BASE_URL", ""),
        api_key=os.getenv("QWEN_API_KEY", ""),
        temperature=0.5,
        max_tokens=20
    )
    
    # 3. 调用 LLM
    try:
        response = await llm.ainvoke([HumanMessage(content=prompt_content)])
        title_content = response.content.strip().replace('"', '') # 去掉可能产生的引号
    except Exception as e:
        print(f"标题生成失败: {e}")
        title_content = "New Chat"

    # 4. 构造 OpenAI 兼容的流式响应
    # 虽然只有一句话，但为了兼容性，我们伪造一个流
    chunk_data = {
        "id": f"chatcmpl-title-{int(time.time())}",
        "object": "chat.completion.chunk",
        "created": int(time.time()),
        "model": model_name,
        "choices": [
            {"index": 0, "delta": {"content": title_content}, "finish_reason": None}
        ]
    }
    yield f"data: {json.dumps(chunk_data)}\n\n"
    


def convert_to_agent_messages(
    openai_messages: List[ChatCompletionMessage],
) -> List[Dict]:
    """将OpenAI格式消息转换为Agent格式"""
    return [{"role": msg.role, "content": msg.content} for msg in openai_messages]


@app.post("/v1/chat/completions")
async def chat_completions(request: ChatCompletionRequest):

    #处理标题生成请求
    if request.messages:
        last_msg = request.messages[-1]
        print(f"消息{request.messages}")
        # OpenWebUI 默认的标题生成 Prompt 包含这些关键词
        if last_msg.role == "user" and \
           "Generate a concise" in last_msg.content and \
           "summarizing the chat history" in last_msg.content:
            
            print("🚫 检测到 OpenWebUI 标题生成请求，拦截并使用轻量级 LLM 处理...")
            
            return StreamingResponse(
                generate_title_stream(request.messages, request.model),
                media_type="text/event-stream",
                headers={
                    "Cache-Control": "no-cache",
                    "Connection": "keep-alive",
                },
            )
        

    """OpenAI兼容的聊天补全接口"""
    chat_id = request.metadata.chat_id
    user_id = request.metadata.user_id
    agent_instance = agent.create_main_agent()

    prev_state = agent_instance.get_state({"configurable": {"thread_id": chat_id, "user_id": user_id}})

    if prev_state.interrupts:
        agent_input = Command(
            resume=convert_to_agent_messages(request.messages)[-1]["content"]
        )
    else:
        agent_input = {
            "messages": convert_to_agent_messages(request.messages),
        }
    #=====================================显示设置为流式响应
    request.stream = True

    if request.stream:

        async def stream_generator():
            subagent_tool_calls = set()
            thinking_flag = False

            async for event in agent_instance.astream_events(
                input=agent_input,
                config={"recursion_limit": 100, "configurable": {"thread_id": chat_id, "user_id": user_id}},
            ):
                content = ""
<<<<<<< HEAD
=======
                custom_event_name = ["report_generation", "auditor_report", "ask_user"]
>>>>>>> v3.x
                # 1. 处理节点开始 -> 自动开启思维链
                node_name = event.get("metadata", {}).get("langgraph_node", "")
                if event["event"] == "on_chain_start":
                    if node_name in node_titles:
                        if not thinking_flag:
                            thinking_flag = True
                            content = "<thinking>\n"
                        content += f"【当前阶段】{node_titles[node_name]}\n"
                    elif node_name == "renderer" or node_name == "auditor":
                        if thinking_flag:
                            content = "\n 内部处理逻辑已完成，准备渲染报告...\n</thinking>\n"
                            thinking_flag = False

                # 处理自定义进度事件 (on_custom_event)
                elif (
                    event["event"] == "on_custom_event"
                    and event["name"] == "progress_update"
                    and thinking_flag
                ):
                    # 这里的 data 是在 dispatch 时传的 {"text": "...", "node": "..."}
                    progress_text = event["data"].get("text", "")
                    content = f"\n{progress_text}\n"

                elif event["event"] == "on_custom_event" and event["name"] in custom_event_name:
                    progress_text = event["data"].get("text", "")
                    content = f"\n{progress_text}\n"

                # 处理消息流 (on_chat_model_stream)
                elif event["event"] == "on_chat_model_stream":
                    chunk = event["data"].get("chunk")
                    if chunk:
                        # 处理 ToolCall 记录逻辑
                        if (
                            hasattr(chunk, "tool_call_chunks")
                            and chunk.tool_call_chunks
                        ):
                            for tc_chunk in chunk.tool_call_chunks:
                                if tc_chunk.get("name") == "task":
                                    subagent_tool_calls.add(tc_chunk.get("id"))

                    # if "public_stream" in event.get("tags"):
                    if not thinking_flag:
                        content = chunk.content

                # 处理工具返回 (on_tool_end)
                elif event["event"] == "on_tool_end":
                    # 处理特定的工具返回结果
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
                #  捕获子图节点产生的状态消息
                elif event["event"] == "on_chain_stream":
                    chunk_data = event["data"].get("chunk")
                    if isinstance(chunk_data, dict) and "messages" in chunk_data:
                        raw_messages = chunk_data["messages"]
                        new_msg = None
                        if isinstance(raw_messages, list) and len(raw_messages) > 0:
                            new_msg = raw_messages[-1]
                        elif hasattr(raw_messages, "value") and isinstance(raw_messages.value, list):
                            new_msg = raw_messages.value[-1]

<<<<<<< HEAD
=======
                        # if new_msg and isinstance(new_msg, AIMessage) and new_msg.content:
                        #     content = new_msg.content
>>>>>>> v3.x
                        if new_msg and hasattr(new_msg, "content") and new_msg.content:
                            msg_content = new_msg.content
                            # 将子智能体返回的进度消息包装进思维链
                            if thinking_flag:
                                content = f"  > {msg_content.strip()}\n"
                            else:
                                content = msg_content

                # 统一发送 SSE 数据包
                if content:
                    data = {
                        "id": f"chatcmpl-{event['run_id']}",  # 使用 event 自带的 run_id
                        "object": "chat.completion.chunk",
                        "created": 1677652288,
                        "model": request.model,
                        "choices": [
                            {
                                "index": 0,
                                "delta": {"content": content},
                                "finish_reason": None,
                            }
                        ],
                    }
                    yield f"data: {json.dumps(data)}\n\n"
            if thinking_flag:
                data = {
                    "id": "final",
                    "object": "chat.completion.chunk",
                    "choices": [{"index": 0, "delta": {"content": "\n</thinking>\n"}, "finish_reason": None}]
                }
                yield f"data: {json.dumps(data)}\n\n"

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
        # # 非流式响应
        # try:
        #     full_response = ""
        #     async for event in agent_instance.astream(
        #             input=agent_input,
        #             stream_mode="messages",
        #             subgraphs=True,
        #             config={"recursion_limit": 50, "thread_id": request.chat_id}
        #     ):
        #         message = message_chunk_to_message(event[1][0])
        #         if not isinstance(message, ToolMessage):
        #             content = convert_to_openai_messages(message)['content']
        #             full_response += content
        #
        #     return {
        #         "id": "chatcmpl-" + str(hash(str(agent_input))),
        #         "object": "chat.completion",
        #         "created": 1677652288,
        #         "model": request.model,
        #         "choices": [{
        #             "index": 0,
        #             "message": {
        #                 "role": "assistant",
        #                 "content": full_response
        #             },
        #             "finish_reason": "stop"
        #         }],
        #         "usage": {
        #             "prompt_tokens": 0,
        #             "completion_tokens": 0,
        #             "total_tokens": 0
        #         }
        #     }
        #
        # except Exception as e:
        #     raise HTTPException(status_code=500, detail=str(e))


@app.get("/v1/models")
async def list_models():
    """返回支持的模型列表（OpenAI兼容）"""
    return {
        "object": "list",
        "data": [
            {"id": "v3", "object": "model", "created": 1677610602, "owned_by": "custom"}
        ],
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


def main():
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


if __name__ == "__main__":
    main()
