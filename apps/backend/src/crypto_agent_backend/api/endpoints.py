import hashlib
import json
import os
import re
from pathlib import Path
from typing import Dict, List, Optional, Union
from urllib.parse import urlsplit

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse, RedirectResponse, StreamingResponse
from pydantic import BaseModel, Field

from crypto_agent_core.runtime.services.chat import chat_service
from crypto_agent_domain.report.capabilities.writer_artifact_store_tool import default_writer_output_dir

REPORT_DOWNLOAD_ROOTS_ENV = "REPORT_DOWNLOAD_ROOTS"
REPORT_RUNTIME_ROOT_ENV = "CRYPTO_AGENT_REPORT_RUNTIME_ROOT"
DOCX_MEDIA_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
REPORT_DOWNLOAD_REDIRECT_HOSTS_ENV = "REPORT_DOWNLOAD_REDIRECT_HOSTS"
DEFAULT_REPORT_DOWNLOAD_REDIRECT_HOSTS = {"s3.cryptollm.net"}

# ==================== 数据模型 (OpenAI 兼容) ====================


class ChatCompletionMessage(BaseModel):
    role: str = Field(..., description="system | user | assistant | tool")
    content: Union[str, List[Dict]] #支持多模态
    name: Optional[str] = None


class ChatCompletionMetadata(BaseModel):
    chat_id: Optional[str] = None
    user_id: Optional[str] = None
    report_id: Optional[str] = None
    system_id: Optional[str] = None
    report_name: Optional[str] = None
    system_name: Optional[str] = None


class ChatCompletionRequest(BaseModel):
    model: str = Field(default="langgraph-agent", description="模型名称")
    messages: List[ChatCompletionMessage]
    stream: bool = Field(default=False, description="是否流式响应")
    temperature: float = Field(default=0.7, ge=0, le=2)
    max_tokens: int = Field(default=2000, ge=1, le=4096)
    metadata: Optional[ChatCompletionMetadata] = Field(
        default_factory=ChatCompletionMetadata
    )


# ==================== OpenAI 兼容格式化工具 ====================


def build_sse_chunk(run_id: str, content: str, model: str) -> str:
    """构建 OpenAI 兼容的 SSE 数据包"""
    data = {
        "id": f"chatcmpl-{run_id}",
        "object": "chat.completion.chunk",
        "created": 1677652288,
        "model": model,
        "choices": [{"index": 0, "delta": {"content": content}, "finish_reason": None}],
    }
    return f"data: {json.dumps(data)}\n\n"


def build_thinking_sse(run_id: str, model: str, is_start: bool) -> str:
    """构建思考标签的 SSE（可根据需要自定义格式）"""
    tag = "<thinking>\n" if is_start else "</thinking>\n"
    return build_sse_chunk(run_id, tag, model)


# ==================== 路由处理 ====================

router = APIRouter(prefix="/v1", tags=["chat"])
REQUEST_CONTEXT_FIELDS = ("report_id", "system_id", "report_name", "system_name")
REQUEST_CONTEXT_PATTERN = re.compile(
    r"^(report_id|system_id|report_name|system_name)\s*:\s*(.+?)\s*$",
    re.MULTILINE,
)


def _request_configurable(request: ChatCompletionRequest) -> dict[str, str]:
    metadata = request.metadata or ChatCompletionMetadata()
    configurable = {
        field: str(value).strip()
        for field in REQUEST_CONTEXT_FIELDS
        if (value := getattr(metadata, field, None)) is not None and str(value).strip()
    }
    message_fields: dict[str, str] = {}
    for message in reversed(request.messages):
        if message.role != "user" or not isinstance(message.content, str):
            continue
        message_fields = {
            match.group(1): match.group(2).strip()
            for match in REQUEST_CONTEXT_PATTERN.finditer(message.content)
        }
        break
    for field, value in message_fields.items():
        configurable.setdefault(field, value)

    stable_seed = f"{metadata.chat_id or ''}\0{metadata.user_id or ''}".encode("utf-8")
    digest = hashlib.sha256(stable_seed).hexdigest()[:20]
    configurable.setdefault("report_id", f"report_{digest}")
    configurable.setdefault("system_id", f"system_{digest}")
    return configurable


def _download_allowed_roots() -> list[Path]:
    writer_root = default_writer_output_dir().resolve()
    roots = [writer_root, writer_root.parent / "render"]
    runtime_root = os.environ.get(REPORT_RUNTIME_ROOT_ENV)
    if runtime_root:
        roots.append(Path(runtime_root).expanduser().resolve())
    extra_roots = os.environ.get(REPORT_DOWNLOAD_ROOTS_ENV)
    if extra_roots:
        roots.extend(Path(root).expanduser().resolve() for root in extra_roots.split(os.pathsep) if root.strip())
    return roots


