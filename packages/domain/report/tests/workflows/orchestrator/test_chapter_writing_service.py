from __future__ import annotations

import asyncio
import json
import os
import sys
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace
from uuid import uuid4

import pytest
from docx import Document

from crypto_agent_domain.report.integrations.postgres_writer_store import (
    delete_writer_namespace, load_writer_chapter, load_writer_snapshot, migrate_writer_schema,
)
from crypto_agent_domain.report.integrations.postgres_session_store import PostgresReportSessionStore

from crypto_agent_domain.report.tools.sessions import FileSessionStore
from crypto_agent_domain.report.tools.sessions import physical_session_key
from crypto_agent_domain.report.workflows.report_lifecycle.lifecycle import (
    ArtifactStatus,
    AuditResult,
    FileReportLifecycleStore,
    MaterialRevision,
    ReportArtifact,
    ReportSession,
    SectionState,
    ServiceResult,
)
from crypto_agent_domain.report.workflows.report_lifecycle.lifecycle import EvidenceItem, EvidenceSourceType
from crypto_agent_domain.report.workflows.report_lifecycle.services import (
    ChapterWritingInput,
    ChapterWritingService,
    ReportRenderingInput,
    ReportRenderingService,
    ReportPublishingInput,
    ReportPublishingService,
)
from crypto_agent_domain.report.domain.report_retrieval import build_query_fingerprint
from crypto_agent_domain.report.workflows.report_lifecycle.services.planning import require_chapter_schema


APPENDIX_PLAN = [
    {"id": "assessment_objects", "title": "测评对象标准清单"},
    {"id": "appendix_a_1", "title": "A.1 物理和环境安全"},
    {"id": "appendix_a_2", "title": "A.2 网络和通信安全"},
    {"id": "appendix_a_3", "title": "A.3 设备和计算安全"},
    {"id": "appendix_a_4", "title": "A.4 应用和数据安全"},
    {"id": "appendix_a_5", "title": "A.5 管理制度"},
    {"id": "appendix_a_6", "title": "A.6 人员管理"},
    {"id": "appendix_a_7", "title": "A.7 建设运行"},
    {"id": "appendix_a_8", "title": "A.8 应急处置"},
    {"id": "section_5_2", "title": "5.2 整体测评结果和量化评估"},
    {"id": "section_3_1_3", "title": "3.1.3 不适用指标"},
]


def _cached_evidence_context(chapter_info: dict[str, dict] | None = None) -> dict:
    info_by_chapter = chapter_info or {}
    bundles = {}
    for chapter_id in ("appendix_a_5", "appendix_a_6"):
        requirements = require_chapter_schema(chapter_id).evidence_requirements
        title = "A.5 管理制度" if chapter_id == "appendix_a_5" else "A.6 人员管理"
        info = info_by_chapter.get(chapter_id, {})
        bundles[chapter_id] = {
            "chapter_id": chapter_id,
            "corpus_id": "corpus-test",
            "query_fingerprint": build_query_fingerprint(
                chapter_id=chapter_id,
                chapter_title=title,
                chapter_info=info,
                requirements=requirements,
            ),
            "requirements": [
                {
                    "requirement_id": item.requirement_id,
                    "required": item.required,
                    "status": "satisfied",
                    "chunks": [],
                }
                for item in requirements
            ],
        }
    return {"material_corpus_id": "corpus-test", "chapter_evidence_bundles": bundles, "key_info_chapter": info_by_chapter}


def _complete_appendix_scores(score: float = 1.0) -> dict[str, dict]:
    specs = {
        "appendix_a_1": (["identity", "access_integrity", "surveillance_integrity"], True),
        "appendix_a_2": (["identity", "comm_integrity", "data_confidentiality", "nac_integrity", "access_auth"], True),
        "appendix_a_3": (["identity", "channel_sercurity", "information_integrity", "label_integrity", "log_integrity", "program_integrity"], True),
        "appendix_a_4": (["identity", "control_integrity", "label_integrity", "transmission_confidentiality", "storage_confidentiality", "transmission_integrity", "storage_integrity", "non_repudiation"], True),
        "appendix_a_5": (["security_management", "key_management", "operate_procedure", "revision_policy", "release_process", "record_retention"], False),
        "appendix_a_6": (["understand_system", "job_responsibility", "train_evaluation", "personnel_evaluation", "confidentiality_departure"], False),
        "appendix_a_7": (["application_plan", "management_strategy", "implementation_plan", "security_assessment", "attack_defense"], False),
        "appendix_a_8": (["emergency_strategy", "incident_handle", "report_situation"], False),
    }
    return {
        chapter: {f"var_A_{index}_table_1": {unit: {"score" if technical else "v3": score} for unit in units}}
        for index, (chapter, (units, technical)) in enumerate(specs.items(), start=1)
    }


class FakeWriterLLM:
    def __init__(self, content: str) -> None:
        self.content = content
        self.calls = 0

    async def ainvoke(self, messages, config=None):  # noqa: ANN001
        self.calls += 1
        assert messages[0].content
        assert "【基本信息】" in messages[1].content
        return SimpleNamespace(content=self.content)


class RoutingFakeWriterLLM:
    async def ainvoke(self, messages, config=None):  # noqa: ANN001
        system_prompt = messages[0].content
        if "var_A_6_table_1" in system_prompt:
            return SimpleNamespace(content="not json")
        return SimpleNamespace(content='{"var_appendix_a_5": {"status": "ok"}}')


