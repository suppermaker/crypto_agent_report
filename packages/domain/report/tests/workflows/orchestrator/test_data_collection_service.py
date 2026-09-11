from __future__ import annotations

import asyncio

from crypto_agent_domain.report.workflows.report_lifecycle.lifecycle import FileReportLifecycleStore
from crypto_agent_domain.report.workflows.report_lifecycle.lifecycle import MaterialRevision, ReportSession
from crypto_agent_domain.report.workflows.report_lifecycle.nodes.material_nodes import sync_collected_info_node
from crypto_agent_domain.report.workflows.report_lifecycle.services.data_collection import (
    DataCollectionInput,
    DataCollectionService,
)


class _Response:
    status_code = 200

    def __init__(self, payload):
        self._payload = payload

    def json(self):
        return self._payload


class _EmptyOnlineClient:
    async def get(self, url: str):
        _ = url
        return _Response({"data": {}})


class _BusinessFailureClient:
    async def post(self, url: str, json):  # noqa: ANN001
        _ = url, json
        return _Response({"success": False, "message": "failed"})


class _AtomicSaveClient:
    def __init__(self) -> None:
        self.calls = []

    async def post(self, url: str, json):  # noqa: ANN001
        self.calls.append((url, json))
        return _Response({"success": True})


class _StaleOnlineClient:
    async def get(self, url: str):
        if "reportContent" in url:
            return _Response({
                "materialRevisionId": "revision-a",
                "data": {"section_1_1": {"系统名称": "系统A"}},
            })
        return _Response({"materialRevisionId": "revision-a", "data": {}})


class _MixedRevisionOnlineClient:
    async def get(self, url: str):
        if "reportContent" in url:
            return _Response({
                "materialRevisionId": "revision-b",
                "data": {"section_1_1": {"系统名称": "系统B"}},
            })
        return _Response({
            "materialRevisionId": "revision-a",
            "data": {"aUnitName": "旧单位"},
        })


def test_data_collection_loads_persisted_session_snapshot_when_online_is_empty() -> None:
    async def run() -> None:
        session = ReportSession(
            thread_id="thread-a",
            owner_user_id="user-a",
            collection_snapshot={
                "collection_source": "online",
                "key_info_chapter": {"测评基本信息": {"被测单位模块的单位名称": "被测单位A"}},
                "key_info": {"被测单位模块的单位名称": "被测单位A"},
                "core_info": {},
                "system_key_info_chapter2": {},
                "material_corpus_id": "corpus-a",
                "material_evidence_ids": ["ev-a"],
                "collection_url": "http://example.local/collection",
            },
        )

        result = await DataCollectionService(http_client=_EmptyOnlineClient()).load_for_generation(
            session,
            DataCollectionInput(online_edit_base_api="http://example.local/api"),
        )

        assert result.status == "succeeded"
        assert result.gate_results[0].message == "session collection snapshot loaded"
        assert result.data["key_info"]["被测单位模块的单位名称"] == "被测单位A"
        assert result.data["collection_url"] == "http://example.local/collection"
        assert result.data["material_corpus_id"] == "corpus-a"
        assert result.data["material_evidence_ids"] == ["ev-a"]

    asyncio.run(run())


def test_data_collection_save_fails_on_business_error_response() -> None:
    async def run() -> None:
        result = await DataCollectionService(http_client=_BusinessFailureClient()).save_extracted(
            ReportSession(thread_id="thread-a", owner_user_id="user-a"),
            DataCollectionInput(
                online_edit_base_api="http://example.local/api",
                key_info={"系统名称": "系统A"},
            ),
        )

        assert result.status == "failed"
        assert result.error_code == "external_service_failed"

    asyncio.run(run())


def test_data_collection_synchronizes_both_resources_in_one_atomic_request() -> None:
    async def run() -> None:
        client = _AtomicSaveClient()
        result = await DataCollectionService(http_client=client).save_extracted(
            ReportSession(thread_id="thread-a", owner_user_id="user-a"),
            DataCollectionInput(
                online_edit_base_api="http://example.local/api",
                material_revision_id="revision-a",
                key_info={"系统名称": "系统A"},
                core_info={"aUnitName": "单位A"},
            ),
        )

        assert result.status == "succeeded"
        assert len(client.calls) == 1
        url, body = client.calls[0]
        assert url.endswith("/collection/saveAtomic")
        assert body["report"]["mapData"]
        assert body["measured"]["aUnitName"] == "单位A"
        assert body["transactionKey"].endswith(":revision-a")

    asyncio.run(run())


