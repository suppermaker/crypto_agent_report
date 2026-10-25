import os
from types import SimpleNamespace

from langchain_core.messages import HumanMessage

# Test import sentinel for image workflow config; not a real service credential.
os.environ.setdefault("DASHSCOPE_API_KEY", "test")

from crypto_agent_domain.report import agent as report_agent_module
from crypto_agent_domain.report.orchestration import router as router_module


class _RouterModel:
    def __init__(self, selected_tool_name: str | None, args: dict | str | None = None) -> None:
        self.selected_tool_name = selected_tool_name
        if isinstance(args, str):
            self.args = {"route": args, "reason": f"route={args}"}
        else:
            self.args = args or {}
        self.bound_tool_names: list[str] = []
        self.tool_choice: str | None = None
        self.invocation_messages: list[object] = []

    def bind_tools(self, tools: list[object], tool_choice: str | None = None) -> "_RouterModel":
        self.bound_tool_names = [tool.name for tool in tools]
        self.tool_choice = tool_choice
        return self

    def invoke(self, messages: list[object]) -> SimpleNamespace:
        self.invocation_messages = list(messages)
        if self.selected_tool_name is None:
            return SimpleNamespace(tool_calls=[], content="router natural language should not be used")
        return SimpleNamespace(
            tool_calls=[
                {
                    "name": self.selected_tool_name,
                    "args": self.args,
                    "id": "call_router",
                    "type": "tool_call",
                }
            ]
        )


def test_report_agent_graph_exposes_only_three_workflow_nodes() -> None:
    graph = report_agent_module.REPORTAgent().build_graph()

    assert set(graph.get_graph().nodes) == {
        "__start__",
        "router",
        "image",
        "orchestrator",
        "qa_problem",
        "__end__",
    }


def test_report_lifecycle_routes_to_lifecycle_orchestrator(monkeypatch) -> None:
    model = _RouterModel("route_to_generate_report")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    command = report_agent_module.REPORTAgent().router_node(
        {"messages": [HumanMessage(content="请根据这些材料生成密评报告")]}
    )

    assert command.goto == "orchestrator"
    assert command.update["orchestrator_lifecycle"] is True
    assert command.update["intent_kind"] == "generate_report"
    assert not hasattr(report_agent_module, "route_to_report_agent")
    assert model.tool_choice == "required"


def test_confirm_report_body_generation_routes_by_router_llm(monkeypatch) -> None:
    model = _RouterModel("route_to_generate_report")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    command = report_agent_module.REPORTAgent().router_node(
        {"messages": [HumanMessage(content="确认生成密测报告正文")]}
    )

    assert command.goto == "orchestrator"
    assert command.update["orchestrator_lifecycle"] is True
    assert command.update["intent_kind"] == "generate_report"
    assert "route_to_generate_report" in model.bound_tool_names
    assert model.tool_choice == "required"


def test_generate_report_with_template_path_routes_by_router_llm(monkeypatch) -> None:
    model = _RouterModel("route_to_generate_report")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    command = report_agent_module.REPORTAgent().router_node(
        {
            "messages": [
                HumanMessage(
                    content=(
                        "生成报告，模板为"
                        "packages/domain/report/src/crypto_agent_domain/report/workflows/"
                        "tools/report_tools/report_rendering/templates/report_template_v3.docx"
                    )
                )
            ]
        }
    )

    assert command.goto == "orchestrator"
    assert command.update["orchestrator_lifecycle"] is True
    assert command.update["intent_kind"] == "generate_report"
    assert "route_to_generate_report" in model.bound_tool_names


def test_simple_report_lifecycle_routes_by_router_llm(monkeypatch) -> None:
    model = _RouterModel("route_to_generate_report")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    command = report_agent_module.REPORTAgent().router_node(
        {"messages": [HumanMessage(content="报告生成")]}
    )

    assert command.goto == "orchestrator"
    assert command.update["orchestrator_lifecycle"] is True
    assert command.update["intent_kind"] == "generate_report"
    assert "route_to_generate_report" in model.bound_tool_names


