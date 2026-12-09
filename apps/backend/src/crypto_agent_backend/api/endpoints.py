import hashlib
import json
import os
import re
from pathlib import Path
from typing import Dict, List, Optional, Union
from urllib.parse import urlsplit

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse, RedirectResponse, StreamingResponse
from pydantic import BaseModel, Field

from crypto_agent_backend.api.auth import AuthenticatedPrincipal, authenticated_principal
from crypto_agent_core.runtime.services.chat import chat_service
from crypto_agent_core.runtime.context import global_checkpointer
from crypto_agent_domain.report.domain.report_memory import (
    MemoryNamespace,
    ReportMemoryDeletionCoordinator,
    ReportMemoryService,
)
from crypto_agent_domain.report.workflows.report_lifecycle.downloads import ReportDownloadRegistry
from crypto_agent_domain.report.workflows.report_lifecycle.runtime_config import (
    DEFAULT_RUNTIME_ROOT,
    _build_lifecycle_store,
    _build_memory_artifact_object_store,
    _delete_writer_namespace,
)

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


def _download_registry() -> ReportDownloadRegistry:
    root = Path(os.environ.get(REPORT_RUNTIME_ROOT_ENV, str(DEFAULT_RUNTIME_ROOT))).expanduser().resolve()
    return ReportDownloadRegistry(root)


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


def _validate_registered_file(path: str, expected_sha256: str | None) -> Path:
    target = Path(path).resolve()
    if target.suffix.lower() != ".docx":
        raise HTTPException(status_code=400, detail="only .docx report files can be downloaded")
    if not target.is_file():
        raise HTTPException(status_code=404, detail="report file not found")
    if not expected_sha256:
        raise HTTPException(status_code=500, detail="report artifact digest is missing")
    actual = hashlib.sha256(target.read_bytes()).hexdigest()
    if actual != expected_sha256:
        raise HTTPException(status_code=409, detail="report artifact integrity check failed")
    return target


@router.post("/chat/completions")
async def chat_completions(
    request: ChatCompletionRequest,
    principal: AuthenticatedPrincipal = Depends(authenticated_principal),
):
    request.model = "密测智能体"
    """
    OpenAI 兼容的聊天补全接口
    """
    chat_id = request.metadata.chat_id if request.metadata else None
    asserted_user_id = request.metadata.user_id if request.metadata else None
    if not chat_id:
        raise HTTPException(status_code=400, detail="chat_id is required in metadata")
    if asserted_user_id and asserted_user_id != principal.user_id:
        raise HTTPException(status_code=403, detail="metadata user_id does not match authenticated principal")
    user_id = principal.user_id
    if request.metadata is None:
        request.metadata = ChatCompletionMetadata()
    request.metadata.user_id = principal.user_id
    configurable = _request_configurable(request)
    configurable["tenant_id"] = principal.tenant_id
    configurable["user_id"] = principal.user_id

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
async def download_report(
    artifact_id: str = Query(..., description="Opaque published report artifact id"),
    principal: AuthenticatedPrincipal = Depends(authenticated_principal),
):
    try:
        artifact = await _download_registry().load_for_owner(
            artifact_id,
            tenant_id=principal.tenant_id,
            owner_user_id=principal.user_id,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    if artifact.kind == "url":
        return RedirectResponse(_resolve_download_redirect_url(artifact.target), status_code=307)
    target = _validate_registered_file(artifact.target, artifact.sha256)
    return FileResponse(
        path=target,
        filename=artifact.filename,
        media_type=DOCX_MEDIA_TYPE,
    )


@router.delete("/report/memory")
async def delete_report_memory(
    thread_id: str = Query(..., min_length=1, description="Logical conversation thread id"),
    principal: AuthenticatedPrincipal = Depends(authenticated_principal),
):
    runtime_root = Path(os.environ.get(REPORT_RUNTIME_ROOT_ENV) or DEFAULT_RUNTIME_ROOT).expanduser().resolve()
    lifecycle_root = runtime_root / "lifecycle"
    configurable = {
        "tenant_id": principal.tenant_id,
        "user_id": principal.user_id,
        "thread_id": thread_id,
        "lifecycle_root": str(lifecycle_root),
        "lifecycle_root_roots": [str(runtime_root)],
        "lifecycle_physical_namespace": True,
    }
    lifecycle_store = _build_lifecycle_store({"configurable": configurable})
    namespace = MemoryNamespace(
        tenant_id=principal.tenant_id,
        owner_user_id=principal.user_id,
        thread_id=thread_id,
    )
    memory_artifact_store = _build_memory_artifact_object_store(configurable)

    async def cleanup_writer(stage, scope, _journal):
        if stage == "lifecycle":
            await _delete_writer_namespace(scope.tenant_id, scope.owner_user_id, scope.thread_id)

    coordinator = ReportMemoryDeletionCoordinator(
        memory_service=ReportMemoryService(lifecycle_store.session_store),
        store=lifecycle_store.session_store,
        lifecycle_root=lifecycle_root,
        vector_root=lifecycle_store.session_store.root_dir / "vectors" / "memory",
        object_store=memory_artifact_store,
        artifact_cleanup_enabled=memory_artifact_store is not None,
        checkpoint_saver=global_checkpointer,
        stage_hook=cleanup_writer,
    )
    journal = await coordinator.delete(namespace)
    return {
        "namespace_id": namespace.namespace_id,
        "status": journal["status"],
        "completed_stages": journal["completed_stages"],
    }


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
