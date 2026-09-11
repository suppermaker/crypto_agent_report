from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from crypto_agent_domain.report.workflows.report_lifecycle.lifecycle import (
    EvidenceItem,
    EvidenceSourceType,
    FileReportLifecycleStore,
    MaterialRevision,
    ReportSession,
    compute_content_hash,
)


def _evidence(
    evidence_id: str,
    source_ref: str,
    content: str = "same content",
    *,
    corpus_id: str | None = None,
) -> EvidenceItem:
    return EvidenceItem(
        evidence_id=evidence_id,
        source_type=EvidenceSourceType.UPLOADED_FILE,
        source_ref=source_ref,
        content_hash=compute_content_hash(content),
        corpus_id=corpus_id,
        summary=content,
    )


def _revision(revision_id: str, evidence: list[EvidenceItem], corpus_id: str | None = None) -> MaterialRevision:
    return MaterialRevision(
        revision_id=revision_id,
        corpus_id=corpus_id,
        evidence_ids=[item.evidence_id for item in evidence],
    )


def test_atomic_evidence_batch_preserves_same_content_from_distinct_sources(tmp_path: Path) -> None:
    async def run() -> None:
        store = FileReportLifecycleStore.from_root(tmp_path)
        session = ReportSession(thread_id="thread-a", owner_user_id="user-a")

        evidence = [_evidence("ev-a", "file-a"), _evidence("ev-b", "file-b")]
        new_ids, duplicate_ids, _ = await store.atomic_upsert_evidence_batch(
            session, _revision("revision-a", evidence), evidence
        )

        loaded = await store.load_session("thread-a", "user-a")
        assert new_ids == ["ev-a", "ev-b"]
        assert duplicate_ids == []
        assert set(loaded.evidence_index) == {"ev-a", "ev-b"}

    asyncio.run(run())


def test_atomic_evidence_batch_deduplicates_identical_source_identity(tmp_path: Path) -> None:
    async def run() -> None:
        store = FileReportLifecycleStore.from_root(tmp_path)
        session = ReportSession(thread_id="thread-a", owner_user_id="user-a")

        evidence = [_evidence("ev-a", "file-a")]
        new_ids, duplicate_ids, updated = await store.atomic_upsert_evidence_batch(
            session, _revision("revision-a", evidence), evidence
        )
        session.sequence_number = updated.sequence_number
        repeated = [_evidence("ev-a", "file-a")]
        second_new, second_duplicates, _ = await store.atomic_upsert_evidence_batch(
            session, _revision("revision-b", repeated), repeated
        )

        loaded = await store.load_session("thread-a", "user-a")
        assert new_ids == ["ev-a"]
        assert duplicate_ids == []
        assert second_new == []
        assert second_duplicates == ["ev-a"]
        assert set(loaded.evidence_index) == {"ev-a"}

    asyncio.run(run())


def test_atomic_evidence_batch_versions_same_source_by_corpus(tmp_path: Path) -> None:
    async def run() -> None:
        store = FileReportLifecycleStore.from_root(tmp_path)
        session = ReportSession(thread_id="thread-a", owner_user_id="user-a")

        first_evidence = [_evidence("ev-corpus-a", "file-a", corpus_id="corpus-a")]
        first_new, _, updated = await store.atomic_upsert_evidence_batch(
            session, _revision("revision-a", first_evidence, "corpus-a"), first_evidence
        )
        session.sequence_number = updated.sequence_number
        second_evidence = [_evidence("ev-corpus-b", "file-a", corpus_id="corpus-b")]
        second_new, second_duplicates, _ = await store.atomic_upsert_evidence_batch(
            session, _revision("revision-b", second_evidence, "corpus-b"), second_evidence
        )

        loaded = await store.load_session("thread-a", "user-a")
        assert first_new == ["ev-corpus-a"]
        assert second_new == ["ev-corpus-b"]
        assert second_duplicates == []
        assert set(loaded.evidence_index) == {"ev-corpus-a", "ev-corpus-b"}

    asyncio.run(run())


def test_historical_evidence_remains_loadable_after_new_revision(tmp_path: Path) -> None:
    async def run() -> None:
        store = FileReportLifecycleStore.from_root(tmp_path)
        session = ReportSession(thread_id="thread-a", owner_user_id="user-a")
        first = _evidence("ev-old", "file-old", corpus_id="corpus-old")
        _, _, updated = await store.atomic_upsert_evidence_batch(
            session,
            _revision("revision-old", [first], "corpus-old"),
            [first],
        )
        session.sequence_number = updated.sequence_number
        second = _evidence("ev-new", "file-new", corpus_id="corpus-new")
        await store.atomic_upsert_evidence_batch(
            session,
            _revision("revision-new", [second], "corpus-new"),
            [second],
        )

        assert await store.load_evidence("thread-a", "user-a", "ev-old") == first
        assert await store.load_evidence("thread-a", "user-a", "ev-new") == second

    asyncio.run(run())


def test_atomic_evidence_batch_does_not_activate_session_when_artifact_write_fails(
    tmp_path: Path,
) -> None:
    async def run() -> None:
        store = FileReportLifecycleStore.from_root(tmp_path)
        session = ReportSession(thread_id="thread-a", owner_user_id="user-a")
        original_save = store.session_store.save
        evidence_writes = 0

        async def failing_save(key: str, data: dict[str, object]) -> None:
            nonlocal evidence_writes
            if "/material_revisions/" in key:
                evidence_writes += 1
                if evidence_writes == 1:
                    raise OSError("injected artifact write failure")
            await original_save(key, data)

        store.session_store.save = failing_save  # type: ignore[method-assign]

        with pytest.raises(OSError, match="injected artifact write failure"):
            evidence = [_evidence("ev-a", "file-a"), _evidence("ev-b", "file-b")]
            await store.atomic_upsert_evidence_batch(
                session, _revision("revision-a", evidence), evidence
            )

        loaded = await store.load_session("thread-a", "user-a")
        assert loaded.evidence_index == {}

    asyncio.run(run())


def test_duplicate_revision_rejects_a_different_batch(tmp_path: Path) -> None:
    async def run() -> None:
        store = FileReportLifecycleStore.from_root(tmp_path)
        session = ReportSession(thread_id="thread-a", owner_user_id="user-a")
        first = [_evidence("ev-a", "file-a")]
        _, _, updated = await store.atomic_upsert_evidence_batch(
            session, _revision("revision-a", first), first
        )
        session.sequence_number = updated.sequence_number
        different = [_evidence("ev-b", "file-b")]

        with pytest.raises(ValueError, match="evidence_ids"):
            await store.atomic_upsert_evidence_batch(
                session, _revision("revision-a", first), different
            )

    asyncio.run(run())
