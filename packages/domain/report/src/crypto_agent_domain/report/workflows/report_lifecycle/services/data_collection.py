from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from crypto_agent_domain.report.tools import ReportHttpClient
from crypto_agent_domain.report.domain.report_preprocessor import info_json

from ..lifecycle import ErrorCode, QualityGateResult, ReportSession, ServiceResult
from ..lifecycle.errors import sanitize_error_details


class DataCollectionInput(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    key_info: dict[str, Any] = Field(default_factory=dict)
    core_info: dict[str, Any] = Field(default_factory=dict)
    system_key_info_chapter2: dict[str, Any] = Field(default_factory=dict)
    assessment_object_registry: dict[str, Any] = Field(default_factory=dict)
    key_info_chapter: dict[str, Any] = Field(default_factory=dict)
    material_corpus_id: str | None = None
    material_evidence_ids: list[str] = Field(default_factory=list)
    material_revision_id: str | None = None
    online_edit_base_api: str | None = None
    user_jump_url: str | None = None
    project_id: str = "3"
    file_id: str = "1"
    version_id: str = "1"
    atomic_save_path: str = "/collection/saveAtomic"


class DataCollectionService:
    """同步和读取报告数据收集系统。

    数据来源有明确优先级：已配置在线数据收集系统时以在线系统为准；
    未配置在线系统时使用当前 LangGraph session 中已经提取出的结构化信息。
    """

    def __init__(self, *, http_client: ReportHttpClient | None = None) -> None:
        self.http = http_client or ReportHttpClient()

    async def save_extracted(self, session: ReportSession, payload: DataCollectionInput) -> ServiceResult:
        try:
            key_info_chapter = _coerce_key_info_chapter(payload.key_info_chapter, payload.key_info)
            if not payload.online_edit_base_api:
                return ServiceResult(
                    status="succeeded",
                    gate_results=[QualityGateResult(gate="context", passed=True, message="data collection kept in session")],
                    data={
                        "collection_source": "session",
                        "key_info_chapter": key_info_chapter,
                        "key_info": payload.key_info,
                        "core_info": payload.core_info,
                        "system_key_info_chapter2": payload.system_key_info_chapter2,
                        "assessment_object_registry": payload.assessment_object_registry,
                        "material_corpus_id": payload.material_corpus_id,
                        "material_evidence_ids": payload.material_evidence_ids,
                        "material_revision_id": payload.material_revision_id,
                        "collection_url": None,
                    },
                )

            base_url = payload.online_edit_base_api.rstrip("/")
            report_payload = {
                "projectId": payload.project_id,
                "fileId": payload.file_id,
                "versionId": payload.version_id,
                "chatId": session.thread_id,
                "createBy": session.owner_user_id,
                "materialRevisionId": payload.material_revision_id,
                "mapData": key_info_chapter,
            }
            measured_payload = {
                "projectId": payload.project_id,
                "fileId": payload.file_id,
                "versionId": payload.version_id,
                "chatId": session.thread_id,
                "createBy": session.owner_user_id,
                "materialRevisionId": payload.material_revision_id,
                **payload.core_info,
            }
            atomic_response = await self.http.post(
                f"{base_url}/{payload.atomic_save_path.strip('/')}",
                json={
                    "transactionKey": (
                        f"{session.thread_id}:{payload.file_id}:{payload.version_id}:"
                        f"{payload.material_revision_id or 'unversioned'}"
                    ),
                    "report": report_payload,
                    "measured": measured_payload,
                },
            )
            _raise_for_status(atomic_response, "collection/saveAtomic")
            _raise_for_business_success(atomic_response, "collection/saveAtomic")

            return ServiceResult(
                status="succeeded",
                gate_results=[QualityGateResult(gate="context", passed=True, message="data collection synchronized")],
                data={
                    "collection_source": "online",
                    "key_info_chapter": key_info_chapter,
                    "key_info": payload.key_info,
                    "core_info": payload.core_info,
                    "system_key_info_chapter2": payload.system_key_info_chapter2,
                    "assessment_object_registry": payload.assessment_object_registry,
                    "material_corpus_id": payload.material_corpus_id,
                    "material_evidence_ids": payload.material_evidence_ids,
                    "material_revision_id": payload.material_revision_id,
                    "collection_url": _build_collection_url(payload.user_jump_url, payload.file_id, session),
                },
            )
        except Exception as exc:
            return _failed_result(exc, "data collection sync failed")

    async def load_for_generation(self, session: ReportSession, payload: DataCollectionInput) -> ServiceResult:
        try:
            online_error: Exception | None = None
            if payload.online_edit_base_api:
                try:
                    loaded = await self._load_online(session, payload)
                except Exception as exc:
                    online_error = exc
                else:
                    revision = session.active_material_revision
                    active_revision_id = revision.revision_id if revision is not None else None
                    if (
                        loaded.get("material_revision_id") == active_revision_id
                        and _has_collection_values(loaded)
                    ):
                        return ServiceResult(
                            status="succeeded",
                            gate_results=[QualityGateResult(gate="context", passed=True, message="data collection loaded")],
                            data=loaded,
                        )

            session_snapshot = _coerce_session_collection_snapshot(session.collection_snapshot)
            revision = session.active_material_revision
            active_revision_id = revision.revision_id if revision is not None else None
            if (
                session_snapshot.get("material_revision_id") == active_revision_id
                and _has_collection_values(session_snapshot)
            ):
                return ServiceResult(
                    status="succeeded",
                    gate_results=[
                        QualityGateResult(gate="context", passed=True, message="session collection snapshot loaded")
                    ],
                    data=session_snapshot,
                )

            if online_error is not None:
                raise online_error

            active_key_info = dict(revision.key_info) if revision is not None else payload.key_info
            active_core_info = dict(revision.core_info) if revision is not None else payload.core_info
            active_chapter2 = (
                dict(revision.system_key_info_chapter2)
                if revision is not None
                else payload.system_key_info_chapter2
            )
            active_registry = (
                dict(revision.assessment_object_registry)
                if revision is not None
                else payload.assessment_object_registry
            )
            key_info_chapter = _coerce_key_info_chapter(
                {} if revision is not None else payload.key_info_chapter,
                active_key_info,
            )
            session_state = {
                "collection_source": "session",
                "key_info_chapter": key_info_chapter,
                "key_info": active_key_info,
                "core_info": active_core_info,
                "system_key_info_chapter2": active_chapter2,
                "assessment_object_registry": active_registry,
                "material_corpus_id": revision.corpus_id if revision is not None else payload.material_corpus_id,
                "material_evidence_ids": (
                    [
                        evidence_id for evidence_id in revision.evidence_ids
                        if session.evidence_index.get(evidence_id) is not None
                        and session.evidence_index[evidence_id].vector_ref
                    ]
                    if revision is not None else payload.material_evidence_ids
                ),
                "material_revision_id": active_revision_id,
                "collection_url": None,
            }
            if _has_collection_values(session_state):
                return ServiceResult(
                    status="succeeded",
                    gate_results=[QualityGateResult(gate="context", passed=True, message="session data loaded")],
                    data=session_state,
                )

            return ServiceResult(
                status="failed",
                gate_results=[
                    QualityGateResult(
                        gate="context",
                        passed=False,
                        message="no extracted report data is available for generation",
                        error_code=ErrorCode.EVIDENCE_NOT_FOUND,
                    )
                ],
                error_code=ErrorCode.EVIDENCE_NOT_FOUND,
                message="no extracted report data is available for generation",
            )
        except Exception as exc:
            return _failed_result(exc, "data collection load failed")

    async def _load_online(self, session: ReportSession, payload: DataCollectionInput) -> dict[str, Any]:
        base_url = str(payload.online_edit_base_api or "").rstrip("/")
        report_response = await self.http.get(
            f"{base_url}/reportContent/getReportContent?chatId={session.thread_id}&userId={session.owner_user_id}"
        )
        measured_response = await self.http.get(f"{base_url}/measured/detail/chat/encapsulation/{session.thread_id}")
        _raise_for_status(report_response, "reportContent/getReportContent")
        _raise_for_status(measured_response, "measured/detail/chat/encapsulation")

        report_json = report_response.json()
        measured_json = measured_response.json()
        key_info_chapter = report_json.get("data") if isinstance(report_json, dict) else {}
        if not isinstance(key_info_chapter, dict):
            key_info_chapter = {}
        else:
            key_info_chapter = dict(key_info_chapter)
            key_info_chapter.pop("materialRevisionId", None)
            key_info_chapter.pop("material_revision_id", None)
        system_info_table = measured_json.get("data") if isinstance(measured_json, dict) else {}
        if isinstance(system_info_table, dict):
            system_info_table = dict(system_info_table)
            system_info_table.pop("materialRevisionId", None)
            system_info_table.pop("material_revision_id", None)
        if system_info_table:
            key_info_chapter["system_info_table"] = system_info_table
        key_info = _flatten_key_info_chapter(key_info_chapter)
        core_info = system_info_table if isinstance(system_info_table, dict) else payload.core_info
        snapshot = session.collection_snapshot if isinstance(session.collection_snapshot, dict) else {}
        revision = session.active_material_revision
        report_revision_id = _remote_material_revision_id(report_json)
        measured_revision_id = _remote_material_revision_id(measured_json)
        remote_revision_id = (
            report_revision_id
            if report_revision_id is not None and report_revision_id == measured_revision_id
            else None
        )
        return {
            "collection_source": "online",
            "key_info_chapter": _with_front_sections(key_info_chapter, key_info),
            "key_info": key_info,
            "core_info": core_info,
            "system_key_info_chapter2": payload.system_key_info_chapter2,
            "assessment_object_registry": payload.assessment_object_registry
            or dict(snapshot.get("assessment_object_registry") or {}),
            "material_corpus_id": revision.corpus_id if revision is not None else payload.material_corpus_id,
            "material_evidence_ids": (
                [
                    evidence_id
                    for evidence_id in revision.evidence_ids
                    if session.evidence_index.get(evidence_id) is not None
                    and session.evidence_index[evidence_id].vector_ref
                ]
                if revision is not None
                else payload.material_evidence_ids
            ),
            "collection_url": _build_collection_url(payload.user_jump_url, payload.file_id, session),
            "material_revision_id": remote_revision_id,
        }


def _coerce_session_collection_snapshot(snapshot: Any) -> dict[str, Any]:
    if not isinstance(snapshot, dict):
        return {}
    key_info = dict(snapshot.get("key_info") or {})
    key_info_chapter = _coerce_key_info_chapter(dict(snapshot.get("key_info_chapter") or {}), key_info)
    return {
        "collection_source": str(snapshot.get("collection_source") or "session_snapshot"),
        "key_info_chapter": key_info_chapter,
        "key_info": key_info,
        "core_info": dict(snapshot.get("core_info") or {}),
        "system_key_info_chapter2": dict(snapshot.get("system_key_info_chapter2") or {}),
        "assessment_object_registry": dict(snapshot.get("assessment_object_registry") or {}),
        "material_corpus_id": snapshot.get("material_corpus_id"),
        "material_evidence_ids": list(snapshot.get("material_evidence_ids") or []),
        "material_revision_id": snapshot.get("material_revision_id"),
        "collection_url": snapshot.get("collection_url"),
    }


def _remote_material_revision_id(*payloads: Any) -> str | None:
    for payload in payloads:
        if not isinstance(payload, dict):
            continue
        direct = payload.get("materialRevisionId") or payload.get("material_revision_id")
        if direct is not None and str(direct).strip():
            return str(direct)
        data = payload.get("data")
        if isinstance(data, dict):
            nested = data.get("materialRevisionId") or data.get("material_revision_id")
            if nested is not None and str(nested).strip():
                return str(nested)
    return None


def _has_collection_values(data: dict[str, Any]) -> bool:
    return (
        _has_collected_values(data.get("key_info_chapter", {}))
        or _has_collected_values({"core_info": data.get("core_info", {})})
        or _has_collected_values({"system_key_info_chapter2": data.get("system_key_info_chapter2", {})})
    )


def _coerce_key_info_chapter(existing: dict[str, Any], key_info: dict[str, Any]) -> dict[str, Any]:
    if existing:
        return _with_front_sections(dict(existing), key_info)
    return _with_front_sections(_build_key_info_chapter_map(key_info), key_info)


def _build_key_info_chapter_map(key_info: dict[str, Any]) -> dict[str, dict[str, Any]]:
    output: dict[str, dict[str, Any]] = {}
    for section, fields in info_json.items():
        output[section] = {field: key_info.get(field, "") for field in fields}
    return output


def _with_front_sections(key_info_chapter: dict[str, Any], key_info: dict[str, Any]) -> dict[str, Any]:
    output = dict(key_info_chapter)
    output["front_statement"] = {key: key_info.get(key, "") for key in ["系统名称"]}
    output["front_conclusion"] = {
        key: key_info.get(key, "")
        for key in ["系统名称", "部署环境", "主要功能", "网络结构", "服务器部署", "安全区域"]
    }
    output["front_overall_3_10"] = {key: key_info.get(key, "") for key in ["系统名称"]}
    return output


def _flatten_key_info_chapter(key_info_chapter: dict[str, Any]) -> dict[str, Any]:
    flattened: dict[str, Any] = {}
    for section_payload in key_info_chapter.values():
        if not isinstance(section_payload, dict):
            continue
        for key, value in section_payload.items():
            if _is_present(value):
                flattened[str(key)] = value
    return flattened


def _has_collected_values(key_info_chapter: dict[str, Any]) -> bool:
    for section_payload in key_info_chapter.values():
        if isinstance(section_payload, dict) and any(_is_present(value) for value in section_payload.values()):
            return True
    return False


def _is_present(value: Any) -> bool:
    if value is None:
        return False
    if isinstance(value, str) and not value.strip():
        return False
    if isinstance(value, (list, tuple, set, dict)) and not value:
        return False
    return True


def _build_collection_url(user_jump_url: str | None, file_id: str, session: ReportSession) -> str | None:
    if not user_jump_url:
        return None
    return f"{user_jump_url.rstrip('/')}/measurement/detail/{file_id}/{session.owner_user_id}/{session.thread_id}"


def _raise_for_status(response: Any, endpoint: str) -> None:
    status_code = getattr(response, "status_code", 200)
    if status_code >= 400:
        raise RuntimeError(f"{endpoint} failed with status {status_code}")


def _raise_for_business_success(response: Any, endpoint: str) -> None:
    try:
        payload = response.json()
    except Exception:
        return
    if not isinstance(payload, dict):
        return
    success = payload.get("success")
    code = payload.get("code")
    if success is False:
        raise RuntimeError(f"{endpoint} returned success=false")
    if code is not None and str(code) not in {"0", "200", "20000"}:
        raise RuntimeError(f"{endpoint} returned code={code}")


def _failed_result(exc: Exception, message: str) -> ServiceResult:
    details = sanitize_error_details({"error_class": type(exc).__name__, "gate": "context"})
    return ServiceResult(
        status="failed",
        gate_results=[
            QualityGateResult(
                gate="context",
                passed=False,
                message=message,
                error_code=ErrorCode.EXTERNAL_SERVICE_FAILED,
                error_details=details,
            )
        ],
        error_code=ErrorCode.EXTERNAL_SERVICE_FAILED,
        error_details=details,
        message=message,
    )