class ContinueAfterFailureWriterLLM:
    async def ainvoke(self, messages, config=None):  # noqa: ANN001
        system_prompt = messages[0].content
        if "var_A_5_table_1" in system_prompt:
            return SimpleNamespace(content="not json")
        return SimpleNamespace(content='{"var_appendix_a_6": {"status": "ok"}}')


class TimeoutThenSuccessWriterLLM:
    def __init__(self) -> None:
        self.calls = 0

    async def ainvoke(self, messages, config=None):  # noqa: ANN001
        _ = messages, config
        self.calls += 1
        if self.calls == 1:
            raise TimeoutError("read timed out")
        return SimpleNamespace(content='{"var_appendix_a_5": {"status": "ok"}}')


class Section6FakeWriterLLM:
    async def ainvoke(self, messages, config=None):  # noqa: ANN001
        assert "【章节 Skill：report-risk-analysis】" in messages[0].content
        assert "风险等级矩阵补充规则" in messages[0].content
        assert "【第六章风险文本撰写输入】" in messages[1].content
        return SimpleNamespace(
            content=json.dumps(
                {
                    "risk_texts": [
                        {
                            "idx": 1,
                            "v1": "身份鉴别：通信实体身份鉴别采用非国密算法。",
                            "v3": "存在通信实体双方身份被冒用的风险。资产价值中，威胁程度中，威胁出现频率中，因此，风险等级为低。",
                            "risk_level": "低",
                            "risk_basis": "输入事实体现为非国密算法不合规，未体现严重暴露。",
                        },
                        {
                            "idx": 2,
                            "v1": "通信数据完整性：通信信道采用非国密算法进行完整性保护。",
                            "v3": "存在通信数据在信息系统外部被非授权篡改的风险。资产价值中，威胁程度中，威胁出现频率中，因此，风险等级为中。",
                            "risk_level": "中",
                            "risk_basis": "输入事实体现通信数据完整性算法不合规。",
                        },
                        {
                            "idx": 3,
                            "v1": "制定密码应用方案：密码应用方案未通过专家评审。",
                            "v3": "存在密码应用方案不完善导致密码应用建设运行不规范的风险。资产价值中，威胁程度中，威胁出现频率中，因此，风险等级为低。",
                            "risk_level": "低",
                            "risk_basis": "输入事实为方案评审类管理问题，未体现严重暴露。",
                        },
                    ]
                },
                ensure_ascii=False,
            )
        )


class Section6BadTextWriterLLM:
    async def ainvoke(self, messages, config=None):  # noqa: ANN001
        return SimpleNamespace(content=json.dumps({"risk_texts": [{"idx": 1, "v1": "问题", "v3": "风险"}]}))


class SingleSectionPlanningService:
    def load_plan(self, payload=None):  # noqa: ANN001
        return ServiceResult(
            status="succeeded",
            data={
                "report_plan": [{"id": "section_6", "title": "6 风险分析"}],
                "dependency_map": {"section_6": []},
            },
        )


class ContinueAfterFailurePlanningService:
    def load_plan(self, payload=None):  # noqa: ANN001
        return ServiceResult(
            status="succeeded",
            data={
                "report_plan": [
                    {"id": "appendix_a_5", "title": "A.5 管理制度"},
                    {"id": "appendix_a_6", "title": "A.6 人员管理"},
                    {"id": "section_5_2", "title": "5.2 整体测评结果和量化评估"},
                ],
                "dependency_map": {"section_5_2": ["appendix_a_6"]},
            },
        )


def test_chapter_writing_service_builds_batches_and_writes_deterministic_sections(tmp_path: Path) -> None:
    async def run() -> None:
        session = ReportSession(thread_id="thread:phase3", owner_user_id="user:phase3")
        service = ChapterWritingService()
        initial_data = _complete_appendix_scores()

        result = await service.write(
            session,
            ChapterWritingInput(
                report_plan=APPENDIX_PLAN,
                initial_generated_data=initial_data,
                context_state={
                    "assessment_object_registry": {
                        "applications": [{"id": "app_1", "name": "测试系统"}],
                        "network_channels": [{"id": "network_1", "name": "测试终端与测试系统通信信道"}],
                        "app_users": [{"id": "user_1", "name": "测试用户"}],
                        "important_data": [{"id": "data_1", "name": "测试业务数据"}],
                    }
                },
                writer_output_dir=str(tmp_path),
                max_concurrency=2,
            ),
        )

        assert result.status == "succeeded"
        assert result.data["writer_batches"] == [
            [
                "assessment_objects",
                "appendix_a_5",
                "appendix_a_6",
                "appendix_a_7",
                "appendix_a_8",
            ],
            ["appendix_a_1", "appendix_a_2", "appendix_a_3"],
            ["appendix_a_4"],
            ["section_5_2"],
            ["section_3_1_3"],
        ]
        assert result.data["written_chapter_ids"] == ["assessment_objects", "section_5_2", "section_3_1_3"]
        assert "assessment_objects" in result.data["generated_data"]
        assert "section_5_2" in result.data["generated_data"]
        assert Path(result.data["generated_data_path"]).exists()

    asyncio.run(run())


