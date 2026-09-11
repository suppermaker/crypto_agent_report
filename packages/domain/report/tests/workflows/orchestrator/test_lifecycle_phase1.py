from __future__ import annotations

import asyncio
import importlib.util
import os
import platform
from pathlib import Path

import pytest

from crypto_agent_domain.report.tools.core import DefaultOrchestratorContextProvider
from crypto_agent_domain.report.tools.sessions import FileSessionStore
from crypto_agent_domain.report.workflows.report_lifecycle.lifecycle import (
    ArtifactStatus,
    EditAction,
    ErrorCode,
    FileReportLifecycleStore,
    IntentKind,
    LifecycleError,
    MaterialRevision,
    OperationStatus,
    Permission,
    ReportArtifact,
    ReportOperation,
    ReportSession,
    SectionState,
    UserIntent,
    compute_content_hash,
    escape_key_component,
    generate_version_id,
    sanitize_error_details,
    validate_thread_id,
    validate_user_id,
)
from crypto_agent_domain.report.workflows.report_lifecycle.lifecycle.constants import OPERATION_LOG_TAIL_LIMIT
from crypto_agent_domain.report.domain.material_extraction import TextSource, content_hash
from crypto_agent_domain.report.workflows.report_lifecycle.nodes.session_nodes import load_session_node
from crypto_agent_domain.report.workflows.report_lifecycle.services.output_retention import cleanup_output_retention


def _intent() -> UserIntent:
    return UserIntent(
        intent=IntentKind.GENERATE_REPORT,
        edit_action=EditAction.NONE,
        confidence_score=1.0,
        confidence_reason="test",
    )


def _artifact(report_id: str = "report_a", version_id: str = "version_a", parent: str | None = None) -> ReportArtifact:
    return ReportArtifact(
        report_id=report_id,
        version_id=version_id,
        parent_version_id=parent,
        status=ArtifactStatus.REVIEWED,
        section_index={
            "chapter_1": SectionState(
                section_id="chapter_1",
                title="Chapter 1",
                content_ref="writer/chapter_1",
                content_hash=compute_content_hash("chapter content"),
            )
        },
    )


def _operation(operation_id: str = "op_a") -> ReportOperation:
    return ReportOperation(operation_id=operation_id, intent=_intent(), status=OperationStatus.RUNNING)


def test_lifecycle_types_validate_schema() -> None:
    session = ReportSession(thread_id="thread-a", owner_user_id="user-a")

    assert session.sequence_number == 0
    assert session.owner_user_id == "user-a"
    assert ErrorCode.PUBLISH_CONFLICT.value == "publish_conflict"
    assert Permission.PUBLISH_VERSION.value == "publish_version"


def test_load_session_hydrates_active_material_revision_after_checkpoint_loss(tmp_path: Path) -> None:
    async def run() -> None:
        content = "系统名称为系统A。"
        source = TextSource(
            source_id="source-a",
            source_type="uploaded_file",
            source_ref="file-a",
            source_name="a.txt",
            content_hash=content_hash(content),
            content=content,
        )
        session = ReportSession(
            thread_id="thread-a",
            owner_user_id="user-a",
            active_material_revision=MaterialRevision(
                revision_id="revision-a",
                corpus_id="corpus-a",
                sources=[source],
                key_info={"系统名称": "系统A"},
            ),
        )
        store = FileReportLifecycleStore.from_root(tmp_path)
        await store.save_session(session, expected_sequence=0)

        result = await load_session_node(
            {},
            {
                "configurable": {
                    "thread_id": "thread-a",
                    "user_id": "user-a",
                    "lifecycle_root": str(tmp_path),
                    "lifecycle_root_roots": [str(tmp_path)],
                    "report_runtime_root": str(tmp_path),
                }
            },
        )

        assert result["material_revision_id"] == "revision-a"
        assert result["material_corpus_id"] == "corpus-a"
        assert result["material_text_sources"][0]["content"] == content
        assert result["key_info"] == {"系统名称": "系统A"}

    asyncio.run(run())


