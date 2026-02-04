from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path
from typing import Any, Dict

from langchain_core.messages import AIMessage

from ..core.config import DEFAULT_CONFIG
from .ui_events import emit_status
from ..core.states import ReportState
from .quarto_render import render_docx_with_quarto


def _safe_filename_stem(s: str) -> str:
    s = (s or "").strip() or "report"
    s = re.sub(r"\s+", "_", s)
    s = re.sub(r"[\\/:*\?\"<>|]+", "", s)
    s = "".join(ch for ch in s if ch.isprintable())
    s = re.sub(r"_+", "_", s).strip(" ._-")
    s = s[:120].strip(" ._-")
    return s or "report"


def resolve_report_output_path(state: ReportState) -> Path:
    cfg = {**DEFAULT_CONFIG.__dict__, **(state.config or {})}
    out_dir_raw = str(cfg.get("report_output_dir", "_outputs") or "")
    # 确保输出目录是绝对路径 (默认为当前工作目录下的 _outputs)
    out_dir = Path(out_dir_raw).resolve() if out_dir_raw else Path.cwd()

    # 使用时间戳作为子文件夹名 (YYYYMMDD_HHMMSS)
    run_id = str(getattr(state, "run_id", "") or "").strip()
    timestamp = run_id or datetime.now().strftime("%Y%m%d_%H%M%S")
    run_dir = out_dir / timestamp

    # 使用报告标题作为文件名
    title = getattr(getattr(state, "requirements", None), "title", "") or ""
    stem = _safe_filename_stem(title)
    filename = f"{stem}.docx"

    return run_dir / filename


def render(state: ReportState) -> Dict[str, Any]:
    """渲染报告为 docx 并返回包含最终消息的状态更新。

    CompiledSubAgent 要求返回的状态必须包含 'messages' 键，
    用于将结果传递回主代理。
    """
    out = resolve_report_output_path(state)
    out.parent.mkdir(parents=True, exist_ok=True)

    render_docx_with_quarto(state=state, output_path=out)

    # 构建返回给主代理的最终消息
    title = getattr(getattr(state, "requirements", None), "title", "") or "未命名报告"

    cfg = {**DEFAULT_CONFIG.__dict__, **(state.config or {})}
    upload_to_oss = bool(cfg.get("report_upload_to_oss", True))

    url = str(getattr(state, "final_docx_path", "") or "").strip()
    if upload_to_oss and url:
        final_content = (
            "报告已生成完成。\n\n"
            f"**标题**: {title}\n"
            f"**下载链接**: {url}\n"
            f"[下载报告]({url})\n\n"
        )
    else:
        final_content = (
            f"报告已生成完成。\n\n**标题**: {title}\n**输出路径**: {out}\n\n"
        )

    # 通过 emit_status 实时推送到前端 (OpenWebUI)
    emit_status(final_content)

    final_message = AIMessage(content=final_content)

    return {
        "final_docx_path": str(getattr(state, "final_docx_path", "") or str(out)),
        "phase": "done",
        "messages": [final_message],
    }