def test_chapter_writing_service_writes_system_info_table_from_extracted_core_info(tmp_path: Path) -> None:
    async def run() -> None:
        session = ReportSession(thread_id="thread:system-info", owner_user_id="user:phase3")
        fake_llm = FakeWriterLLM("{}")

        result = await ChapterWritingService().write(
            session,
            ChapterWritingInput(
                report_plan=[{"id": "system_info_table", "title": "系统信息表"}],
                context_state={
                    "core_info": {
                        "aUnitName": "被测单位A",
                        "aUnitAddress": "山东省济南市",
                        "aZipCode": "250000",
                        "aPwdManageDept": "密码管理局",
                        "aContactName": "张三",
                        "aOfficeTel": "0531-51111111",
                        "aMobileTel": "18711111111",
                        "aEmail": "Sgxxxgs@shandong.cn",
                        "bSystemName": "XX政务信息管理系统",
                        "bIsKeyInfra": "未认定",
                        "bLevelFilingStatus": "未定级",
                        "bCyberEvaluateStatus": "正在测评",
                        "bEvaluateOrg": "测评机构A",
                        "bServiceScope": "地（市、区）内",
                        "bServiceField": "财政",
                        "bServiceObject": "单位内部人员",
                        "bNetCoverage": "城域网",
                        "bNetType": "业务专网",
                        "bServiceUserNum": "100",
                        "bIsRunning": "否",
                        "bSystemConnect": "其他",
                        "bIsCloudDepend": "是",
                        "bCloudPlatformName": "政务云",
                        "bPwdProductStatus": "使用",
                        "bPwdProductTotal": "1",
                        "bPwdProductIndep": "0",
                        "bPwdProductShare": "1",
                        "bPwdProductCert": "1",
                        "bPwdProductNoCertCn": "0",
                        "bPwdProductForeign": "0",
                        "bAlgGroup": "SM4、AES",
                        "bAlgAsym": "SM2、RSA2048",
                        "bAlgHash": "SM3、SHA-256",
                        "cOrgName": "测评机构A",
                    }
                },
                generation_mode="with_llm",
                writer_llm=fake_llm,
                writer_output_dir=str(tmp_path),
            ),
        )

        assert result.status == "succeeded"
        assert fake_llm.calls == 0
        table = result.data["generated_data"]["system_info_table"]["var_0_table_1"]
        assert table["firm"]["name"] == "被测单位A"
        assert table["system"]["name"] == "XX政务信息管理系统"
        assert table["system"]["key"]["is_assertion_no"] is True
        assert table["system"]["network"]["is_assertion_doing"]["is_assertion"] is True
        assert table["system"]["service"]["scope"]["v5"] is True
        assert table["system"]["service"]["scope"]["v6"] is False
        assert table["system"]["service"]["scope"]["v6_number"] == ""
        assert table["system"]["service"]["people"]["v1"] is True
        assert table["system"]["service"]["people"]["v4"] is False
        assert table["system"]["service"]["people"]["other_name"] == ""
        assert table["system"]["service"]["object"]["v2"] is True
        assert table["system"]["service"]["object"]["v4"] is False
        assert table["system"]["service"]["object"]["other_name"] == ""
        assert table["system"]["service"]["network"]["v1"] is True
        assert table["system"]["service"]["network"]["v3"] is False
        assert table["system"]["service"]["network"]["other_name"] == ""
        assert "☑财政" in table["system"]["service"]["domain"]
        assert table["cloud_platform"]["v1"] is True
        assert table["cloud_platform"]["name"] == "政务云"
        assert table["password_product"]["v1"] is True
        assert "☑SM4" in table["password_algorithm"]
        assert "☑AES" in table["password_algorithm"]
        assert "☑SM2" in table["password_algorithm"]
        assert "☑RSA2048" in table["password_algorithm"]
        assert "☑SM3" in table["password_algorithm"]
        assert "☑SHA-256" in table["password_algorithm"]
        assert table["institution"]["name"] == "测评机构A"

    asyncio.run(run())


def test_chapter_writing_service_system_info_table_falls_back_to_core_info_when_key_info_chapter_empty(
    tmp_path: Path,
) -> None:
    async def run() -> None:
        session = ReportSession(thread_id="thread:system-info-fallback", owner_user_id="user:phase3")

        result = await ChapterWritingService().write(
            session,
            ChapterWritingInput(
                report_plan=[{"id": "system_info_table", "title": "系统信息表"}],
                context_state={
                    "key_info_chapter": {
                        "section_1_1": {"系统名称": "XX政务信息管理系统"},
                    },
                    "core_info": {
                        "aUnitName": "被测单位A",
                        "bSystemName": "XX政务信息管理系统",
                        "bIsKeyInfra": "未认定",
                        "bCyberEvaluateStatus": "正在测评",
                        "cOrgName": "测评机构A",
                    },
                },
                writer_output_dir=str(tmp_path),
            ),
        )

        assert result.status == "succeeded"
        table = result.data["generated_data"]["system_info_table"]["var_0_table_1"]
        assert table["firm"]["name"] == "被测单位A"
        assert table["system"]["name"] == "XX政务信息管理系统"
        assert table["system"]["key"]["is_assertion_no"] is True
        assert table["system"]["network"]["is_assertion_doing"]["is_assertion"] is True
        assert table["institution"]["name"] == "测评机构A"

    asyncio.run(run())