def test_no_tool_call_does_not_use_keyword_fallback(monkeypatch) -> None:
    model = _RouterModel(None)
    monkeypatch.setattr(router_module, "qwen3_max", model)

    command = report_agent_module.REPORTAgent().router_node(
        {"messages": [HumanMessage(content="生成报告")]}
    )

    assert "没有获得明确的路由结果" in command["messages"][0].content
    assert command["route_decision"]["route"] == "orchestrator"
    assert command["orchestrator_lifecycle"] is False
    assert command["intent_kind"] == ""
    assert command["lifecycle_status"] == ""
    assert model.tool_choice == "required"


def test_report_material_input_routes_to_material_collection_by_router_llm(monkeypatch) -> None:
    model = _RouterModel("route_to_manage_materials")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    command = report_agent_module.REPORTAgent().router_node(
        {"messages": [HumanMessage(content="密测报告生成\n一、测评基本信息\n被测单位模块的单位名称：被测单位A；")]}
    )

    assert command.goto == "orchestrator"
    assert command.update["orchestrator_lifecycle"] is True
    assert command.update["intent_kind"] == "manage_materials"
    assert command.update["user_text"] == "密测报告生成\n一、测评基本信息\n被测单位模块的单位名称：被测单位A；"
    assert "route_to_generate_report" in model.bound_tool_names


def test_report_material_with_generation_process_text_still_collects_first(monkeypatch) -> None:
    model = _RouterModel("route_to_manage_materials")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    command = report_agent_module.REPORTAgent().router_node(
        {
            "messages": [
                HumanMessage(
                    content=(
                        "密测报告生成\n"
                        "一、测评基本信息\n"
                        "被测单位模块的单位名称：被测单位A；"
                        "被测信息系统名称：XX政务信息管理系统；"
                        "先提取信息，进入数据收集系统，确定无误后开始生成报告，"
                        "生成成功后渲染到模板packages/domain/report/src/crypto_agent_domain/"
                        "report/workflows/tools/report_tools/report_rendering/templates/report_template_v3.docx"
                    )
                )
            ]
        }
    )

    assert command.goto == "orchestrator"
    assert command.update["orchestrator_lifecycle"] is True
    assert command.update["intent_kind"] == "manage_materials"
    assert command.update["user_text"] == (
        "密测报告生成\n"
        "一、测评基本信息\n"
        "被测单位模块的单位名称：被测单位A；"
        "被测信息系统名称：XX政务信息管理系统；"
        "先提取信息，进入数据收集系统，确定无误后开始生成报告，"
        "生成成功后渲染到模板packages/domain/report/src/crypto_agent_domain/"
        "report/workflows/tools/report_tools/report_rendering/templates/report_template_v3.docx"
    )
    assert "route_to_generate_report" in model.bound_tool_names
    system_prompt = model.invocation_messages[0].content
    assert "只要当前消息包含真实报告材料或用户要求提取/整理上传材料" in system_prompt
    assert "被测单位A" in system_prompt


def test_router_prompt_reads_openai_style_dict_messages(monkeypatch) -> None:
    model = _RouterModel("route_to_manage_materials")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    command = report_agent_module.REPORTAgent().router_node(
        {"messages": [{"role": "user", "content": "密测报告生成\n一、测评基本信息\n被测单位模块的单位名称：被测单位A；"}]}
    )

    assert command.goto == "orchestrator"
    assert command.update["orchestrator_lifecycle"] is True
    assert command.update["intent_kind"] == "manage_materials"
    assert command.update["user_text"] == "密测报告生成\n一、测评基本信息\n被测单位模块的单位名称：被测单位A；"
    assert "被测单位A" in model.invocation_messages[0].content


def test_material_management_routes_to_orchestrator(monkeypatch) -> None:
    model = _RouterModel("route_to_manage_materials")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    command = report_agent_module.REPORTAgent().router_node(
        {"messages": [HumanMessage(content="提取上传文档信息并整理报告材料")]}
    )

    assert command.goto == "orchestrator"
    assert command.update["orchestrator_lifecycle"] is True
    assert command.update["intent_kind"] == "manage_materials"
    assert command.update["user_text"] == "提取上传文档信息并整理报告材料"


