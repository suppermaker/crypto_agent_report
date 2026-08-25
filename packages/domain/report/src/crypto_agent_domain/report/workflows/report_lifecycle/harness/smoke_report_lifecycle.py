from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from docx import Document
from langchain_core.messages import HumanMessage

from crypto_agent_domain.report.workflows.report_lifecycle.agent import orchestrator


def _write_template(path: Path) -> None:
    doc = Document()
    doc.add_paragraph("{{ system_name }} {{ conclusion }}")
    doc.save(path)


async def _run_smoke(args: argparse.Namespace) -> dict[str, Any]:
    try:
        return await _run_smoke_inner(args)
    except Exception as exc:
        return {"status": "failed", "error_class": type(exc).__name__}


async def _run_smoke_inner(args: argparse.Namespace) -> dict[str, Any]:
    input_path = Path(args.input_path).expanduser()
    if not args.skip_external and not input_path.is_file():
        return {"status": "failed", "message": "input_path does not exist"}

    with TemporaryDirectory(prefix="orchestrator_lifecycle_smoke_") as tmp:
        root = Path(tmp)
        lifecycle_root = root / "lifecycle"
        writer_output_dir = root / "writer"
        render_output_dir = root / "render"
        template_path = root / "template.docx"
        _write_template(template_path)

        state = {
            "orchestrator_lifecycle": True,
            "messages": [HumanMessage(content="生成商用密码应用安全性评估报告")],
            "user_text": f"smoke material: {input_path.name}",
            "initial_generated_data": {
                "system_info_table": {
                    "system_name": "orchestrator_lifecycle_smoke",
                    "conclusion": "符合",
                }
            },
            "key_info": {"system_name": "orchestrator_lifecycle_smoke"},
        }
        config = {
            "configurable": {
                "orchestrator_lifecycle": True,
                "intent_kind": "generate_report",
                "thread_id": args.thread_id,
                "user_id": args.user_id,
                "lifecycle_root": str(lifecycle_root),
                "lifecycle_root_roots": [str(root)],
                "chapter_ids": ["system_info_table"],
                "writer_output_dir": str(writer_output_dir),
                "generated_data_roots": [str(writer_output_dir)],
                "template_path": str(template_path),
                "template_roots": [str(root)],
                "render_output_dir": str(render_output_dir),
                "render_output_root": str(root),
                "report_draft_roots": [str(render_output_dir)],
                "final_report_roots": [str(render_output_dir)],
                "report_id": "report_smoke",
                "section_titles": {"system_info_table": "系统信息表"},
            }
        }

        result = await orchestrator.ainvoke(state, config=config)
        return {
            "status": result.get("lifecycle_status", "failed"),
            "active_report_id": result.get("active_report_id"),
            "active_version_id": result.get("active_version_id"),
            "artifact_status": result.get("artifact_status"),
            "section_count": result.get("section_count", 0),
            "evidence_count": result.get("evidence_count", 0),
        }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-path", required=True)
    parser.add_argument("--thread-id", required=True)
    parser.add_argument("--user-id", default="smoke_user")
    parser.add_argument("--skip-external", action="store_true")
    parser.add_argument("--output-json", required=True)
    args = parser.parse_args()

    result = asyncio.run(_run_smoke(args))
    output_path = Path(args.output_json).expanduser()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
