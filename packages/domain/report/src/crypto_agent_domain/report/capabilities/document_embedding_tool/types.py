from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class DocumentEmbeddingInput(BaseModel):
    """文档向量化工具输入。"""

    model_config = ConfigDict(extra="ignore")

    files: list[dict[str, Any]] = Field(default_factory=list)
    existing_uris: list[str] = Field(default_factory=list)
    data_dir: str = Field(..., min_length=1)


class DocumentEmbeddingFailure(BaseModel):
    """单个文件向量化失败信息。"""

    model_config = ConfigDict(extra="ignore")

    file_id: str
    uri: str
    error: str


class DocumentEmbeddingOutput(BaseModel):
    """文档向量化工具输出。"""

    model_config = ConfigDict(extra="ignore")

    file_vector_uri: list[str] = Field(default_factory=list)
    embedded_files: list[dict[str, str]] = Field(default_factory=list)
    failures: list[DocumentEmbeddingFailure] = Field(default_factory=list)