def test_chapter_writing_service_writes_llm_section_with_injected_model(tmp_path: Path) -> None:
    async def run() -> None:
        session = ReportSession(thread_id="thread:llm", owner_user_id="user:phase3")
        fake_llm = FakeWriterLLM('{"var_appendix_a_5": {"status": "ok"}}')

        result = await ChapterWritingService().write(
            session,
            ChapterWritingInput(
                report_plan=[{"id": "appendix_a_5", "title": "A.5 管理制度"}],
                context_state=_cached_evidence_context({"appendix_a_5": {"管理制度": "已建立"}}),
                generation_mode="with_llm",
                writer_llm=fake_llm,
                writer_output_dir=str(tmp_path),
                session_store=FileSessionStore(tmp_path / "sessions"),
            ),
        )

        assert result.status == "succeeded"
        assert fake_llm.calls == 1
        assert result.data["generated_data"]["appendix_a_5"] == {"var_appendix_a_5": {"status": "ok"}}

    asyncio.run(run())


def test_chapter_writing_service_rejects_markdown_json_from_llm(tmp_path: Path) -> None:
    async def run() -> None:
        session = ReportSession(thread_id="thread:markdown-json", owner_user_id="user:phase3")
        fake_llm = FakeWriterLLM('```json\n{"var_appendix_a_5": {"status": "ok"}}\n```')

        result = await ChapterWritingService().write(
            session,
            ChapterWritingInput(
                report_plan=[{"id": "appendix_a_5", "title": "A.5 管理制度"}],
                context_state=_cached_evidence_context({"appendix_a_5": {"管理制度": "已建立"}}),
                generation_mode="with_llm",
                writer_llm=fake_llm,
                writer_output_dir=str(tmp_path),
            ),
        )

        assert result.status == "failed"
        assert fake_llm.calls == 2
        assert result.data["failed_chapters"][0]["prompt_name"] == "prompt_A_5_table1"

    asyncio.run(run())


def test_chapter_writing_service_regenerates_after_invalid_json(tmp_path: Path) -> None:
    class InvalidThenValidWriterLLM:
        def __init__(self) -> None:
            self.calls = 0

        async def ainvoke(self, messages, config=None):  # noqa: ANN001
            _ = config
            self.calls += 1
            if self.calls == 1:
                return SimpleNamespace(content="not json")
            assert "校验错误" in messages[-1].content
            return SimpleNamespace(content='{"var_appendix_a_5": {"status": "ok"}}')

    async def run() -> None:
        session = ReportSession(thread_id="thread:json-regeneration", owner_user_id="user:phase3")
        fake_llm = InvalidThenValidWriterLLM()
        result = await ChapterWritingService().write(
            session,
            ChapterWritingInput(
                report_plan=[{"id": "appendix_a_5", "title": "A.5 管理制度"}],
                context_state=_cached_evidence_context({"appendix_a_5": {"管理制度": "已建立"}}),
                generation_mode="with_llm",
                writer_llm=fake_llm,
                writer_output_dir=str(tmp_path),
            ),
        )

        assert result.status == "succeeded"
        assert fake_llm.calls == 2
        assert result.data["generated_data"]["appendix_a_5"] == {"var_appendix_a_5": {"status": "ok"}}

    asyncio.run(run())


def test_chapter_writing_service_reports_invalid_llm_json(tmp_path: Path) -> None:
    async def run() -> None:
        session = ReportSession(thread_id="thread:bad-json", owner_user_id="user:phase3")

        result = await ChapterWritingService().write(
            session,
            ChapterWritingInput(
                report_plan=[{"id": "appendix_a_5", "title": "A.5 管理制度"}],
                context_state=_cached_evidence_context(),
                generation_mode="with_llm",
                writer_llm=FakeWriterLLM("not json"),
                writer_output_dir=str(tmp_path),
            ),
        )

        assert result.status == "failed"
        assert result.error_code == "tool_execution_failed"
        assert result.gate_results[0].gate == "writing"
        assert result.gate_results[0].passed is False
        assert result.data["failed_chapters"][0]["chapter_title"] == "A.5 管理制度"
        assert result.data["failed_chapters"][0]["prompt_name"] == "prompt_A_5_table1"

    asyncio.run(run())


def test_chapter_writing_service_saves_successful_chapters_before_failed_batch_stops(tmp_path: Path) -> None:
    async def run() -> None:
        session = ReportSession(thread_id="thread:partial-save", owner_user_id="user:phase3")

        result = await ChapterWritingService().write(
            session,
            ChapterWritingInput(
                report_plan=[
                    {"id": "appendix_a_5", "title": "A.5 管理制度"},
                    {"id": "appendix_a_6", "title": "A.6 人员管理"},
                ],
                context_state=_cached_evidence_context(),
                generation_mode="with_llm",
                writer_llm=RoutingFakeWriterLLM(),
                writer_output_dir=str(tmp_path),
                max_concurrency=2,
            ),
        )

        assert result.status == "failed"
        generated_path = Path(result.data["generated_data_path"])
        saved = json.loads(generated_path.read_text(encoding="utf-8"))
        assert saved["appendix_a_5"] == {"var_appendix_a_5": {"status": "ok"}}
        assert "appendix_a_6" not in saved
        assert result.data["written_chapter_ids"] == ["appendix_a_5"]
        assert result.data["failed_chapters"][0]["section_id"] == "appendix_a_6"

    asyncio.run(run())


