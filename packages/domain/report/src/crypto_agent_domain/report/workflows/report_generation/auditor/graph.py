# crypto_agent/agents/report_agent/sub_agents/auditor/graph.py

import asyncio
import datetime
import os
import time
from types import SimpleNamespace
from pathlib import Path

from langgraph.graph import StateGraph, END
from langchain_core.messages import AIMessage
from langchain_core.callbacks.manager import adispatch_custom_event
from langchain_core.runnables import RunnableConfig

from crypto_agent_infra.storage.oss.minio_store import MinioStore

from . import tools
from ....state import ReportState

s3_store = MinioStore(
    os.environ.get("S3_ENDPOINT"),
    os.environ.get("S3_ACCESS_KEY"),
    os.environ.get("S3_SECRET_KEY"),
    "generated-files",
)
BASE_DIR = Path(__file__).parent.resolve()

async def upload_local_file(file_path: str, user_id: str, chat_id: str):
    # 1. 定义本地文件路径
    local_file_path = file_path
    
    # 2. 定义上传到 MinIO 后的对象名称 (Key)
    object_name = f"reports/{user_id}/{chat_id}/{os.path.basename(local_file_path)}"

    try:
        # 3. 调用 put_file 方法
        # 该方法会自动检测 MIME 类型并上传
        print(f"正在上传 {local_file_path} ...")
        
        # 返回结果格式通常是: s3://bucket_name/object_name
        s3_uri = await asyncio.to_thread(s3_store.put_file, object_name, local_file_path)
        print(f"上传成功！S3 URI: {s3_uri}")

        # 4. (可选) 如果你需要立即获取下载链接
        download_url = s3_store.get_presigned_url(object_name, expiry=36000)
        print(f"下载链接 (10小时有效): {download_url}")
        return download_url
    except Exception as e:
        print(f"上传发生错误: {e}")


def cleanup_old_files(directory_path: str):
    target_dir = (BASE_DIR / directory_path).resolve()
    # 确保路径存在且是文件夹
    if not target_dir.exists() or not target_dir.is_dir():
        print("路径不存在或不是文件夹")
        return
    HOURS_THRESHOLD = 10
    SECONDS_THRESHOLD = HOURS_THRESHOLD * 3600

    current_time = time.time()
    
    for file_path in target_dir.iterdir():
        # 只处理文件，跳过子文件夹
        if file_path.is_file():
            creation_time = file_path.stat().st_mtime
            
            # 计算时间差（单位：秒）
            age_in_seconds = current_time - creation_time
            try:
                if age_in_seconds > SECONDS_THRESHOLD:
                    # 执行删除
                    file_path.unlink()
                    print(f"已删除过期文件: {file_path.name}")
            except Exception as e:
                print(f"删除文件 {file_path.name} 失败: {e}")
    return

async def node_audit(state: ReportState, config: RunnableConfig) -> dict:
    """
    审核节点：调用工具检查生成的报告，并生成最终反馈
    """
    print("\n[Agent 5: Auditor] 开始质检...")
    
    draft_path = state.get("report_draft_path")
    key_info = state.get("key_info", {})
    
    # 如果没有生成路径，直接报错
    if not draft_path:
        return {
            "messages": [AIMessage(content="❌ 审核失败：未找到生成的报告路径。")]
        }

    # --- 执行检查工具 ---
    integrity_res = tools.integrity_check(draft_path)
    consistency_res = tools.consistency_check(draft_path, key_info)
    
    chat_id = config.get("configurable", {}).get("thread_id")
    user_id = config.get("configurable", {}).get("user_id")
    web_url = await upload_local_file(draft_path, user_id, chat_id)
    # try:
    #     if os.path.exists(draft_path):
    #         os.remove(draft_path)
    # except Exception as e:
    #     print(f"⚠️ 删除临时文件失败: {e}")

    ##删除过期的文件
    middle_file_fir = ["../writer/output/","../../image/nodes/sessions_data/", "../preprocessor/data/", "../renderer/generated_report/"]
    for fir in middle_file_fir:
        cleanup_old_files(fir)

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

    msg_lines.append(f"\n📥 **点击下方文件下载最终报告**{web_url}")
    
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
