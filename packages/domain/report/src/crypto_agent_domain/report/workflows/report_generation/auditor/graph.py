# crypto_agent/agents/report_agent/sub_agents/auditor/graph.py

from types import SimpleNamespace
from langgraph.graph import StateGraph, END
from langchain_core.messages import AIMessage
from ....state import ReportState
from . import tools
import os
from langchain_core.callbacks.manager import adispatch_custom_event
from langchain_core.runnables import RunnableConfig


minio_config = {
        "endpoint": "play.min.io",      # MinIO 服务地址 (不带 http/https)
        "access_key": "minioadmin",     # 账号
        "secret_key": "minioadmin",     # 密码
        "bucket_name": "test-bucket",   # 你的存储桶名称
        "secure": True                  # 如果是 https 则为 True，http 为 False
    }


async def node_audit(state: ReportState, config: RunnableConfig) -> dict:
    """
    审核节点：调用工具检查生成的报告，并生成最终反馈
    """
    print("\n[Agent 5: Auditor] 开始质检...")
    
    draft_path = state.get("report_draft_path")
    file_name = draft_path and os.path.basename(draft_path)
    key_info = state.get("key_info", {})
    
    # 如果没有生成路径，直接报错
    if not draft_path:
        return {
            "messages": [AIMessage(content="❌ 审核失败：未找到生成的报告路径。")]
        }

    # --- 执行检查工具 ---
    integrity_res = tools.integrity_check(draft_path)
    consistency_res = tools.consistency_check(draft_path, key_info)
    
    # --- 构造最终消息 ---
    # 提取文件名用于显示
    file_name = os.path.basename(draft_path)
    # 假设 web 路径映射 (需与 renderer 保持一致或从 state 获取)
    API_BASE_URL = os.getenv("PROXY_BASE_URL", "http://localhost:8080")
    web_url = f"{API_BASE_URL}/static/{file_name}"

    msg_lines = []
    audit_passed = integrity_res["passed"] and consistency_res["passed"]

    if audit_passed:
        msg_lines.append(f"🎉 **报告生成与审核通过**")
        msg_lines.append(f"✅ **完整性检查**: 通过 (无未渲染标签)")
        msg_lines.append(f"✅ **一致性检查**: 通过 (关键信息匹配)")
    else:
        msg_lines.append(f"⚠️ **报告生成完毕，但存在质量风险**")
        
        # 输出完整性问题
        if not integrity_res["passed"]:
            msg_lines.append(f"❌ **完整性问题**:")
            for issue in integrity_res["issues"]:
                msg_lines.append(f"  - {issue}")
        else:
            msg_lines.append(f"✅ **完整性检查**: 通过")

        # 输出一致性问题
        if not consistency_res["passed"]:
            msg_lines.append(f"❌ **一致性问题**:")
            for issue in consistency_res["issues"]:
                msg_lines.append(f"  - {issue}")
        else:
            msg_lines.append(f"✅ **一致性检查**: 通过")

    msg_lines.append(f"\n📥 [点击下载最终报告]({web_url})")
    
    final_message = "\n".join(msg_lines)

    # 此时 draft 实际上就是 final (除非你有专门的重命名/归档逻辑)
    # 如果通过审核，可以考虑复制一份到 final 目录，这里简化处理直接使用
    await adispatch_custom_event(
        "content::custom", # 事件名称
        {"chunk": SimpleNamespace(content=final_message)}, # 数据
        config=config # 必须传入 config
    )
    return {
        "final_report_path": draft_path,
    }

# --- 构建图 ---
workflow = StateGraph(ReportState)
workflow.add_node("auditing", node_audit)
workflow.set_entry_point("auditing")
workflow.add_edge("auditing", END)

agent = workflow.compile()