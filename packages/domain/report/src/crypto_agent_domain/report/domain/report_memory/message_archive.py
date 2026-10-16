from __future__ import annotations

import hashlib
import json
import logging
from datetime import UTC, datetime
from typing import Any, Awaitable, Callable, Protocol

from pydantic import BaseModel, Field

LOGGER = logging.getLogger(__name__)


class ArchiveStore(Protocol):
    async def load(self, key: str) -> dict[str, Any]: ...
    async def save(self, key: str, data: dict[str, Any]) -> None: ...
    async def update(self, key: str, updater: Callable[[dict[str, Any]], dict[str, Any]]) -> dict[str, Any]: ...


class ArchivedMessageEvent(BaseModel):
    event_id: str
    sequence: int
    message_id: str
    role: str
    content: Any
    content_hash: str
    previous_event_id: str | None = None
    created_at: str


class StructuredConversationSummary(BaseModel):
    summary_id: str
    source_event_ids: list[str] = Field(default_factory=list)
    covered_until_event_id: str
    covered_until_sequence: int
    confirmed_facts: list[str] = Field(default_factory=list)
    decisions: list[str] = Field(default_factory=list)
    preferences: list[str] = Field(default_factory=list)
    constraints: list[str] = Field(default_factory=list)
    open_questions: list[str] = Field(default_factory=list)
    rejected_assumptions: list[str] = Field(default_factory=list)
    artifact_refs: list[str] = Field(default_factory=list)
    created_at: str

    def render_context(self) -> str:
        sections = []
        for title, values in (
            ("已确认事实", self.confirmed_facts),
            ("决策", self.decisions),
            ("偏好", self.preferences),
            ("约束", self.constraints),
            ("未解决问题", self.open_questions),
            ("已否定假设", self.rejected_assumptions),
            ("工件引用", self.artifact_refs),
        ):
            if values:
                sections.append(f"### {title}\n" + "\n".join(f"- {value}" for value in values))
        return "## 对话记忆摘要\n" + "\n\n".join(sections) if sections else ""


class GeneratedConversationSummary(BaseModel):
    """Model-owned fields; identifiers and watermarks are assigned by storage."""

    confirmed_facts: list[str] = Field(default_factory=list)
    decisions: list[str] = Field(default_factory=list)
    preferences: list[str] = Field(default_factory=list)
    constraints: list[str] = Field(default_factory=list)
    open_questions: list[str] = Field(default_factory=list)
    rejected_assumptions: list[str] = Field(default_factory=list)
    artifact_refs: list[str] = Field(default_factory=list)


class MessageArchiveState(BaseModel):
    next_sequence: int = 1
    event_ids: list[str] = Field(default_factory=list)
    last_archived_event_id: str | None = None
    summary_watermark_sequence: int = 0
    archived_messages: dict[str, str] = Field(default_factory=dict)
    events: dict[str, ArchivedMessageEvent] = Field(default_factory=dict)
    summary_watermark_event_id: str | None = None


class SummaryGenerator(Protocol):
    """Injectable model boundary; the archive never constructs an LLM itself."""

    async def generate(
        self,
        events: list[ArchivedMessageEvent],
        previous: StructuredConversationSummary | None,
    ) -> StructuredConversationSummary | dict[str, Any]: ...


class CallableSummaryGenerator:
    """Adapter used by integrations and tests to inject an async summarizer."""

    def __init__(self, callback: Callable[..., Awaitable[Any]]) -> None:
        self._callback = callback

    async def generate(
        self,
        events: list[ArchivedMessageEvent],
        previous: StructuredConversationSummary | None,
    ) -> StructuredConversationSummary | dict[str, Any]:
        return await self._callback(events, previous)