def _is_relative_to(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def _allowed_redirect_hosts() -> set[str]:
    raw_hosts = os.environ.get(REPORT_DOWNLOAD_REDIRECT_HOSTS_ENV)
    if not raw_hosts:
        return set(DEFAULT_REPORT_DOWNLOAD_REDIRECT_HOSTS)
    return {host.strip().lower() for host in raw_hosts.split(",") if host.strip()}


def _resolve_download_redirect_url(url: str) -> str:
    parsed = urlsplit(url)
    if parsed.scheme != "https":
        raise HTTPException(status_code=400, detail="download redirect url must use https")
    if parsed.hostname is None or parsed.hostname.lower() not in _allowed_redirect_hosts():
        raise HTTPException(status_code=403, detail="download redirect host is not allowed")
    if not parsed.path.lower().endswith(".docx"):
        raise HTTPException(status_code=400, detail="only .docx report files can be downloaded")
    if not parsed.query:
        raise HTTPException(status_code=400, detail="download redirect url must include signed query")
    return url


def _resolve_download_file(path: str) -> Path:
    target = Path(path).expanduser().resolve()
    if target.suffix.lower() != ".docx":
        raise HTTPException(status_code=400, detail="only .docx report files can be downloaded")
    if not any(_is_relative_to(target, root) for root in _download_allowed_roots()):
        raise HTTPException(status_code=403, detail="report path is outside allowed output roots")
    if not target.is_file():
        raise HTTPException(status_code=404, detail="report file not found")
    return target


@router.post("/chat/completions")
async def chat_completions(request: ChatCompletionRequest):
    request.model = "密测智能体"
    """
    OpenAI 兼容的聊天补全接口
    """
    chat_id = request.metadata.chat_id if request.metadata else None
    user_id = request.metadata.user_id if request.metadata else None
    if not chat_id:
        raise HTTPException(status_code=400, detail="chat_id is required in metadata")
    if not user_id:
        raise HTTPException(status_code=400, detail="user_id is required in metadata")
    configurable = _request_configurable(request)

    # 转换消息格式
    agent_messages = chat_service.convert_messages(
        [msg.model_dump() for msg in request.messages]
    )

    if request.stream:

        async def sse_generator():
            """将业务事件流转换为 SSE 格式"""
            async for event in chat_service.stream_chat(
                messages=agent_messages,
                model=request.model,
                chat_id=chat_id,
                user_id=user_id,
                configurable=configurable,
            ):
                if event.type == "done":
                    yield "data: [DONE]\n\n"
                    return

                elif event.type == "thinking_start":
                    yield build_thinking_sse(event.run_id, request.model, is_start=True)

                elif event.type == "thinking_end":
                    yield build_thinking_sse(
                        event.run_id, request.model, is_start=False
                    )

                elif event.type == "error":
                    yield build_sse_chunk(event.run_id, event.data, request.model)

                elif event.type == "content" and event.data:
                    yield build_sse_chunk(event.run_id, event.data, request.model)

        return StreamingResponse(
            sse_generator(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",  # 禁用 Nginx 缓冲
            },
        )

    else:
        # 非流式响应（需要聚合内容）
        full_content = []
        async for event in chat_service.stream_chat(
            messages=agent_messages,
            model=request.model,
            chat_id=chat_id,
            user_id=user_id,
            configurable=configurable,
        ):
            if event.type == "content":
                full_content.append(event.data)
            elif event.type == "error":
                raise HTTPException(status_code=500, detail=event.data)

        return {
            "id": f"chatcmpl-{chat_id}",
            "object": "chat.completion",
            "created": 1677652288,
            "model": request.model,
            "choices": [
                {
                    "index": 0,
                    "message": {"role": "assistant", "content": "".join(full_content)},
                    "finish_reason": "stop",
                }
            ],
        }


@router.get("/report/download")
async def download_report(path: str = Query(..., description="Absolute report .docx path under report output root")):
    target = _resolve_download_file(path)
    return FileResponse(
        path=target,
        filename=target.name,
        media_type=DOCX_MEDIA_TYPE,
    )


@router.get("/report/download-url")
async def download_report_url(url: str = Query(..., description="Signed https report download URL")):
    return RedirectResponse(_resolve_download_redirect_url(url), status_code=307)


@router.get("/models")
async def list_models():
    """OpenAI兼容的模型列表"""
    return {
        "object": "list",
        "data": [
            {
                "id": "bjx",
                "object": "model",
                "created": 1677610602,
                "owned_by": "custom",
            }
        ],
    }


@router.get("/health")
async def health_check():
    return {"status": "healthy"}