def test_report_edit_before_generation_does_not_route_to_orchestrator(monkeypatch) -> None:
    model = _RouterModel("route_to_edit_report")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    result = report_agent_module.REPORTAgent().router_node(
        {"messages": [HumanMessage(content="把已生成报告的第三章重新改写")]}
    )

    assert result["report_generated"] is False
    assert "不能修改报告" in result["messages"][0].content
    assert result["route_decision"]["route"] == "edit_report"
    assert result["route_decision"]["source"] == "gate_blocked"
    assert model.invocation_messages


def test_report_edit_after_generation_routes_to_edit_lifecycle(monkeypatch) -> None:
    model = _RouterModel("route_to_edit_report")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    command = report_agent_module.REPORTAgent().router_node(
        {
            "messages": [HumanMessage(content="把已生成报告的第三章重新改写")],
            "report_generated": True,
        }
    )

    assert command.goto == "orchestrator"
    assert command.update["orchestrator_lifecycle"] is True
    assert command.update["intent_kind"] == "edit_report"
    assert command.update["user_text"] == "把已生成报告的第三章重新改写"
    assert command.update["route_decision"]["route"] == "edit_report"
    assert model.invocation_messages


def test_report_edit_request_uses_structured_classifier(monkeypatch) -> None:
    model = _RouterModel("route_to_edit_report")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    command = report_agent_module.REPORTAgent().router_node(
        {
            "messages": [HumanMessage(content="重写第四章单元测评，要求不改变原有测评结论，只优化结构和语言表达。")],
            "report_generated": True,
        }
    )

    assert command.goto == "orchestrator"
    assert command.update["orchestrator_lifecycle"] is True
    assert command.update["intent_kind"] == "edit_report"
    assert command.update["user_text"] == "重写第四章单元测评，要求不改变原有测评结论，只优化结构和语言表达。"
    assert command.update["route_decision"]["route"] == "edit_report"
    assert model.invocation_messages


def test_report_question_uses_report_interaction_classifier(monkeypatch) -> None:
    model = _RouterModel("route_to_report_interaction")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    command = report_agent_module.REPORTAgent().router_node(
        {
            "messages": [HumanMessage(content="第四章主要写了什么？")],
            "report_generated": True,
        }
    )

    assert command.goto == "orchestrator"
    assert command.update["route_decision"]["route"] == "report_interaction"


def test_no_tool_call_for_ambiguous_report_request_returns_clear_message(monkeypatch) -> None:
    model = _RouterModel(None)
    monkeypatch.setattr(router_module, "qwen3_max", model)

    result = report_agent_module.REPORTAgent().router_node(
        {"messages": [HumanMessage(content="弄一下报告")], "report_generated": True}
    )

    assert "没有获得明确的路由结果" in result["messages"][0].content
    assert result["route_decision"]["route"] == "orchestrator"


def test_report_edit_tool_description_excludes_interaction_tool() -> None:
    edit_description = router_module.route_to_edit_report.description
    interaction_description = router_module.route_to_report_interaction.description

    assert "修改" in edit_description
    assert "重写" in edit_description
    assert "严禁用于修改" in interaction_description


def test_report_edit_after_generation_by_active_version_routes_to_edit_lifecycle(monkeypatch) -> None:
    model = _RouterModel("route_to_edit_report")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    command = report_agent_module.REPORTAgent().router_node(
        {
            "messages": [HumanMessage(content="把系统名称改为系统B")],
            "active_version_id": "version-a",
        }
    )

    assert command.goto == "orchestrator"
    assert command.update["orchestrator_lifecycle"] is True
    assert command.update["intent_kind"] == "edit_report"
    assert command.update["user_text"] == "把系统名称改为系统B"