class MessageArchiveService:
    def __init__(self, store: ArchiveStore) -> None:
        self.store = store

    def _root(self, namespace_id: str) -> str:
        if not namespace_id:
            raise ValueError("namespace_id is required")
        return f"report_memory/{namespace_id}/message_archive"

    async def archive(self, namespace_id: str, messages: list[Any]) -> list[ArchivedMessageEvent]:
        root = self._root(namespace_id)
        archived: list[ArchivedMessageEvent] = []
        for message in messages:
            message_id = getattr(message, "id", None) or (
                message.get("id") if isinstance(message, dict) else None
            )
            if message_id is None or not str(message_id).strip():
                raise ValueError("archived messages require stable message IDs")
            envelope = {
                "message_id": str(message_id),
                "role": str(getattr(message, "type", None) or (message.get("role") if isinstance(message, dict) else "unknown")),
                "content": getattr(message, "content", None) if not isinstance(message, dict) else message.get("content"),
                "tool_call_id": getattr(message, "tool_call_id", None) if not isinstance(message, dict) else message.get("tool_call_id"),
                "name": getattr(message, "name", None) if not isinstance(message, dict) else message.get("name"),
                "status": getattr(message, "status", None) if not isinstance(message, dict) else message.get("status"),
            }
            canonical = json.dumps(envelope, ensure_ascii=False, sort_keys=True, default=str, separators=(",", ":"))
            content_hash = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
            result: dict[str, Any] = {}
            def append(payload: dict[str, Any]) -> dict[str, Any]:
                state = MessageArchiveState.model_validate(payload) if payload else MessageArchiveState()
                existing_hash = state.archived_messages.get(envelope["message_id"])
                if existing_hash is not None:
                    if existing_hash != content_hash:
                        raise ValueError(
                            f"message_id already archived with different content: {envelope['message_id']}"
                        )
                    existing_event = next(
                        (
                            state.events[event_id]
                            for event_id in state.event_ids
                            if state.events[event_id].message_id == envelope["message_id"]
                        ),
                        None,
                    )
                    if existing_event is None:
                        raise ValueError("archive state is missing an indexed event")
                    result["event"] = existing_event
                    result["existing"] = True
                    return state.model_dump(mode="json")
                event_id = hashlib.sha256(
                    f"{namespace_id}:{state.next_sequence}:{content_hash}".encode("utf-8")
                ).hexdigest()[:32]
                event = ArchivedMessageEvent(
                    event_id=event_id,
                    sequence=state.next_sequence,
                    message_id=envelope["message_id"],
                    role=envelope["role"],
                    content=envelope,
                    content_hash=content_hash,
                    previous_event_id=state.last_archived_event_id,
                    created_at=datetime.now(UTC).isoformat(),
                )
                state.event_ids.append(event_id)
                state.events[event_id] = event
                state.last_archived_event_id = event_id
                state.next_sequence += 1
                state.archived_messages[envelope["message_id"]] = content_hash
                result["event"] = event
                result["existing"] = False
                return state.model_dump(mode="json")
            await self.store.update(f"{root}/state", append)
            event = result["event"]
            # Per-event files are derived mirrors; authority is the atomically updated state file.
            await self.store.save(f"{root}/events/{event.event_id}", event.model_dump(mode="json"))
            if not result["existing"]:
                archived.append(event)
        return archived

    async def pending_events(self, namespace_id: str) -> list[ArchivedMessageEvent]:
        """Return events after the committed summary watermark in sequence order."""
        root = self._root(namespace_id)
        payload = await self.store.load(f"{root}/state")
        if not payload:
            return []
        state = MessageArchiveState.model_validate(payload)
        return [
            state.events[event_id]
            for event_id in state.event_ids
            if state.events[event_id].sequence > state.summary_watermark_sequence
        ]

    async def generate_and_commit_summary(
        self,
        namespace_id: str,
        generator: SummaryGenerator,
        *,
        min_events: int = 1,
        retain_events: int = 0,
        object_store: Any | None = None,
        artifact_namespace: Any | None = None,
        artifact_manifest_store: ArchiveStore | None = None,
    ) -> tuple[StructuredConversationSummary | None, list[str]]:
        """Generate, durably commit, then return covered message IDs for compaction."""
        if min_events < 1:
            raise ValueError("min_events must be positive")
        if retain_events < 0:
            raise ValueError("retain_events cannot be negative")
        pending = await self.pending_events(namespace_id)
        if len(pending) < min_events:
            return None, []
        events = pending[:-retain_events] if retain_events else pending
        if not events:
            return None, []
        if any(not event.message_id.strip() for event in events):
            raise ValueError("cannot compact messages without stable LangGraph message IDs")
        previous = await self.latest_summary(namespace_id)
        generated = await generator.generate(events, previous)
        summary = self._normalise_generated_summary(generated, events)
        if object_store is not None:
            if artifact_namespace is None or artifact_manifest_store is None:
                raise ValueError("artifact namespace and manifest store are required with object_store")
            import asyncio
            from .artifacts import ReportMemoryArtifactStore

            artifact_store = ReportMemoryArtifactStore(object_store)
            ref = await asyncio.to_thread(
                artifact_store.put_json,
                artifact_namespace,
                "conversation-summaries",
                summary.model_dump(mode="json"),
            )
            manifest = artifact_store.build_manifest(
                artifact_namespace, "conversation-summaries", ref
            )
            manifest_payload = manifest.to_dict()

            def save_manifest(payload: dict[str, Any]) -> dict[str, Any]:
                if payload and payload != manifest_payload:
                    raise ValueError("summary artifact manifest conflicts with existing content")
                return manifest_payload

            await artifact_manifest_store.update(
                f"report_memory/{namespace_id}/artifacts/{manifest.artifact_id}",
                save_manifest,
            )
            summary = summary.model_copy(
                update={"artifact_refs": [*summary.artifact_refs, manifest.artifact_id]}
            )
        target = events[-1]
        await self.commit_summary(
            namespace_id,
            expected_sequence=target.sequence,
            target_event_id=target.event_id,
            summary_id=summary.summary_id,
            summary=summary.model_dump(mode="json"),
        )
        removed_ids = [event.message_id for event in events]
        LOGGER.info(
            "message summary committed namespace=%s target_sequence=%s removed_messages=%s",
            namespace_id,
            target.sequence,
            len(removed_ids),
        )
        return summary, removed_ids

    @staticmethod
    def _normalise_generated_summary(
        generated: StructuredConversationSummary | dict[str, Any],
        events: list[ArchivedMessageEvent],
    ) -> StructuredConversationSummary:
        if isinstance(generated, StructuredConversationSummary):
            payload = generated.model_dump(mode="json")
        elif isinstance(generated, dict):
            payload = dict(generated)
        else:
            raise TypeError(
                "summary generator must return StructuredConversationSummary or dict"
            )
        target = events[-1]
        expected_id = f"summary-{target.event_id}"
        supplied_id = payload.get("summary_id")
        if supplied_id is not None and supplied_id != expected_id:
            raise ValueError("summary generator returned an invalid summary_id")
        payload.update(
            summary_id=expected_id,
            source_event_ids=[event.event_id for event in events],
            covered_until_event_id=target.event_id,
            covered_until_sequence=target.sequence,
            created_at=target.created_at,
        )
        return StructuredConversationSummary.model_validate(payload)

    async def commit_summary(
        self,
        namespace_id: str,
        *,
        expected_sequence: int,
        target_event_id: str,
        summary_id: str,
        summary: dict[str, Any],
    ) -> None:
        root = self._root(namespace_id)
        required_summary_id = f"summary-{target_event_id}"
        if summary_id != required_summary_id:
            raise ValueError(f"summary_id must be {required_summary_id}")
        def save_summary(payload: dict[str, Any]) -> dict[str, Any]:
            if payload and payload != summary:
                raise ValueError("summary_id already exists with different content")
            return summary

        await self.store.update(f"{root}/summaries/{summary_id}", save_summary)

        def commit(payload: dict[str, Any]) -> dict[str, Any]:
            state = MessageArchiveState.model_validate(payload) if payload else MessageArchiveState()
            if state.next_sequence - 1 < expected_sequence:
                raise ValueError("summary target sequence does not exist")
            target = state.events.get(target_event_id)
            if target is None or target.sequence != expected_sequence:
                raise ValueError("summary target event does not exist")
            if state.summary_watermark_sequence > expected_sequence:
                raise ValueError("summary watermark would move backwards")
            if state.summary_watermark_sequence == expected_sequence:
                if state.summary_watermark_event_id != target_event_id:
                    raise ValueError("summary watermark conflict")
                return state.model_dump(mode="json")
            state.summary_watermark_sequence = expected_sequence
            state.summary_watermark_event_id = target_event_id
            return state.model_dump(mode="json")

        await self.store.update(f"{root}/state", commit)

    async def latest_summary(
        self, namespace_id: str
    ) -> StructuredConversationSummary | None:
        root = self._root(namespace_id)
        state_payload = await self.store.load(f"{root}/state")
        if not state_payload:
            return None
        state = MessageArchiveState.model_validate(state_payload)
        if not state.summary_watermark_event_id:
            return None
        summaries_root = f"{root}/summaries"
        # Summary IDs are immutable but FileSessionStore has no listing API;
        # keep the authoritative latest summary in archive state via event ID.
        payload = await self.store.load(
            f"{summaries_root}/summary-{state.summary_watermark_event_id}"
        )
        return StructuredConversationSummary.model_validate(payload) if payload else None
