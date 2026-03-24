import asyncio
import json
import os
from types import SimpleNamespace
from typing import Any, Dict, List, Tuple

from langchain_core.callbacks.manager import adispatch_custom_event
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.runnables import RunnableConfig
from langchain_openai import ChatOpenAI
from langgraph.graph import END, StateGraph

from packages.domain.report.src.crypto_agent_domain.report.state import ReportState

from ..planner import tools as planner_tools
from ..planner.config.schema import get_schema
from . import tools as writer_tools
from .prompts import prompt as prompt_lib

llm = ChatOpenAI(
    model="qwen-max",
    temperature=0.1,
    api_key=os.getenv("QWEN_API_KEY"),
    base_url=os.getenv("QWEN_BASE_URL"),
)

STRICT_JSON_SUFFIX = (
    "\n\n【重要指令】\n"
    "1. 请直接输出 JSON 字符串，不要包含任何 Markdown 标记（如 ```json）。\n"
    "2. 不要输出任何解释、分析或思考过程。\n"
    "3. 确保 JSON 格式合法。"
)

# 定义关键节点：{ 章节ID : 显示的阶段名称 }
MILESTONE_CONFIG = {
    "appendix_a_8": "附录 A 物理/网络/管理等详情 生成完毕",
    "section_4_2_4_2": "第四章 单元测评 生成完毕",
    "section_5_2": "第五章 整体测评 生成完毕",
    "section_6": "第六章 风险分析 生成完毕",
    "section_7": "第七章 评估结论 生成完毕",
    "section_1_4": "第一章 测评项目概述 生成完毕",
    "section_2_7": "第二章 被测系统情况 生成完毕",
    "section_3_3_2_1": "第三章 测评范围与方法 生成完毕",
    "front_suggestions_4_8": "前置摘要与建议 生成完毕",
}


def _build_plan_index(plan: List[Dict[str, Any]]) -> Dict[str, int]:
    return {chapter["id"]: idx for idx, chapter in enumerate(plan)}


async def _generate_chapter(
    chapter_id: str,
    state: ReportState,
    all_data: Dict[str, Any],
    thread_id: str,
    dependency_context_cache: Dict[Tuple[str, ...], str],
    semaphore: asyncio.Semaphore,
) -> Tuple[str, Dict[str, Any]]:
    async with semaphore:
        schema = get_schema(chapter_id)
        print(f"--> [Writer] 正在生成: {chapter_id}")
        # =======================================================
        # 1. 跳过 LLM 的章节
        # =======================================================
        if chapter_id == "section_5_2":
            print("正在自动计算 5.2 汇总表...")
            try:
                return chapter_id, writer_tools.calculate_5_2_summary(all_data)
            except Exception as exc:
                print(f"    [Error] 5.2 计算失败：{exc}")
                return chapter_id, {}
        if chapter_id == "section_3_1_3":
            print("正在自动计算 3.1.3 不适用指标...")
            try:
                return chapter_id, writer_tools.calculate_chapter_3_data(all_data)
            except Exception as exc:
                print(f"    [Error] 3.1.3 计算失败：{exc}")
                return chapter_id, {}
        if chapter_id == "section_7":
            state_info = planner_tools.slice_key_info(state, chapter_id)
            return chapter_id, writer_tools.calculate_7_summary(all_data, state_info)
            
        if chapter_id == "front_overall_3_1":
            state_info = planner_tools.slice_key_info(state, chapter_id)
            return chapter_id, writer_tools.calculate_front_overall_3_1(all_data, state_info)
            
        if chapter_id == "front_overall_3_10":
            state_info = planner_tools.slice_key_info(state, chapter_id)
            return chapter_id, writer_tools.calculate_front_overall_3_10(all_data, state_info)

        # =======================================================
        # 2. 条件调用LLM，某层面无风险，直接不调用 LLM
        # =======================================================
        if chapter_id.startswith("front_suggestions_4_"):
            if not writer_tools.check_layer_has_risk(chapter_id, all_data):
                layer_idx = chapter_id.split("_")[-1]
                print(f"    [Info] {chapter_id} 无风险项，自动跳过 LLM 生成。")
                return chapter_id, {
                    f"var_0_context_4_{layer_idx}": {
                        "v1": "测评结果未发现明显安全问题。",
                        "v2": "满足密码应用安全要求，建议维持当前安全保护措施。"
                    }
                }
        if not schema.prompts:
            return chapter_id, {}

        sliced_info = planner_tools.slice_key_info(state, chapter_id)
        context = f"【基本信息】\n{json.dumps(sliced_info, ensure_ascii=False)}\n"

        if chapter_id == "section_6":
            # 为第六章
            context += writer_tools.extract_weaknesses_for_section_6(all_data)
        elif chapter_id.startswith("front_suggestions_4_") :
            # 总体评价、改进建议
            context += writer_tools.build_context_for_layer(chapter_id, all_data)
        elif schema.dep_chapters:
            dep_msg = writer_tools.format_dependency_context(all_data, schema.dep_chapters, cache=dependency_context_cache)
            if not dep_msg: print(f"    [Warn] {chapter_id} 缺少依赖数据，生成可能受影响")
            context += dep_msg

        if getattr(schema, "dep_pictures", None):
            pic_context = writer_tools.build_pictures_context(thread_id, schema.dep_pictures)
            if pic_context:
                context += "\n【图片证据说明】\n" + pic_context + "\n"

        chap_result: Dict[str, Any] = {}
        try:
            for prompt_name in schema.prompts:
                prompt_tpl = getattr(prompt_lib, prompt_name, None)
                if not prompt_tpl:
                    continue

                strict_instruction = prompt_tpl + STRICT_JSON_SUFFIX
                response = await llm.ainvoke(
                    [
                        SystemMessage(content=strict_instruction),
                        HumanMessage(content=context),
                    ],
                    config={"callbacks": []},
                )
                print("==================生成的内容")
                print(response.content)

                data = writer_tools.parse_llm_json(response.content)
                if chapter_id.startswith("appendix_a_"):
                    data = writer_tools.normalize_appendix_scores(
                        chapter_id=chapter_id,
                        chapter_payload=data,
                        generated_data=all_data,
                    )
                elif chapter_id == "section_6":
                    data = writer_tools.post_process_section_6(data)
                elif chapter_id.startswith("front_overall_3_"):
                    # 前置评价：强制同步 5.2 计分
                    data = writer_tools.post_process_overall_layer(chapter_id, data, all_data)

                if data:
                    chap_result.update(data)
        except Exception as exc:
            print(f"    [Error] 生成异常: {exc}")

        return chapter_id, chap_result


