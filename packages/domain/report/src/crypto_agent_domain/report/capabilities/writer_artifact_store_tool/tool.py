from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any

from crypto_agent_domain.report.tools.base import ToolResult
from crypto_agent_domain.report.tools.core.base import BaseTool
from crypto_agent_domain.report.tools.core.context import ToolExecutionContext
from crypto_agent_domain.report.tools.core.enums import ToolExposure
from crypto_agent_domain.report.tools.sessions import physical_session_key
from .types import WriterArtifactStoreInput, WriterArtifactStoreOutput


class WriterArtifactStoreToolImpl(BaseTool[WriterArtifactStoreInput, WriterArtifactStoreOutput]):
    """writer 章节中间产物文件工具，统一初始化、读取和保存 JSON。"""

    name = "writer_artifact_store"
    description = "Initialize, load, and save writer generated-data artifacts."
    input_model = WriterArtifactStoreInput
    output_model = WriterArtifactStoreOutput
    exposure = ToolExposure.INTERNAL_ONLY
    is_read_only = False
    is_concurrency_safe = False
    is_destructive = False

    async def execute(
        self,
        args: WriterArtifactStoreInput,
        context: ToolExecutionContext,
    ) -> ToolResult[WriterArtifactStoreOutput, ToolExecutionContext]:
        """按 action 执行 writer artifact 操作。"""
        if args.action == "init":
            if not context.tenant_id or not context.user_id or not context.thread_id:
                raise ValueError("trusted tenant_id, user_id and thread_id are required for writer artifact initialization")
            if args.thread_id != context.thread_id:
                raise ValueError("thread_id must match the trusted execution context")
            _require_allowed_path(args.output_dir or str(default_writer_output_dir()), context)
            path = init_writer_artifact(
                context.thread_id,
                args.output_dir,
                args.force_clear,
                tenant_id=context.tenant_id,
                user_id=context.user_id,
            )
            payload = load_writer_artifact(path)
            return ToolResult(data=WriterArtifactStoreOutput(path=path, payload=payload))
        if args.action == "load":
            path = str(Path(args.path or "").expanduser().resolve())
            _require_allowed_path(path, context)
            return ToolResult(data=WriterArtifactStoreOutput(path=path, payload=load_writer_artifact(path)))

        path = str(Path(args.path or "").expanduser().resolve())
        _require_allowed_path(path, context)
        save_writer_artifact(path, args.payload or {})
        return ToolResult(data=WriterArtifactStoreOutput(path=path, payload=args.payload or {}))

    def format_result(
        self,
        args: WriterArtifactStoreInput,
        result: ToolResult[WriterArtifactStoreOutput, ToolExecutionContext],
        context: ToolExecutionContext,
    ) -> str:
        """内部工具文本输出只呈现路径和 payload 规模。"""
        _ = args
        _ = context
        return f"path={result.data.path}\npayload_keys={len(result.data.payload)}"


def default_writer_output_dir() -> Path:
    """Return a runtime-owned writer output directory, never the source tree."""
    configured = os.getenv("CRYPTO_AGENT_WRITER_OUTPUT_ROOT")
    return Path(configured).expanduser().resolve() if configured else (Path.cwd() / "output" / "writer").resolve()


def init_writer_artifact(
    thread_id: str,
    output_dir: str | None = None,
    force_clear: bool = False,
    *,
    tenant_id: str,
    user_id: str,
) -> str:
    """为 thread_id 初始化 writer 中间产物 JSON 文件。"""
    base_dir = Path(output_dir).expanduser().resolve() if output_dir else default_writer_output_dir()
    base_dir.mkdir(parents=True, exist_ok=True)
    safe_thread_id = physical_session_key("writer", tenant_id, user_id, thread_id)
    path = base_dir / f"data_{safe_thread_id}.json"
    if force_clear or not path.exists():
        save_writer_artifact(str(path), {})
    return str(path)


def load_writer_artifact(path: str) -> dict[str, Any]:
    """读取 writer 中间产物 JSON；空文件不存在时返回空 dict。"""
    target = Path(path).expanduser().resolve()
    if not target.exists():
        return {}
    data = json.loads(target.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"writer artifact must contain a JSON object: {target}")
    return data


def save_writer_artifact(path: str, payload: dict[str, Any]) -> None:
    """保存 writer 中间产物 JSON。"""
    target = Path(path).expanduser().resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary_name = tempfile.mkstemp(
        prefix=f".{target.name}.", suffix=".tmp", dir=str(target.parent)
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)
            handle.flush()
            os.fsync(handle.fileno())
        Path(temporary_name).replace(target)
    finally:
        temporary = Path(temporary_name)
        if temporary.exists():
            temporary.unlink()


def _require_allowed_path(path: str, context: ToolExecutionContext) -> None:
    target = Path(path).expanduser().resolve()
    roots = [Path(root).expanduser().resolve() for root in context.allowed_roots]
    if not roots or not any(target == root or target.is_relative_to(root) for root in roots):
        raise ValueError("writer artifact path is outside allowed_roots")


WriterArtifactStoreTool = WriterArtifactStoreToolImpl()
WriterArtifactStoreToolClass = WriterArtifactStoreToolImpl