def test_chapter_writing_service_continues_independent_batches_after_failure(tmp_path: Path) -> None:
    async def run() -> None:
        session = ReportSession(thread_id="thread:continue-after-failure", owner_user_id="user:phase3")

        result = await ChapterWritingService(planning_service=ContinueAfterFailurePlanningService()).write(
            session,
            ChapterWritingInput(
                context_state=_cached_evidence_context(),
                generation_mode="with_llm",
                writer_llm=ContinueAfterFailureWriterLLM(),
                writer_output_dir=str(tmp_path),
                max_concurrency=2,
            ),
        )

        assert result.status == "failed"
        generated_path = Path(result.data["generated_data_path"])
        saved = json.loads(generated_path.read_text(encoding="utf-8"))
        assert "appendix_a_5" not in saved
        assert saved["appendix_a_6"] == {"var_appendix_a_6": {"status": "ok"}}
        assert "section_5_2" not in saved
        assert result.data["written_chapter_ids"] == ["appendix_a_6"]
        assert result.data["failed_chapters"][0]["section_id"] == "appendix_a_5"
        assert result.data["failed_chapters"][1]["section_id"] == "section_5_2"
        assert result.data["failed_chapters"][1]["message"] == "required chapter is missing: appendix_a_1"

    asyncio.run(run())


@pytest.mark.skipif(not os.getenv("REPORT_TEST_POSTGRES_DSN"), reason="requires a disposable PostgreSQL database")
def test_writer_resumes_failed_run_and_renders_its_database_snapshot(tmp_path: Path) -> None:
    class TestLock:
        def acquire(self, thread_key: str):
            return nullcontext()

    class RecordingModel:
        def __init__(self) -> None:
            self.fail_a6 = True
            self.calls: list[str] = []

        async def ainvoke(self, messages, config=None):
            section = "appendix_a_6" if "var_A_6_table_1" in messages[0].content else "appendix_a_5"
            self.calls.append(section)
            content = "invalid JSON" if self.fail_a6 and section == "appendix_a_6" else json.dumps({
                f"var_{section}": {"status": "ready"},
            })
            return SimpleNamespace(content=content)

    async def run() -> None:
        dsn = os.environ["REPORT_TEST_POSTGRES_DSN"]
        await migrate_writer_schema(dsn)
        session = ReportSession(thread_id=f"thread-{uuid4().hex}", owner_user_id="report-test")
        namespace = physical_session_key("report-writer", "test-tenant", session.owner_user_id, session.thread_id)
        model = RecordingModel()
        payload = ChapterWritingInput(
            report_plan=[{"id": "appendix_a_5", "title": "A.5"}, {"id": "appendix_a_6", "title": "A.6"}],
            context_state={"tenant_id": "test-tenant", **_cached_evidence_context()},
            generation_mode="with_llm",
            writer_llm=model,
            database_url=dsn,
        )
        try:
            first = await ChapterWritingService().write(session, payload)
            assert first.status == "failed"
            assert first.data["written_chapter_ids"] == ["appendix_a_5"]
            assert first.data["generated_data_path"] is None
            model.fail_a6 = False
            model.calls.clear()
            resumed = await ChapterWritingService().write(session, payload)
            assert resumed.status == "succeeded"
            assert resumed.data["writer_run_id"] == first.data["writer_run_id"]
            assert model.calls == ["appendix_a_6"]

            run_id = resumed.data["writer_run_id"]
            snapshot = await load_writer_snapshot(dsn, namespace, run_id)
            assert set(snapshot.generated_data) == {"appendix_a_5", "appendix_a_6"}
            template = tmp_path / "template.docx"
            doc = Document()
            doc.add_paragraph("{{ var_appendix_a_5.status }} / {{ var_appendix_a_6.status }}")
            doc.save(template)
            rendered = ReportRenderingService().render(ReportRenderingInput(
                generated_data=snapshot.generated_data,
                template_path=str(template),
                template_roots=[str(tmp_path)],
                output_dir=str(tmp_path),
                output_root=str(tmp_path),
            ))
            assert rendered.status == "succeeded"
            assert Document(rendered.data["report_draft_path"]).paragraphs[0].text == "ready / ready"
            lifecycle = PostgresReportSessionStore(dsn, uuid4().hex, tmp_path / "lifecycle")
            store = FileReportLifecycleStore(lifecycle, lock=TestLock())
            final_path = rendered.data["report_draft_path"]
            published = await ReportPublishingService(lifecycle_store=store).publish(session, ReportPublishingInput(
                writer_run_id=run_id,
                writer_artifact_ref=f"postgresql://report-writer/{run_id}",
                generated_data=snapshot.generated_data,
                final_report_path=final_path,
                final_report_roots=[str(tmp_path)],
                audit_result=AuditResult(passed=True, integrity_passed=True, consistency_passed=True),
            ))
            assert published.status == "succeeded"
            published_session = await store.load_session(session.thread_id, session.owner_user_id)
            artifact = published_session.report_index[published_session.active_version_id]
            assert artifact.writer_run_id == run_id
            assert artifact.generated_data_path is None
            assert artifact.final_report_path != final_path
            assert await load_writer_chapter(dsn, namespace, run_id, "appendix_a_5") == snapshot.generated_data["appendix_a_5"]
            await lifecycle.purge_prefix("report_lifecycle/")
        finally:
            await delete_writer_namespace(dsn, namespace)

    if sys.platform == "win32":
        with asyncio.Runner(loop_factory=asyncio.SelectorEventLoop) as runner:
            runner.run(run())
    else:
        asyncio.run(run())