def test_lifecycle_gates_reject_placeholders_and_escape_keys() -> None:
    assert validate_thread_id("thread-a") == "thread-a"
    assert validate_user_id("user-a") == "user-a"
    assert validate_thread_id("ｔｈｒｅａｄ-a") == "thread-a"
    assert "/" not in escape_key_component("tenant/thread:a")
    assert escape_key_component("a/b") != escape_key_component("a%2Fb")

    with pytest.raises(LifecycleError) as thread_error:
        validate_thread_id("default_thread")
    assert thread_error.value.error_code == ErrorCode.INVALID_THREAD

    with pytest.raises(LifecycleError) as user_error:
        validate_user_id("anonymous")
    assert user_error.value.error_code == ErrorCode.PERMISSION_DENIED

    with pytest.raises(LifecycleError) as unauthenticated:
        validate_user_id("")
    assert unauthenticated.value.error_code == ErrorCode.UNAUTHENTICATED

    with pytest.raises(LifecycleError):
        validate_thread_id("thread\nid")

    with pytest.raises(ValueError):
        escape_key_component("name\tpart")

    with pytest.raises(ValueError):
        escape_key_component("./name")


def test_lifecycle_error_sanitizer_uses_whitelist_and_rejects_sensitive_values() -> None:
    all_allowed = {
        "tool_name": "writer",
        "provider": "local",
        "provider_error_code": "busy",
        "http_status": 503,
        "operation_id": "op-a",
        "resource_ref": "artifact-a",
        "attempt": 1,
        "section_id": "chapter_1",
        "evidence_id": "ev-a",
        "report_id": "report-a",
        "version_id": "version-a",
        "gate": "publish",
        "error_class": "Busy",
    }
    assert sanitize_error_details(all_allowed) == all_allowed

    with pytest.raises(ValueError):
        sanitize_error_details({"api_key": "secret"})

    with pytest.raises(ValueError):
        sanitize_error_details({"provider_error_code": "Bearer abc"})

    sanitized = sanitize_error_details({"resource_ref": "report_lifecycle/thread-a/artifacts/report/version"})
    assert sanitized["resource_ref"].startswith("resource_ref:")
    assert "report_lifecycle" not in sanitized["resource_ref"]


def test_lifecycle_identity_flows_from_config_to_context() -> None:
    async def run() -> None:
        provider = DefaultOrchestratorContextProvider()
        context = await provider.build_context(
            {"configurable": {"thread_id": "thread-a", "user_id": "user-a"}},
            {},
        )
        session = ReportSession(thread_id=context.thread_id or "", owner_user_id=context.user_id or "")
        assert session.owner_user_id == "user-a"

    asyncio.run(run())


def test_lifecycle_store_save_load_and_atomic_publish(tmp_path: Path) -> None:
    async def run() -> None:
        store = FileReportLifecycleStore.from_root(tmp_path)
        session = await store.load_session("thread-a", "user-a")
        artifact = _artifact()
        result = await store.atomic_publish(session, artifact, _operation(), expected_sequence=0)

        assert result.status == "succeeded"
        loaded = await store.load_session("thread-a", "user-a")
        assert loaded.active_report_id == artifact.report_id
        assert loaded.active_version_id == artifact.version_id
        assert loaded.sequence_number == 1
        assert loaded.report_index[artifact.version_id].status == ArtifactStatus.PUBLISHED

        loaded_artifact = await store.load_artifact_index("thread-a", "user-a", artifact.report_id, artifact.version_id)
        assert loaded_artifact.version_id == artifact.version_id
        assert loaded_artifact.status == ArtifactStatus.PUBLISHED

    asyncio.run(run())


def test_lifecycle_store_saves_and_loads_evidence(tmp_path: Path) -> None:
    async def run() -> None:
        from crypto_agent_domain.report.workflows.report_lifecycle.lifecycle import EvidenceItem, EvidenceSourceType

        store = FileReportLifecycleStore.from_root(tmp_path)
        evidence = EvidenceItem(
            evidence_id="ev-a",
            source_type=EvidenceSourceType.USER_TEXT,
            source_ref="message",
            content_hash=compute_content_hash("evidence"),
            summary="summary",
        )
        session = ReportSession(thread_id="thread-a", owner_user_id="user-a")
        await store.atomic_upsert_evidence_batch(
            session,
            MaterialRevision(revision_id="revision-a", evidence_ids=["ev-a"]),
            [evidence],
        )
        loaded = await store.load_evidence("thread-a", "user-a", "ev-a")
        assert loaded == evidence

    asyncio.run(run())