def test_stale_collection_snapshot_is_not_loaded_for_a_new_material_revision() -> None:
    async def run() -> None:
        session = ReportSession(
            thread_id="thread-a",
            owner_user_id="user-a",
            active_material_revision=MaterialRevision(
                revision_id="revision-b",
                key_info={"系统名称": "系统B"},
            ),
            collection_snapshot={
                "material_revision_id": "revision-a",
                "key_info": {"系统名称": "系统A"},
            },
        )

        result = await DataCollectionService().load_for_generation(session, DataCollectionInput())

        assert result.status == "succeeded"
        assert result.data["key_info"]["系统名称"] == "系统B"
        assert result.data["material_revision_id"] == "revision-b"

    asyncio.run(run())


def test_stale_online_collection_is_not_rebound_to_active_revision() -> None:
    async def run() -> None:
        session = ReportSession(
            thread_id="thread-a",
            owner_user_id="user-a",
            active_material_revision=MaterialRevision(
                revision_id="revision-b",
                key_info={"系统名称": "系统B"},
            ),
        )

        result = await DataCollectionService(http_client=_StaleOnlineClient()).load_for_generation(
            session,
            DataCollectionInput(online_edit_base_api="http://example.local/api"),
        )

        assert result.status == "succeeded"
        assert result.data["collection_source"] == "session"
        assert result.data["key_info"]["系统名称"] == "系统B"
        assert result.data["material_revision_id"] == "revision-b"

    asyncio.run(run())


def test_online_endpoints_must_report_the_same_active_revision() -> None:
    async def run() -> None:
        session = ReportSession(
            thread_id="thread-a",
            owner_user_id="user-a",
            active_material_revision=MaterialRevision(
                revision_id="revision-b",
                key_info={"系统名称": "系统B"},
                core_info={"aUnitName": "新单位"},
            ),
        )

        result = await DataCollectionService(
            http_client=_MixedRevisionOnlineClient()
        ).load_for_generation(
            session,
            DataCollectionInput(online_edit_base_api="http://example.local/api"),
        )

        assert result.data["collection_source"] == "session"
        assert result.data["core_info"] == {"aUnitName": "新单位"}

    asyncio.run(run())


def test_sync_collected_info_keeps_local_snapshot_when_online_sync_fails(tmp_path) -> None:  # noqa: ANN001
    async def run() -> None:
        session = ReportSession(thread_id="thread-a", owner_user_id="user-a")
        store = FileReportLifecycleStore.from_root(tmp_path / "lifecycle")
        await store.save_session(session, expected_sequence=0)

        result = await sync_collected_info_node(
            {
                "report_session": session,
                "key_info": {"系统名称": "系统A"},
                "core_info": {},
                "system_key_info_chapter2": {},
                "material_ingestion_result": {"extracted_field_count": 1},
                "material_corpus_id": "corpus-a",
                "material_evidence_ids": ["ev-a"],
            },
            {
                "configurable": {
                    "lifecycle_root": str(tmp_path / "lifecycle"),
                    "lifecycle_root_roots": [str(tmp_path)],
                    "online_edit_base_api": "http://example.local/api",
                    "report_http_client": _BusinessFailureClient(),
                }
            },
        )

        assert result["lifecycle_status"] == "passed"
        assert result["key_info"]["系统名称"] == "系统A"
        assert "可直接回复" in result["final_message"]

        persisted = await store.load_session("thread-a", "user-a")
        assert persisted.collection_snapshot["collection_source"] == "session"
        assert persisted.collection_snapshot["key_info"]["系统名称"] == "系统A"
        assert persisted.collection_snapshot["material_corpus_id"] == "corpus-a"
        assert persisted.collection_snapshot["material_evidence_ids"] == ["ev-a"]

        loaded = await DataCollectionService(http_client=_EmptyOnlineClient()).load_for_generation(
            persisted,
            DataCollectionInput(online_edit_base_api="http://example.local/api"),
        )

        assert loaded.status == "succeeded"
        assert loaded.gate_results[0].message == "session collection snapshot loaded"
        assert loaded.data["key_info"]["系统名称"] == "系统A"

    asyncio.run(run())