def test_chapter_writing_service_retries_timeout_until_chapter_succeeds(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("REPORT_MODEL_RETRY_INITIAL_SECONDS", "0")
    monkeypatch.setenv("REPORT_MODEL_RETRY_MAX_SECONDS", "0")
    monkeypatch.delenv("REPORT_MODEL_RETRY_MAX_ATTEMPTS", raising=False)

    async def run() -> None:
        session = ReportSession(thread_id="thread:timeout-retry", owner_user_id="user:phase3")
        fake_llm = TimeoutThenSuccessWriterLLM()

        result = await ChapterWritingService().write(
            session,
            ChapterWritingInput(
                report_plan=[{"id": "appendix_a_5", "title": "A.5 管理制度"}],
                context_state=_cached_evidence_context(),
                generation_mode="with_llm",
                writer_llm=fake_llm,
                writer_output_dir=str(tmp_path),
            ),
        )

        assert result.status == "succeeded"
        assert fake_llm.calls == 2
        assert result.data["generated_data"]["appendix_a_5"] == {"var_appendix_a_5": {"status": "ok"}}
        assert result.data["failed_chapters"] == []

    asyncio.run(run())


def test_chapter_writing_service_post_processes_section_6_for_template_contract(tmp_path: Path) -> None:
    async def run() -> None:
        session = ReportSession(thread_id="thread:section-6", owner_user_id="user:phase3")
        section_5_2 = {
            "network_communications": {
                "rooms": [
                    {
                        "v1": 0,
                        "v2": 1,
                        "v3": 0,
                        "v4": 0,
                        "v6": 0,
                        "v7": 1,
                        "v8": 0,
                        "v9": 0,
                    }
                ]
            },
            "construction_operations": {"rooms": [{"v1": 0, "v2": 1, "v3": 0, "v4": 0}]},
        }

        result = await ChapterWritingService(planning_service=SingleSectionPlanningService()).write(
            session,
            ChapterWritingInput(
                report_plan=[{"id": "section_6", "title": "6 风险分析"}],
                initial_generated_data={
                    "section_5_2": {"var_5_2_table_1": section_5_2},
                    "appendix_a_2": {
                        "var_A_2_table_1": {
                            "identity": {"rooms": [{"name": "通信信道", "v1": "采用RSA算法"}]},
                            "comm_integrity": {"rooms": [{"name": "通信信道", "v1": "采用SHA256算法"}]},
                        }
                    },
                    "appendix_a_7": {"var_A_7_table_1": {"application_plan": {"v1": "方案未通过专家评审"}}},
                },
                generation_mode="with_llm",
                writer_llm=Section6FakeWriterLLM(),
                writer_output_dir=str(tmp_path),
            ),
        )

        assert result.status == "succeeded"
        section_6 = result.data["generated_data"]["section_6"]
        assert section_6["var_6_table_1"]["v1"] == 3
        assert section_6["var_6_table_1"]["v2"] == 0
        assert section_6["var_6_table_1"]["v3"] == 1
        assert section_6["var_6_table_1"]["v4"] == 2
        assert section_6["var_6_content_1"] == {"v1": 0, "v2": 1, "v3": 2}
        assert section_6["var_6_table_1"]["rooms"][0]["v1"].startswith("身份鉴别：")
        assert section_6["var_6_table_1"]["rooms"][0]["v2"].startswith("TN1（")

    asyncio.run(run())


def test_chapter_writing_service_rejects_section_6_text_idx_mismatch(tmp_path: Path) -> None:
    async def run() -> None:
        session = ReportSession(thread_id="thread:section-6-bad", owner_user_id="user:phase3")

        result = await ChapterWritingService(planning_service=SingleSectionPlanningService()).write(
            session,
            ChapterWritingInput(
                report_plan=[{"id": "section_6", "title": "6 风险分析"}],
                initial_generated_data={
                    "section_5_2": {
                        "var_5_2_table_1": {
                            "network_communications": {
                                "rooms": [{"v1": 0, "v2": 1, "v3": 0, "v4": 0, "v6": 0, "v7": 1, "v8": 0, "v9": 0}]
                            }
                        }
                    }
                },
                generation_mode="with_llm",
                writer_llm=Section6BadTextWriterLLM(),
                writer_output_dir=str(tmp_path),
            ),
        )

        assert result.status == "failed"
        assert "section_6" not in result.data["generated_data"]
        assert result.data["failed_chapters"][0]["section_id"] == "section_6"
        assert "risk_texts invalid" in result.data["failed_chapters"][0]["message"]

    asyncio.run(run())


def test_chapter_writing_service_injects_material_evidence_and_tracks_source(tmp_path: Path) -> None:
    class EvidenceAwareLLM:
        async def ainvoke(self, messages, config=None):  # noqa: ANN001
            _ = config
            context = messages[1].content
            assert "【原始材料证据】" in context
            assert "密码产品清单.xlsx" in context
            assert "密码机型号 SJJ1012" in context
            return SimpleNamespace(content='{"var_2_4_3_table_1": {"v1": "SJJ1012"}}')

    class FakeVectorRuntime:
        def embed_query(self, query: str):
            assert "密码产品" in query
            return [0.1]

        def query_by_vector(self, uri: str, query_vector: list[float], k: int):
            assert uri == "products.db"
            assert query_vector == [0.1]
            assert k == 6
            return [(
                SimpleNamespace(
                    page_content="密码机型号 SJJ1012，部署于核心区。",
                    metadata={"source_id": "source-products", "segment_id": "seg-products"},
                ),
                0.9,
            )]

    class FakeProvider:
        def build_document_vector_store_runtime(self):
            return FakeVectorRuntime()

    async def run() -> None:
        evidence = EvidenceItem(
            evidence_id="ev-products",
            source_id="source-products",
            source_type=EvidenceSourceType.UPLOADED_FILE,
            source_ref="密码产品清单.xlsx",
            content_hash="hash-products",
            vector_ref="products.db",
            corpus_id="corpus-products",
            summary="密码产品清单",
        )
        session = ReportSession(
            thread_id="thread:rag-writer",
            owner_user_id="user:rag-writer",
            evidence_index={evidence.evidence_id: evidence},
            active_material_revision=MaterialRevision(
                revision_id="material-products",
                corpus_id="corpus-products",
                evidence_ids=["ev-products"],
            ),
        )

        result = await ChapterWritingService().write(
            session,
            ChapterWritingInput(
                report_plan=[{"id": "section_2_4_3", "title": "2.4.3 密码产品"}],
                context_state={
                    "material_corpus_id": "corpus-products",
                    "material_evidence_ids": ["ev-products"],
                    "chapter_retrieval_mode": "vector",
                    "key_info_chapter": {"section_2_4_3": {"系统名称": "测试系统"}},
                },
                generation_mode="with_llm",
                writer_llm=EvidenceAwareLLM(),
                retrieval_runtime=FakeProvider(),
                writer_output_dir=str(tmp_path),
            ),
        )

        assert result.status == "succeeded"
        assert result.data["section_evidence_map"] == {"section_2_4_3": ["ev-products"]}
        assert result.data["evidence_quality_reports"]["section_2_4_3"]["material_coverage"] == 1.0
        assert result.data["generated_data"]["section_2_4_3"]["var_2_4_3_table_1"]["v1"] == "SJJ1012"
        manifest = json.loads(Path(result.data["retrieval_manifest_path"]).read_text(encoding="utf-8"))
        assert manifest["section_2_4_3"]["evidence_ids"] == ["ev-products"]

    asyncio.run(run())


def test_chapter_writing_service_fails_when_required_material_evidence_is_missing(tmp_path: Path) -> None:
    class EmptyVectorRuntime:
        def embed_query(self, query: str):
            _ = query
            return [0.1]

        def query_by_vector(self, uri: str, query_vector: list[float], k: int):
            _ = uri, query_vector, k
            return []

    class FakeProvider:
        def build_document_vector_store_runtime(self):
            return EmptyVectorRuntime()

    async def run() -> None:
        evidence = EvidenceItem(
            evidence_id="ev-empty",
            source_type=EvidenceSourceType.UPLOADED_FILE,
            source_ref="空材料.docx",
            content_hash="hash-empty",
            vector_ref="empty.db",
            corpus_id="corpus-empty",
            summary="空材料",
        )
        session = ReportSession(
            thread_id="thread:rag-missing",
            owner_user_id="user:rag-missing",
            evidence_index={evidence.evidence_id: evidence},
            active_material_revision=MaterialRevision(
                revision_id="material-empty",
                corpus_id="corpus-empty",
                evidence_ids=["ev-empty"],
            ),
        )

        result = await ChapterWritingService().write(
            session,
            ChapterWritingInput(
                report_plan=[{"id": "section_2_4_3", "title": "2.4.3 密码产品"}],
                context_state={"material_corpus_id": "corpus-empty", "material_evidence_ids": ["ev-empty"], "chapter_retrieval_mode": "vector"},
                generation_mode="with_llm",
                writer_llm=FakeWriterLLM("{}"),
                retrieval_runtime=FakeProvider(),
                writer_output_dir=str(tmp_path),
            ),
        )

        assert result.status == "succeeded"
        quality = result.data["evidence_quality_reports"]["section_2_4_3"]
        assert quality["material_coverage"] == 0.0
        assert quality["status"] == "generated_with_insufficient_material"

    asyncio.run(run())


def test_incremental_writer_regenerates_only_targets_and_preserves_other_sections(tmp_path: Path) -> None:
    async def run() -> None:
        generated_path = tmp_path / "existing.json"
        generated_path.write_text(
            json.dumps(
                {
                    "appendix_a_5": {"var_appendix_a_5": {"status": "old-5"}},
                    "appendix_a_6": {"var_appendix_a_6": {"status": "old-6"}},
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        artifact = ReportArtifact(
            report_id="report-1",
            version_id="version-1",
            status=ArtifactStatus.REVIEWED,
            generated_data_path=str(generated_path),
            section_index={
                "appendix_a_5": SectionState(section_id="appendix_a_5", title="A.5", evidence_ids=["e5"]),
                "appendix_a_6": SectionState(section_id="appendix_a_6", title="A.6", evidence_ids=["e6"]),
            },
        )
        session = ReportSession(
            thread_id="thread:incremental",
            owner_user_id="user:incremental",
            active_report_id="report-1",
            active_version_id="version-1",
            report_index={"version-1": artifact},
        )
        llm = FakeWriterLLM('{"var_appendix_a_5": {"status": "new-5"}}')
        result = await ChapterWritingService().write(
            session,
            ChapterWritingInput(
                report_plan=[
                    {"id": "appendix_a_5", "title": "A.5"},
                    {"id": "appendix_a_6", "title": "A.6"},
                ],
                context_state=_cached_evidence_context(
                    {"appendix_a_5": {"管理制度": "updated"}, "appendix_a_6": {"人员管理": "unchanged"}}
                ),
                generation_mode="with_llm",
                writer_llm=llm,
                generated_data_path=str(generated_path),
                writer_output_dir=str(tmp_path),
                force_clear=False,
                target_chapter_ids=["appendix_a_5"],
                session_store=FileSessionStore(tmp_path / "sessions"),
            ),
        )
        assert result.status == "succeeded"
        assert llm.calls == 1
        assert result.data["writer_batches"] == [["appendix_a_5"]]
        assert result.data["generated_data"]["appendix_a_5"]["var_appendix_a_5"]["status"] == "new-5"
        assert result.data["generated_data"]["appendix_a_6"]["var_appendix_a_6"]["status"] == "old-6"
        assert result.data["section_evidence_map"]["appendix_a_6"] == ["e6"]
        assert json.loads(generated_path.read_text(encoding="utf-8"))["appendix_a_5"]["var_appendix_a_5"]["status"] == "old-5"
        assert Path(result.data["generated_data_path"]).resolve() != generated_path.resolve()

    asyncio.run(run())



def test_model_usage_budget_records_provider_usage_and_blocks_extra_calls() -> None:
    from crypto_agent_domain.report.integrations.usage import ModelUsageBudget

    async def run() -> None:
        budget = ModelUsageBudget(max_calls=1, max_total_tokens=20)
        await budget.reserve_call(estimated_input_tokens=5)
        await budget.record(
            operation="writer:test",
            model="test-model",
            elapsed_seconds=0.1,
            response=SimpleNamespace(
                content="{}",
                usage_metadata={"input_tokens": 7, "output_tokens": 3, "total_tokens": 10},
            ),
            estimated_input_tokens=100,
        )
        assert budget.calls == 1
        assert budget.total_tokens == 10
        assert budget.events[0]["usage_source"] == "provider"
        assert budget.events[0]["total_tokens"] == 10
        try:
            await budget.reserve_call(estimated_input_tokens=5)
        except RuntimeError as exc:
            assert "model call budget exceeded" in str(exc)
        else:
            raise AssertionError("call budget must be checked before model invocation")

    asyncio.run(run())


def test_chapter_writing_service_uses_explicit_chapter_model_route(tmp_path: Path) -> None:
    class NamedLLM:
        def __init__(self, name: str) -> None:
            self.model_name = name
            self.calls = 0

        async def ainvoke(self, messages, config=None):  # noqa: ANN001
            _ = messages, config
            self.calls += 1
            return SimpleNamespace(
                content='{"var_appendix_a_5": {"status": "ok"}}',
                usage_metadata={"input_tokens": 5, "output_tokens": 2, "total_tokens": 7},
            )

    async def run() -> None:
        default = NamedLLM("default-model")
        routed = NamedLLM("low-cost-model")
        result = await ChapterWritingService().write(
            ReportSession(thread_id="thread:model-route", owner_user_id="user:model-route"),
            ChapterWritingInput(
                report_plan=[{"id": "appendix_a_5", "title": "A.5"}],
                context_state=_cached_evidence_context(),
                generation_mode="with_llm",
                writer_llm=default,
                writer_llm_routes={"appendix_a_5": routed},
                writer_output_dir=str(tmp_path),
                max_model_calls=1,
                max_total_tokens=5000,
            ),
        )
        assert result.status == "succeeded"
        assert default.calls == 0
        assert routed.calls == 1
        assert result.data["model_calls"] == 1
        assert result.data["accounted_tokens"] == 7
        assert result.data["model_usage"][0]["model"] == "low-cost-model"
        assert result.data["model_usage"][0]["usage_source"] == "provider"

    asyncio.run(run())



def test_chapter_writer_token_budget_blocks_before_model_invocation(tmp_path: Path) -> None:
    class CountingLLM:
        def __init__(self) -> None:
            self.calls = 0

        async def ainvoke(self, messages, config=None):  # noqa: ANN001
            self.calls += 1
            return SimpleNamespace(content='{"var_appendix_a_5": {"status": "ok"}}')

    async def run() -> None:
        llm = CountingLLM()
        result = await ChapterWritingService().write(
            ReportSession(thread_id="thread:budget", owner_user_id="user:budget"),
            ChapterWritingInput(
                report_plan=[{"id": "appendix_a_5", "title": "A.5"}],
                context_state=_cached_evidence_context(),
                generation_mode="with_llm",
                writer_llm=llm,
                writer_output_dir=str(tmp_path),
                max_total_tokens=1,
            ),
        )
        assert result.status == "failed"
        assert llm.calls == 0
        assert result.error_details["error_class"] == "ModelBudgetExceeded"

    asyncio.run(run())