def test_report_question_before_generation_does_not_route_to_orchestrator(monkeypatch) -> None:
    model = _RouterModel("route_to_report_interaction")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    result = report_agent_module.REPORTAgent().router_node(
        {"messages": [HumanMessage(content="这份报告里系统边界是什么")]}
    )

    assert result["report_generated"] is False
    assert "还没有生成报告" in result["messages"][0].content
    assert "route_to_generate_report" in model.bound_tool_names


def test_report_question_after_generation_routes_to_orchestrator(monkeypatch) -> None:
    model = _RouterModel("route_to_report_interaction")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    command = report_agent_module.REPORTAgent().router_node(
        {
            "messages": [HumanMessage(content="这份报告里系统边界是什么")],
            "report_generated": True,
        }
    )

    assert command.goto == "orchestrator"
    assert command.update["route_decision"]["route"] == "report_interaction"
    assert "route_to_generate_report" in model.bound_tool_names
    assert "route_to_ask_report" not in model.bound_tool_names
    assert not hasattr(report_agent_module, "route_to_ask_report")
    assert "route_to_generate_report" in model.bound_tool_names


def test_general_tool_use_routes_to_context_orchestrator(monkeypatch) -> None:
    model = _RouterModel("route_to_orchestrator")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    command = report_agent_module.REPORTAgent().router_node(
        {"messages": [HumanMessage(content="读取本地文件并总结")]}
    )

    assert command.goto == "orchestrator"
    assert command.update["route_decision"]["route"] == "orchestrator"


def test_qa_problem_routes_to_qa_problem(monkeypatch) -> None:
    model = _RouterModel("route_to_qa_problem")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    command = report_agent_module.REPORTAgent().router_node(
        {"messages": [HumanMessage(content="Q12345 这道密评题怎么选")]}
    )

    assert command.goto == "qa_problem"


def test_image_request_routes_to_image(monkeypatch) -> None:
    model = _RouterModel("route_to_image")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    command = report_agent_module.REPORTAgent().router_node(
        {"messages": [HumanMessage(content="分析这张拓扑图里的设备")]}
    )

    assert command.goto == "image"
    assert model.tool_choice == "required"


def test_multimodal_image_url_bypasses_router_llm(monkeypatch) -> None:
    model = _RouterModel("route_to_orchestrator")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    command = report_agent_module.REPORTAgent().router_node(
        {
            "messages": [
                HumanMessage(
                    content=[
                        {"type": "text", "text": "解析图片"},
                        {"type": "image_url", "image_url": {"url": "data:image/png;base64,AAAA"}},
                    ]
                )
            ]
        }
    )

    assert command.goto == "image"
    assert model.tool_choice is None
    assert model.invocation_messages == []


def test_multimodal_file_routes_to_materials_before_generation(monkeypatch) -> None:
    model = _RouterModel("route_to_generate_report")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    command = report_agent_module.REPORTAgent().router_node(
        {
            "messages": [
                HumanMessage(
                    content=[
                        {"type": "text", "text": "生成报告"},
                        {"type": "file", "id": "file-a", "name": "a.docx"},
                    ]
                )
            ]
        }
    )

    assert command.goto == "orchestrator"
    assert command.update["orchestrator_lifecycle"] is True
    assert command.update["intent_kind"] == "manage_materials"
    assert command.update["user_text"] == "生成报告"
    assert model.invocation_messages == []


def test_multimodal_image_field_bypasses_router_llm(monkeypatch) -> None:
    model = _RouterModel("route_to_orchestrator")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    command = report_agent_module.REPORTAgent().router_node(
        {
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "解析图片"},
                        {"image": "data:image/png;base64,BBBB"},
                    ],
                }
            ]
        }
    )

    assert command.goto == "image"
    assert model.tool_choice is None
    assert model.invocation_messages == []


def test_text_only_image_request_still_uses_router_llm(monkeypatch) -> None:
    model = _RouterModel("route_to_image")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    command = report_agent_module.REPORTAgent().router_node(
        {"messages": [HumanMessage(content="分析这张拓扑图里的设备")]}
    )

    assert command.goto == "image"
    assert model.tool_choice == "required"
    assert model.invocation_messages


