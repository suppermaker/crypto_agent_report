from __future__ import annotations

import asyncio

from langchain_core.messages import HumanMessage

from crypto_agent_domain.report.integrations import ReportHttpClient
from crypto_agent_domain.report.workflows.report_lifecycle.services.file_resolution import (
    UploadedFileResolutionInput,
    UploadedFileResolutionService,
)


class _Response:
    def __init__(self, status_code: int, data):
        self.status_code = status_code
        self._data = data

    def json(self):
        return self._data


def test_uploaded_file_resolution_service_resolves_data_content() -> None:
    calls = {}

    def request(method: str, url: str, **kwargs):
        calls["request"] = {"method": method, "url": url, **kwargs}
        return _Response(
            200,
            [
                {
                    "id": "file-a",
                    "name": "a.txt",
                    "data": {"content": "系统名称：系统A"},
                }
            ],
        )

    async def run() -> None:
        service = UploadedFileResolutionService(http_client=ReportHttpClient(request))
        result = await service.resolve(
            UploadedFileResolutionInput(
                messages=[
                    HumanMessage(
                        content='<openwebui_files>{"files": [{"id": "file-a", "filename": "a.txt"}]}</openwebui_files>'
                    )
                ],
                openwebui_base_api="http://openwebui",
                agent_secret="secret",
            )
        )

        assert result.current_files == [{"id": "file-a", "filename": "a.txt"}]
        assert result.resolved_files[0]["data"]["content"] == "系统名称：系统A"
        assert result.resolved_files[0]["content"] == "系统名称：系统A"
        assert calls["request"]["params"] == {"ids": ["file-a"]}

    asyncio.run(run())


def test_uploaded_file_resolution_service_ignores_prior_turn_attachment_blocks() -> None:
    async def run() -> None:
        result = await UploadedFileResolutionService().resolve(
            UploadedFileResolutionInput(
                messages=[
                    HumanMessage(
                        content='<openwebui_files>{"files": [{"id": "file-a", "filename": "a.txt"}]}</openwebui_files>'
                    ),
                    HumanMessage(content="确认生成密测报告正文"),
                ],
                openwebui_base_api="http://openwebui",
                agent_secret="secret",
            )
        )

        assert result.current_files == []
        assert result.resolved_files == []
        assert result.issues == []

    asyncio.run(run())


def test_uploaded_file_resolution_service_reads_current_system_attachment_block() -> None:
    def request(method: str, url: str, **kwargs):
        return _Response(200, [{"id": "file-a", "name": "a.txt", "data": {}}])

    async def run() -> None:
        result = await UploadedFileResolutionService(http_client=ReportHttpClient(request)).resolve(
            UploadedFileResolutionInput(
                messages=[
                    HumanMessage(content=""),
                    {"role": "system", "content": '<openwebui_files>{"files": [{"id": "file-a", "filename": "a.txt"}]}</openwebui_files>'},
                ],
                openwebui_base_api="http://openwebui",
                agent_secret="secret",
            )
        )

        assert result.current_files == [{"id": "file-a", "filename": "a.txt"}]

    asyncio.run(run())


def test_uploaded_file_resolution_service_reads_additional_kwargs_files() -> None:
    def request(method: str, url: str, **kwargs):
        return _Response(200, [{"id": "file-a", "name": "a.txt", "data": {}}])

    async def run() -> None:
        result = await UploadedFileResolutionService(http_client=ReportHttpClient(request)).resolve(
            UploadedFileResolutionInput(
                messages=[
                    HumanMessage(
                        content="",
                        additional_kwargs={"files": [{"id": "file-a", "name": "a.txt"}]},
                    )
                ],
                openwebui_base_api="http://openwebui",
                agent_secret="secret",
            )
        )

        assert result.current_files == [{"id": "file-a", "filename": "a.txt", "name": "a.txt", "data": {}}]

    asyncio.run(run())


def test_uploaded_file_resolution_service_reports_missing_config() -> None:
    async def run() -> None:
        result = await UploadedFileResolutionService().resolve(
            UploadedFileResolutionInput(
                messages=[{"role": "user", "content": [{"type": "file", "id": "file-a", "name": "a.txt"}]}],
            )
        )

        assert result.current_files
        assert result.resolved_files == []
        assert result.issues[0]["stage"] == "file_resolution"
        assert "OPENWEBUI_BASE_API" in result.issues[0]["message"]

    asyncio.run(run())


def test_uploaded_file_resolution_service_skips_already_resolved_file() -> None:
    def request(method: str, url: str, **kwargs):
        raise AssertionError("already resolved files must not call file API")

    async def run() -> None:
        service = UploadedFileResolutionService(http_client=ReportHttpClient(request))
        result = await service.resolve(
            UploadedFileResolutionInput(
                messages=[{"role": "user", "content": [{"type": "file", "id": "file-a", "name": "a.txt"}]}],
                existing_resolved_files=[{"id": "file-a", "filename": "a.txt", "data": {"content": "已解析正文"}}],
                openwebui_base_api="http://openwebui",
                agent_secret="secret",
            )
        )

        assert result.resolved_files[0]["data"]["content"] == "已解析正文"
        assert result.issues == []

    asyncio.run(run())


def test_uploaded_file_resolution_service_resolves_explicit_current_files() -> None:
    calls = {}

    def request(method: str, url: str, **kwargs):
        calls["request"] = {"method": method, "url": url, **kwargs}
        return _Response(
            200,
            [
                {
                    "id": "file-a",
                    "name": "a.docx",
                    "data": {"content": "系统名称：系统A"},
                }
            ],
        )

    async def run() -> None:
        service = UploadedFileResolutionService(http_client=ReportHttpClient(request))
        result = await service.resolve(
            UploadedFileResolutionInput(
                messages=[HumanMessage(content="生成报告")],
                file_list=[{"id": "file-a", "filename": "a.docx"}],
                current_files=[{"id": "file-a", "filename": "a.docx"}],
                openwebui_base_api="http://openwebui",
                agent_secret="secret",
            )
        )

        assert result.current_files == [{"id": "file-a", "filename": "a.docx", "name": "a.docx", "data": {}}]
        assert result.resolved_files[0]["data"]["content"] == "系统名称：系统A"
        assert calls["request"]["params"] == {"ids": ["file-a"]}

    asyncio.run(run())


def test_uploaded_file_resolution_service_normalizes_file_name_and_file_content() -> None:
    def request(method: str, url: str, **kwargs):
        raise AssertionError("resolved file_content must not call file API")

    async def run() -> None:
        service = UploadedFileResolutionService(http_client=ReportHttpClient(request))
        result = await service.resolve(
            UploadedFileResolutionInput(
                current_files=[{"file_name": "1、密测过程信息.docx", "file_content": "系统名称：系统A"}],
                existing_resolved_files=[{"file_name": "1、密测过程信息.docx", "file_content": "系统名称：系统A"}],
                openwebui_base_api="http://openwebui",
                agent_secret="secret",
            )
        )

        assert result.current_files == [
            {"filename": "1、密测过程信息.docx", "name": "1、密测过程信息.docx", "content": "系统名称：系统A", "data": {"content": "系统名称：系统A"}}
        ]
        assert result.resolved_files[0]["filename"] == "1、密测过程信息.docx"
        assert result.resolved_files[0]["data"]["content"] == "系统名称：系统A"
        assert result.issues == []

    asyncio.run(run())