# --- 节点 1: 初始化节点 (只执行一次) ---
async def node_init_writer(state: ReportState, config: RunnableConfig) -> dict:
    thread_id = config.get("configurable", {}).get("thread_id", "default_user")
    plan = state.get("report_plan", [])
    max_concurrency = writer_tools.get_writer_max_concurrency()
    batches = writer_tools.build_execution_batches(plan)
    data_path = writer_tools.generate_unique_data_path(thread_id, force_clear=True)

    print(f"\n[Agent 3: Writer] 初始化... 批次数={len(batches)} 并发度={max_concurrency}")

    await adispatch_custom_event(
        "content::custom",
        {
            "chunk": SimpleNamespace(
                content="【当前阶段】初始化写作模块\n  初始化完成，准备开始生成报告内容。\n"
            )
        },
        config=config,
    )
    return {
        "generated_data_path": data_path,
        "writer_chapter_index": 0,
        "writer_batch_index": 0,
        "writer_batches": batches,
    }


# --- 节点 2: 生成一个批次 (循环执行) ---
async def node_write_batch(state: ReportState, config: RunnableConfig) -> dict:
    writer_batch_index = state.get("writer_batch_index", 0)
    writer_batches = state.get("writer_batches", [])
    plan = state.get("report_plan", [])
    data_path = state.get("generated_data_path")

    if writer_batch_index >= len(writer_batches):
        return {}

    batch = writer_batches[writer_batch_index]
    plan_index = _build_plan_index(plan)
    thread_id = config.get("configurable", {}).get("thread_id", "default_user")
    max_concurrency = writer_tools.get_writer_max_concurrency()
    all_data = writer_tools.load_generated_data(data_path)
    dependency_context_cache: Dict[Tuple[str, ...], str] = {}
    semaphore = asyncio.Semaphore(max_concurrency)

    print(
        f"--> [Writer] 正在生成批次: {writer_batch_index + 1}/{len(writer_batches)} "
        f"章节数={len(batch)} 并发度={max_concurrency}"
    )

    results = await asyncio.gather(
        *[
            _generate_chapter(
                chapter_id=chapter_id,
                state=state,
                all_data=all_data,
                thread_id=thread_id,
                dependency_context_cache=dependency_context_cache,
                semaphore=semaphore,
            )
            for chapter_id in batch
        ]
    )

    has_new_data = False
    for chapter_id, chap_result in results:
        if chap_result:
            all_data[chapter_id] = chap_result
            has_new_data = True
            print(f"==================已经生成章节: {chapter_id}")

    if has_new_data:
        writer_tools.save_generated_data(data_path, all_data)

    for chapter_id in batch:
        milestone_text = MILESTONE_CONFIG.get(chapter_id)
        is_last_chapter = plan_index[chapter_id] == len(plan) - 1
        if not milestone_text and not is_last_chapter:
            continue

        if is_last_chapter and not milestone_text:
            milestone_text = "所有章节内容生成完毕"

        progress_count = plan_index[chapter_id] + 1
        progress_msg = f"\n**进度更新 ({progress_count}/{len(plan)})**      {milestone_text}"
        await adispatch_custom_event(
            "content::custom",
            {"chunk": SimpleNamespace(content=progress_msg)},
            config=config,
        )

    last_completed_index = max((plan_index[chapter_id] for chapter_id in batch), default=-1)
    return {
        "writer_batch_index": writer_batch_index + 1,
        "writer_chapter_index": last_completed_index + 1,
    }


# --- 路由逻辑 ---
def route_check_loop(state: ReportState):
    writer_batch_index = state.get("writer_batch_index", 0)
    writer_batches = state.get("writer_batches", [])

    if writer_batch_index < len(writer_batches):
        return "write_batch"
    return END


# --- 构建图 ---
workflow = StateGraph(ReportState)

workflow.add_node("init_writer", node_init_writer)
workflow.add_node("write_batch", node_write_batch)

workflow.set_entry_point("init_writer")

workflow.add_edge("init_writer", "write_batch")

workflow.add_conditional_edges(
    "write_batch",
    route_check_loop,
    {
        "write_batch": "write_batch",
        END: END,
    },
)

agent = workflow.compile()
