from __future__ import annotations

import argparse
import json
import time
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from langchain_core.messages import HumanMessage

from crypto_agent_domain.report.agent import REPORTAgent
from crypto_agent_domain.report.integrations import build_default_report_client_provider
from crypto_agent_domain.report.integrations.clients.report_clients import ChatModelSpec
from crypto_agent_domain.report.orchestration import router as router_module


@dataclass(frozen=True, slots=True)
class RouterCase:
    case_id: str
    text: str
    expected: str
    report_generated: bool = False
    state_patch: dict[str, Any] | None = None


CASES = (
    RouterCase("material_01", "请提取并整理我上传的密评材料", "manage_materials"),
    RouterCase("material_02", "被测单位是海州市大数据管理中心，系统名称是政务服务平台", "manage_materials"),
    RouterCase("material_03", "补充材料：系统采用 SM2 和 SM4 算法，密码产品共 4 台", "manage_materials"),
    RouterCase("material_04", "更新报告基础信息，联系人改为张工", "manage_materials"),
    RouterCase("material_file", "请处理附件", "manage_materials", state_patch={"current_files": [{"id": "file-1", "name": "material.docx"}]}),
    RouterCase("generate_01", "报告生成", "generate_report"),
    RouterCase("generate_02", "确认生成密测报告正文", "generate_report"),
    RouterCase("generate_03", "请开始输出正式报告并渲染为 docx", "generate_report"),
    RouterCase("generate_04", "材料确认无误，继续完成报告", "generate_report", state_patch={"material_revision_id": "rev-1", "key_info": {"系统名称": "测试系统"}}),
    RouterCase("ask_01", "第四章主要写了什么？", "report_interaction", report_generated=True),
    RouterCase("ask_02", "报告里的系统边界是什么？", "report_interaction", report_generated=True),
    RouterCase("ask_03", "解释一下报告中的高风险项", "report_interaction", report_generated=True),
    RouterCase("ask_gate", "报告里的结论是什么？", "report_interaction_blocked"),
    RouterCase("edit_01", "把第三章重新改写，结论不要变", "edit_report", report_generated=True),
    RouterCase("edit_02", "修改报告中的单位名称", "edit_report", report_generated=True),
    RouterCase("edit_03", "优化第四章语言表达", "edit_report", report_generated=True),
    RouterCase("edit_gate", "把报告第三章修改一下", "edit_report_blocked"),
    RouterCase("image_01", "分析这张截图中的网络拓扑", "image"),
    RouterCase("image_02", "从上传文档中提取所有图片", "image"),
    RouterCase("image_03", "生成一张密码应用架构示意图", "image"),
    RouterCase("qa_01", "商用密码应用安全性评估的基本要求是什么？", "qa_problem"),
    RouterCase("qa_02", "密评题库第 20 题怎么理解？", "qa_problem"),
    RouterCase("qa_03", "GM/T 0115 对应用和数据安全有什么要求？", "qa_problem"),
    RouterCase("general_01", "把这个文本文件转换为 JSON", "orchestrator"),
    RouterCase("general_02", "帮我读取文件并统计每个章节的字数", "orchestrator"),
)


def _predicted_label(result: Any) -> str:
    if isinstance(result, dict):
        route = (result.get("route_decision") or {}).get("route")
        source = (result.get("route_decision") or {}).get("source")
        if source == "gate_blocked" and route:
            return f"{route}_blocked"
        if route:
            return str(route)
        return "unclassified"
    goto = getattr(result, "goto", None)
    update = getattr(result, "update", {}) or {}
    if goto == "image":
        return "image"
    if goto == "qa_problem":
        return "qa_problem"
    intent = update.get("intent_kind")
    if intent:
        return str(intent)
    route = (update.get("route_decision") or {}).get("route")
    if route:
        return str(route)
    return str(goto or "unclassified")


def evaluate(*, limit: int | None = None, model_name: str | None = None) -> dict[str, object]:
    selected = CASES if limit is None else CASES[:limit]
    if model_name:
        router_module.qwen3_max = build_default_report_client_provider().build_chat_model(
            ChatModelSpec(model=model_name, temperature=0)
        )
    agent = REPORTAgent()
    rows: list[dict[str, object]] = []
    confusion: Counter[str] = Counter()
    latencies: list[float] = []
    for case in selected:
        state: dict[str, Any] = {
            "messages": [HumanMessage(content=case.text)],
            "report_generated": case.report_generated,
        }
        if case.state_patch:
            state.update(case.state_patch)
        started = time.perf_counter()
        try:
            result = agent.router_node(state)
            predicted = _predicted_label(result)
            error = None
        except Exception as exc:  # Benchmark must preserve per-case failures.
            predicted = "error"
            error = f"{type(exc).__name__}: {exc}"
        latency = time.perf_counter() - started
        latencies.append(latency)
        confusion[f"{case.expected}->{predicted}"] += 1
        rows.append({
            "case_id": case.case_id,
            "expected": case.expected,
            "predicted": predicted,
            "correct": predicted == case.expected,
            "latency_seconds": latency,
            "error": error,
        })
    correct = sum(bool(row["correct"]) for row in rows)
    return {
        "dataset": "curated/report-router-v1",
        "model": model_name or "production_default",
        "case_count": len(rows),
        "accuracy": correct / len(rows) if rows else 0.0,
        "correct_count": correct,
        "error_count": sum(row["predicted"] == "error" for row in rows),
        "average_latency_seconds": sum(latencies) / len(latencies) if latencies else 0.0,
        "confusion": dict(sorted(confusion.items())),
        "cases": rows,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Live report-agent router benchmark")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--model", help="Override the production router model for comparison")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = evaluate(limit=args.limit, model_name=args.model)
    rendered = json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