def test_lifecycle_store_rejects_owner_mismatch(tmp_path: Path) -> None:
    async def run() -> None:
        store = FileReportLifecycleStore.from_root(tmp_path)
        session = await store.load_session("thread-a", "user-a")
        await store.save_session(session, expected_sequence=0)

        with pytest.raises(LifecycleError) as error:
            await store.load_session("thread-a", "user-b")
        assert error.value.error_code == ErrorCode.PERMISSION_DENIED

    asyncio.run(run())


def test_save_session_failure_does_not_mutate_input(tmp_path: Path) -> None:
    class FailingStore(FileSessionStore):
        async def save(self, key, data):  # noqa: ANN001
            raise OSError("disk full")

    async def run() -> None:
        store = FileReportLifecycleStore(FailingStore(tmp_path))
        session = ReportSession(thread_id="thread-a", owner_user_id="user-a")
        original = session.model_copy(deep=True)
        with pytest.raises(OSError):
            await store.save_session(session, expected_sequence=0)
        assert session == original

    asyncio.run(run())


def test_artifact_index_enforces_owner_permission(tmp_path: Path) -> None:
    async def run() -> None:
        store = FileReportLifecycleStore.from_root(tmp_path)
        session = await store.load_session("thread-a", "user-a")
        result = await store.atomic_publish(session, _artifact(), _operation(), expected_sequence=0)
        assert result.status == "succeeded"

        with pytest.raises(LifecycleError) as error:
            await store.load_artifact_index("thread-a", "user-b", "report_a", "version_a")
        assert error.value.error_code == ErrorCode.PERMISSION_DENIED

    asyncio.run(run())


def test_lifecycle_store_returns_publish_conflict_without_changing_active_version(tmp_path: Path) -> None:
    async def run() -> None:
        store = FileReportLifecycleStore.from_root(tmp_path)
        session = await store.load_session("thread-a", "user-a")
        first = await store.atomic_publish(session, _artifact(version_id="version_a"), _operation("op_a"), expected_sequence=0)
        second = await store.atomic_publish(
            session,
            _artifact(version_id="version_b", parent="version_a"),
            _operation("op_b"),
            expected_sequence=0,
        )

        loaded = await store.load_session("thread-a", "user-a")
        assert first.status == "succeeded"
        assert second.status == "failed"
        assert second.error_code == ErrorCode.PUBLISH_CONFLICT
        assert loaded.active_version_id == "version_a"
        assert loaded.sequence_number == 1

    asyncio.run(run())


def test_publish_commit_failure_exposes_no_partial_version(tmp_path: Path) -> None:
    class CommitFailingStore(FileSessionStore):
        async def save(self, key, data):  # noqa: ANN001
            if key.endswith("/session"):
                raise OSError("commit failed")
            await super().save(key, data)

    async def run() -> None:
        store = FileReportLifecycleStore(CommitFailingStore(tmp_path))
        session = ReportSession(thread_id="thread-a", owner_user_id="user-a")
        with pytest.raises(OSError):
            await store.atomic_publish(session, _artifact(), _operation(), expected_sequence=0)

        loaded = await store.load_session("thread-a", "user-a")
        assert loaded.active_version_id is None
        with pytest.raises(LifecycleError):
            await store.load_artifact_index("thread-a", "user-a", "report_a", "version_a")

    asyncio.run(run())


def test_lifecycle_concurrency_allows_one_publish_for_same_sequence(tmp_path: Path) -> None:
    if os.name != "posix" or platform.system() != "Linux":
        pytest.skip("File lifecycle concurrency contract is Linux/POSIX-only.")

    async def run() -> None:
        store = FileReportLifecycleStore.from_root(tmp_path)
        session = await store.load_session("thread-a", "user-a")
        barrier = asyncio.Barrier(2)

        async def publish(version_id: str, operation_id: str):
            await barrier.wait()
            return await store.atomic_publish(session, _artifact(version_id=version_id), _operation(operation_id), expected_sequence=0)

        results = await asyncio.gather(
            publish("version_a", "op_a"),
            publish("version_b", "op_b"),
        )

        assert sorted(result.status for result in results) == ["failed", "succeeded"]
        assert [result.error_code for result in results].count(ErrorCode.PUBLISH_CONFLICT) == 1

    asyncio.run(run())