def test_finish_task_is_not_bound_to_router(monkeypatch) -> None:
    model = _RouterModel("route_to_orchestrator")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    command = report_agent_module.REPORTAgent().router_node(
        {"messages": [HumanMessage(content="任务结束")]}
    )

    assert command.goto == "orchestrator"
    assert "finish_task" not in model.bound_tool_names


def test_state_current_files_routes_generation_to_materials(monkeypatch) -> None:
    model = _RouterModel("route_to_generate_report")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    command = report_agent_module.REPORTAgent().router_node(
        {
            "messages": [HumanMessage(content="生成报告")],
            "current_files": [{"id": "file-a", "filename": "a.docx"}],
        }
    )

    assert command.goto == "orchestrator"
    assert command.update["orchestrator_lifecycle"] is True
    assert command.update["intent_kind"] == "manage_materials"
    assert command.update["user_text"] == "生成报告"
    assert model.invocation_messages == []


def test_completed_material_snapshot_does_not_treat_checkpoint_files_as_new_upload(monkeypatch) -> None:
    model = _RouterModel("route_to_generate_report")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    command = report_agent_module.REPORTAgent().router_node(
        {
            "messages": [HumanMessage(content="确认生成密测报告正文")],
            "current_files": [{"id": "file-a", "filename": "a.docx"}],
            "core_info": {"bSystemName": "系统A"},
        }
    )

    assert command.goto == "orchestrator"
    assert command.update["intent_kind"] == "generate_report"
    assert model.invocation_messages


def test_new_route_clears_stale_lifecycle_control_state(monkeypatch) -> None:
    model = _RouterModel("route_to_orchestrator")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    command = report_agent_module.REPORTAgent().router_node(
        {
            "messages": [HumanMessage(content="读取本地说明文件")],
            "orchestrator_lifecycle": True,
            "intent_kind": "generate_report",
            "lifecycle_status": "failed",
        }
    )

    assert command.update["orchestrator_lifecycle"] is False
    assert command.update["intent_kind"] == ""
    assert command.update["lifecycle_status"] == ""


def test_message_top_level_files_routes_generation_to_materials(monkeypatch) -> None:
    model = _RouterModel("route_to_generate_report")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    command = report_agent_module.REPORTAgent().router_node(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "生成报告",
                    "files": [{"id": "file-a", "name": "a.docx"}],
                }
            ]
        }
    )

    assert command.goto == "orchestrator"
    assert command.update["orchestrator_lifecycle"] is True
    assert command.update["intent_kind"] == "manage_materials"
    assert command.update["user_text"] == "生成报告"
    assert model.invocation_messages == []


def test_human_message_additional_kwargs_files_route_to_materials(monkeypatch) -> None:
    model = _RouterModel("route_to_generate_report")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    command = report_agent_module.REPORTAgent().router_node(
        {
            "messages": [
                HumanMessage(
                    content="",
                    additional_kwargs={"files": [{"id": "file-a", "name": "1、密测过程信息.docx"}]},
                )
            ]
        }
    )

    assert command.goto == "orchestrator"
    assert command.update["orchestrator_lifecycle"] is True
    assert command.update["intent_kind"] == "manage_materials"
    assert model.invocation_messages == []


def test_top_level_uploaded_files_route_to_materials(monkeypatch) -> None:
    model = _RouterModel("route_to_generate_report")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    command = report_agent_module.REPORTAgent().router_node(
        {
            "messages": [HumanMessage(content="")],
            "uploaded_files": [{"id": "file-a", "name": "1、密测过程信息.docx"}],
        }
    )

    assert command.goto == "orchestrator"
    assert command.update["orchestrator_lifecycle"] is True
    assert command.update["intent_kind"] == "manage_materials"
    assert model.invocation_messages == []


