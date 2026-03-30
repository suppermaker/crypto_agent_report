from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping, Optional, Protocol, TypedDict


#
# 基础 DTO 类型
#

class HttpResponse(TypedDict):
    status_code: int
    json_data: Any


class VectorEmbedResult(TypedDict):
    uri: str


class VectorQueryResult(TypedDict):
    uri: str
    score: float


class RenderResult(TypedDict):
    output_path: str
    warnings: list[str]


class UploadResult(TypedDict):
    object_name: str
    uri: str
    download_url: Optional[str]


#
# Tool 协议定义
#

class FileStoreTool(Protocol):
    """
    本地/会话文件存取抽象。

    注意：这里只描述“能力”，不绑定具体目录结构，以便后续替换实现。
    """

    async def read_json(self, path: str | Path) -> Mapping[str, Any]: ...

    async def write_json(self, path: str | Path, payload: Mapping[str, Any]) -> None: ...

    async def ensure_dir(self, path: str | Path) -> None: ...

    async def remove_expired(self, directory: str | Path, max_age_seconds: int) -> None: ...


class HttpTool(Protocol):
    """
    HTTP 客户端抽象。

    - 统一 get/post 行为与错误语义
    - 上层只关心 status_code 与解析后的 json_data
    """

    async def get(
        self,
        url: str,
        *,
        headers: Optional[Mapping[str, str]] = None,
        params: Optional[Mapping[str, Any]] = None,
        timeout_seconds: float = 30.0,
    ) -> HttpResponse: ...

    async def post(
        self,
        url: str,
        *,
        headers: Optional[Mapping[str, str]] = None,
        json_body: Optional[Mapping[str, Any]] = None,
        timeout_seconds: float = 30.0,
    ) -> HttpResponse: ...


class VectorTool(Protocol):
    """
    向量存取/检索抽象。
    """

    async def embed(self, uri: str, content: str) -> VectorEmbedResult: ...

    async def query(self, text: str, top_k: int = 5) -> list[VectorQueryResult]: ...


class TemplateRenderTool(Protocol):
    """
    模板渲染抽象（目前主要面向 docx）。
    """

    async def render_docx(
        self,
        template_path: str | Path,
        context: Mapping[str, Any],
        output_path: str | Path,
    ) -> RenderResult: ...


class ObjectStoreTool(Protocol):
    """
    对象存储抽象（MinIO / S3 等）。
    """

    async def upload_file(
        self,
        local_path: str | Path,
        object_name: str,
        *,
        metadata: Optional[Mapping[str, str]] = None,
    ) -> UploadResult: ...

    async def get_presigned_url(
        self,
        object_name: str,
        *,
        expiry_seconds: int = 3600,
    ) -> str: ...


#
# 选配：便于在测试中快速构造只读 View/配置对象
#

@dataclass(frozen=True)
class ToolConfig:
    """
    Tool 层的通用配置占位符。

    当前仅作为类型占位，后续可以按需扩展，例如：
    - 默认超时
    - 最大重试次数
    - 目标根目录 / bucket 名称等
    """

    name: str
    extra: Mapping[str, Any] | None = None