def test_lifecycle_version_chain_rules(tmp_path: Path) -> None:
    store = FileReportLifecycleStore.from_root(tmp_path)
    session = ReportSession(
        thread_id="thread-a",
        owner_user_id="user-a",
        report_index={"version_a": _artifact(version_id="version_a")},
    )

    store.validate_version_chain(session, _artifact(version_id="version_b", parent="version_a"))

    with pytest.raises(LifecycleError) as duplicate:
        store.validate_version_chain(session, _artifact(version_id="version_a"))
    assert duplicate.value.error_code == ErrorCode.VERSION_CHAIN_INVALID

    with pytest.raises(LifecycleError):
        store.validate_version_chain(session, _artifact(version_id="version_c", parent="missing"))

    cyclic = ReportSession(
        thread_id="thread-a",
        owner_user_id="user-a",
        report_index={
            "version_a": _artifact(version_id="version_a", parent="version_b"),
            "version_b": _artifact(version_id="version_b", parent="version_a"),
        },
    )
    with pytest.raises(LifecycleError):
        store.validate_version_chain(cyclic, _artifact(version_id="version_c", parent="version_a"))


def test_lifecycle_version_id_is_derived_from_sequence_and_hash() -> None:
    content_hash = compute_content_hash({"b": 2, "a": 1})
    assert content_hash == compute_content_hash({"a": 1, "b": 2})
    assert generate_version_id("report_a", 7, content_hash).startswith("report_a_v00000007_")


def test_lifecycle_retention_keeps_operation_objects(tmp_path: Path) -> None:
    async def run() -> None:
        store = FileReportLifecycleStore.from_root(tmp_path)
        session = await store.load_session("thread-a", "user-a")
        for index in range(OPERATION_LOG_TAIL_LIMIT + 3):
            current = await store.load_session("thread-a", "user-a")
            artifact = _artifact(
                version_id=f"version_{index}",
                parent=current.active_version_id,
            )
            result = await store.atomic_publish(
                current,
                artifact,
                _operation(f"op_{index}"),
                expected_sequence=current.sequence_number,
            )
            assert result.status == "succeeded"

        loaded = await store.load_session("thread-a", "user-a")
        assert len(loaded.operation_log_tail) == OPERATION_LOG_TAIL_LIMIT
        assert loaded.operation_count == OPERATION_LOG_TAIL_LIMIT + 3
        assert "op_0" in loaded.operation_index

    asyncio.run(run())


def test_output_retention_never_deletes_lifecycle_sessions(tmp_path: Path) -> None:
    lifecycle = tmp_path / "lifecycle" / "report_lifecycle"
    for index in range(7):
        path = lifecycle / f"thread-{index}" / "session.json"
        path.parent.mkdir(parents=True)
        path.write_text("{}", encoding="utf-8")
    output = tmp_path / "writer"
    output.mkdir()
    for index in range(7):
        (output / f"artifact-{index}.json").write_text("{}", encoding="utf-8")

    cleanup_output_retention(tmp_path, keep=5)

    assert len(list(lifecycle.glob("*/session.json"))) == 7
    assert len(list(output.glob("*.json"))) == 5


def test_publish_rejects_missing_local_historical_artifact_source(tmp_path: Path) -> None:
    async def run() -> None:
        store = FileReportLifecycleStore.from_root(tmp_path / "store")
        session = ReportSession(thread_id="thread-a", owner_user_id="user-a")
        artifact = _artifact().model_copy(update={"writer_artifact_ref": str(tmp_path / "missing.json")})
        with pytest.raises(FileNotFoundError, match="published artifact source does not exist"):
            await store.atomic_publish(session, artifact, _operation(), expected_sequence=0)

    asyncio.run(run())


def test_pydantic_contract_draft_cannot_be_imported_as_runtime_code() -> None:
    root = next(parent for parent in Path(__file__).resolve().parents if (parent / "packages/domain/report/src").exists())
    path = root / (
        "packages/domain/report/docs/legacy/orchestrator/"
        "系统工程方案/05_Pydantic接口定义.py"
    )
    spec = importlib.util.spec_from_file_location("orchestrator_lifecycle_contract_draft", path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    with pytest.raises(ImportError):
        spec.loader.exec_module(module)