def test_current_system_openwebui_file_block_routes_to_materials(monkeypatch) -> None:
    model = _RouterModel("route_to_generate_report")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    command = report_agent_module.REPORTAgent().router_node(
        {
            "messages": [
                HumanMessage(content=""),
                {"role": "system", "content": '<openwebui_files>{"files":[{"id":"file-a","name":"a.docx"}]}</openwebui_files>'},
            ]
        }
    )

    assert command.goto == "orchestrator"
    assert command.update["orchestrator_lifecycle"] is True
    assert command.update["intent_kind"] == "manage_materials"
    assert model.invocation_messages == []


def test_prior_system_openwebui_file_block_does_not_force_material_route(monkeypatch) -> None:
    model = _RouterModel("route_to_generate_report")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    command = report_agent_module.REPORTAgent().router_node(
        {
            "messages": [
                {"role": "system", "content": '<openwebui_files>{"files":[{"id":"file-a","name":"a.docx"}]}</openwebui_files>'},
                HumanMessage(content="生成报告"),
            ]
        }
    )

    assert command.goto == "orchestrator"
    assert command.update["orchestrator_lifecycle"] is True
    assert command.update["intent_kind"] == "generate_report"
    assert model.invocation_messages


def test_prior_openwebui_file_block_does_not_force_material_route(monkeypatch) -> None:
    model = _RouterModel("route_to_edit_report")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    command = report_agent_module.REPORTAgent().router_node(
        {
            "messages": [
                {"role": "user", "content": '<openwebui_files>{"files":[{"id":"file-a","name":"a.docx"}]}</openwebui_files>'},
                HumanMessage(content="重写第四章单元测评，要求不改变原有测评结论，只优化结构和语言表达。"),
            ],
            "report_generated": True,
        }
    )

    assert command.goto == "orchestrator"
    assert command.update["orchestrator_lifecycle"] is True
    assert command.update["intent_kind"] == "edit_report"
    assert command.update["user_text"] == "重写第四章单元测评，要求不改变原有测评结论，只优化结构和语言表达。"


def test_prior_reference_source_does_not_force_material_route(monkeypatch) -> None:
    model = _RouterModel("route_to_manage_materials")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    command = report_agent_module.REPORTAgent().router_node(
        {
            "messages": [
                HumanMessage(content="检索到 1 个引用来源\n根据已提供的附件内容《1、密测过程信息.docx》，系统部署环境为..."),
                HumanMessage(content="提取所有信息"),
            ]
        }
    )

    assert command.goto == "orchestrator"
    assert command.update["orchestrator_lifecycle"] is True
    assert command.update["intent_kind"] == "manage_materials"
    assert command.update["user_text"] == "提取所有信息"
    assert model.invocation_messages


def test_completed_material_snapshot_allows_generation_with_prior_sources(monkeypatch) -> None:
    model = _RouterModel("route_to_generate_report")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    command = report_agent_module.REPORTAgent().router_node(
        {
            "messages": [
                HumanMessage(content="检索到 1 个引用来源\n根据已提供的附件内容《1、密测过程信息.docx》，系统部署环境为..."),
                HumanMessage(content="生成报告"),
            ],
            "key_info_chapter": {"system_info_table": {"系统名称": "系统A"}},
        }
    )

    assert command.goto == "orchestrator"
    assert command.update["orchestrator_lifecycle"] is True
    assert command.update["intent_kind"] == "generate_report"


def test_completed_material_snapshot_short_generate_is_guided_by_material_state(monkeypatch) -> None:
    model = _RouterModel("route_to_generate_report")
    monkeypatch.setattr(router_module, "qwen3_max", model)

    command = report_agent_module.REPORTAgent().router_node(
        {
            "messages": [HumanMessage(content="生成")],
            "key_info_chapter": {"section_1_1": {"系统名称": "系统A"}},
        }
    )

    assert command.goto == "orchestrator"
    assert command.update["orchestrator_lifecycle"] is True
    assert command.update["intent_kind"] == "generate_report"
    assert model.invocation_messages
    assert "当前报告材料状态：材料已提取并等待用户确认生成正文" in model.invocation_messages[0].content
    assert "结合当前状态和最后一条用户消息" in model.invocation_messages[0].content


class _JevObservation:
    def __init__(self, payload: dict) -> None:
        self.payload = payload

    def model_dump(self, **_kwargs):  # noqa: ANN003
        return dict(self.payload)


def test_jev_shadow_observation_is_attached_without_changing_qwen_route(monkeypatch) -> None:
    model = _RouterModel("route_to_generate_report")
    monkeypatch.setattr(router_module, "qwen3_max", model)
    monkeypatch.setattr(router_module, "jev_shadow_enabled", lambda: True)
    seen = {}

    def observe(state):  # noqa: ANN001
        seen["state"] = state
        return _JevObservation(
            {
                "provider": "jev",
                "status": "ok",
                "decision": {
                    "route": "generate_report",
                    "confidence": 0.94,
                    "probabilities": {"generate_report": 0.94},
                    "requires_confirmation": False,
                    "risk_score": 2.5,
                    "model": "jev-test",
                    "request_id": "req-a",
                    "latency_ms": 12,
                },
            }
        )

    monkeypatch.setattr(router_module, "observe_route", observe)

    command = report_agent_module.REPORTAgent().router_node(
        {"messages": [HumanMessage(content="确认生成报告")], "material_revision_id": "revision-a"}
    )

    assert command.goto == "orchestrator"
    assert command.update["intent_kind"] == "generate_report"
    assert command.update["jev_shadow_observation"]["decision"]["confidence"] == 0.94
    assert seen["state"].last_user_text == "确认生成报告"
    assert seen["state"].has_uploaded_file is False
    assert seen["state"].has_image is False


def test_jev_shadow_skips_material_text_without_api_call(monkeypatch) -> None:
    model = _RouterModel("route_to_manage_materials")
    monkeypatch.setattr(router_module, "qwen3_max", model)
    monkeypatch.setattr(router_module, "jev_shadow_enabled", lambda: True)

    def fail_if_called(_state):  # noqa: ANN001
        raise AssertionError("sensitive material text must not be sent to Jev")

    monkeypatch.setattr(router_module, "observe_route", fail_if_called)

    command = report_agent_module.REPORTAgent().router_node(
        {"messages": [HumanMessage(content="被测单位：A公司；系统名称：政务系统")]}
    )

    assert command.goto == "orchestrator"
    assert command.update["intent_kind"] == "manage_materials"
    assert command.update["jev_shadow_observation"] == {
        "provider": "jev",
        "status": "skipped",
        "skip_reason": "sensitive_or_material_text",
    }


def test_jev_shadow_failure_does_not_change_qwen_route(monkeypatch) -> None:
    model = _RouterModel("route_to_qa_problem")
    monkeypatch.setattr(router_module, "qwen3_max", model)
    monkeypatch.setattr(router_module, "jev_shadow_enabled", lambda: True)
    monkeypatch.setattr(
        router_module,
        "observe_route",
        lambda _state: _JevObservation(
            {
                "provider": "jev",
                "status": "failed",
                "error_class": "JevDecisionError",
                "error_message": "Jev request failed",
                "latency_ms": 3000,
            }
        ),
    )

    command = report_agent_module.REPORTAgent().router_node(
        {"messages": [HumanMessage(content="Q12345 这道题怎么选")]}
    )

    assert command.goto == "qa_problem"
    assert command.update["jev_shadow_observation"]["status"] == "failed"



def test_jev_shadow_skips_ip_address_without_api_call(monkeypatch) -> None:
    model = _RouterModel("route_to_orchestrator")
    monkeypatch.setattr(router_module, "qwen3_max", model)
    monkeypatch.setattr(router_module, "jev_shadow_enabled", lambda: True)
    monkeypatch.setattr(
        router_module,
        "observe_route",
        lambda _state: (_ for _ in ()).throw(AssertionError("IP address must not be sent to Jev")),
    )

    command = report_agent_module.REPORTAgent().router_node(
        {"messages": [HumanMessage(content="检查 10.20.30.40 的配置文件")]}
    )

    assert command.goto == "orchestrator"
    assert command.update["jev_shadow_observation"]["status"] == "skipped"
