from __future__ import annotations

import json
from collections.abc import Iterable
from typing import Any

from pydantic import ValidationError

from .types import AssessmentMethod, AssessmentObject, AssessmentObjectRegistry


class AssessmentObjectInputError(ValueError):
    """Raised when extracted material does not satisfy the assessment-object contract."""


def build_assessment_objects(state: dict[str, Any], all_data: dict[str, Any] | None = None) -> dict[str, Any]:
    existing = (all_data or {}).get("assessment_objects")
    if isinstance(existing, dict) and isinstance(existing.get("assessment_objects"), dict):
        AssessmentObjectRegistry.model_validate(existing["assessment_objects"])
        return existing

    facts = _collect_structured_facts(state)
    direct_registry = state.get("assessment_object_registry") or facts.get("assessmentObjectRegistry")
    if direct_registry is not None:
        try:
            registry = AssessmentObjectRegistry.model_validate(_json_value(direct_registry, "assessmentObjectRegistry"))
        except (TypeError, ValueError, ValidationError) as exc:
            raise AssessmentObjectInputError(f"invalid assessmentObjectRegistry: {exc}") from exc
        return {"assessment_objects": registry.model_dump(mode="json")}

    applications = _objects(
        "app",
        _records(facts, "dSystemAssetCriticalBusinessApplications"),
        object_type="application",
        source="dSystemAssetCriticalBusinessApplications",
    )
    if not applications:
        system_name = _first_non_empty(facts, "bSystemName", "系统名称")
        if system_name:
            applications = _objects("app", [{"name": system_name}], object_type="application", source="bSystemName")

    is_cloud = str(facts.get("bIsCloudDepend") or "").strip() == "是"
    physical = _objects(
        "physical",
        _records(facts, "dSystemAssetPhysicalEnvironment"),
        object_type="physical_environment",
        source="dSystemAssetPhysicalEnvironment",
        methods=AssessmentMethod(site=not is_cloud, tool=True),
    )
    devices = _device_objects(facts, is_cloud=is_cloud)
    channels = _objects(
        "network",
        _records(facts, "dSystemAssetNetworkChannels"),
        object_type="network_channel",
        source="dSystemAssetNetworkChannels",
    )
    users = _objects(
        "app_user",
        _records(facts, "dSystemAssetApplicationUsers"),
        object_type="app_user",
        source="dSystemAssetApplicationUsers",
        default_application=_single_application_name(applications),
    )
    important_data = _objects(
        "data",
        _records(facts, "dSystemAssetSystemImportantData"),
        object_type="important_data",
        source="dSystemAssetSystemImportantData",
        default_application=_single_application_name(applications),
        default_requirements=["传输机密性", "存储机密性", "传输完整性", "存储完整性"],
    )
    non_repudiation = _objects(
        "non_repudiation",
        _records(facts, "dSystemAssetNonRepudiationScenarios"),
        object_type="non_repudiation_scenario",
        source="dSystemAssetNonRepudiationScenarios",
        default_application=_single_application_name(applications),
    )

    if not applications:
        raise AssessmentObjectInputError(
            "an application is required in dSystemAssetCriticalBusinessApplications or bSystemName"
        )

    registry = AssessmentObjectRegistry(
        physical=physical,
        network_channels=channels,
        device_computing=devices,
        applications=applications,
        app_users=users,
        important_data=important_data,
        non_repudiation_scenarios=non_repudiation,
    )
    return {"assessment_objects": registry.model_dump(mode="json")}


def _collect_structured_facts(state: dict[str, Any]) -> dict[str, Any]:
    merged: dict[str, Any] = {}
    for payload in (
        state.get("key_info"),
        state.get("core_info"),
        _flatten_sections(state.get("key_info_chapter")),
        _flatten_sections(state.get("system_key_info_chapter2")),
    ):
        if isinstance(payload, dict):
            for key, value in payload.items():
                if key not in merged and value not in (None, "", [], {}):
                    merged[str(key)] = value
    return merged


def _flatten_sections(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        return {}
    flattened: dict[str, Any] = {}
    for section_id, section in value.items():
        if isinstance(section, dict):
            flattened.update({str(key): item for key, item in section.items() if item not in (None, "", [], {})})
        elif section not in (None, "", [], {}):
            flattened[str(section_id)] = section
    return flattened


def _json_value(value: Any, field: str) -> Any:
    if not isinstance(value, str):
        return value
    try:
        return json.loads(value)
    except json.JSONDecodeError as exc:
        raise AssessmentObjectInputError(f"{field} must contain valid JSON") from exc


def _records(facts: dict[str, Any], field: str) -> list[dict[str, Any]]:
    if field not in facts:
        return []
    value = _json_value(facts[field], field)
    if isinstance(value, dict):
        value = [value]
    if not isinstance(value, list) or any(not isinstance(item, dict) for item in value):
        raise AssessmentObjectInputError(f"{field} must be a list of objects")
    return [dict(item) for item in value if str(item.get("isEvaluation") or "是") != "否"]


def _objects(
    prefix: str,
    records: Iterable[dict[str, Any]],
    *,
    object_type: str,
    source: str,
    methods: AssessmentMethod | None = None,
    default_application: str | None = None,
    default_requirements: list[str] | None = None,
) -> list[AssessmentObject]:
    objects: list[AssessmentObject] = []
    seen: set[str] = set()
    for record in records:
        name = str(record.get("name") or "").strip()
        if not name:
            raise AssessmentObjectInputError(f"{source} contains an object without `name`")
        if name in seen:
            continue
        seen.add(name)
        requirements = _string_list(record.get("securityRequirements")) or list(default_requirements or [])
        related_assets = _string_list(record.get("relatedAssets"))
        objects.append(
            AssessmentObject(
                id=str(record.get("id") or f"{prefix}_{len(objects) + 1}"),
                name=name,
                source=[source],
                methods=methods or AssessmentMethod(),
                object_type=object_type,
                channel_type=_optional_text(record.get("channelType")),
                application=_optional_text(record.get("application")) or default_application,
                requirements=requirements,
                related_assets=related_assets,
                metadata={key: value for key, value in record.items() if key not in _CONTRACT_FIELDS},
            )
        )
    return objects


def _device_objects(facts: dict[str, Any], *, is_cloud: bool) -> list[AssessmentObject]:
    objects: list[AssessmentObject] = []
    specs = (
        ("dSystemAssetPasswordProducts", "password_product"),
        ("dSystemAssetServers", "server"),
        ("dSystemAssetNetworkSecurityDevices", "network_security_device"),
        ("dSystemAssetDatabaseManagementSystem", "database"),
    )
    for field, object_type in specs:
        records = _records(facts, field)
        generated = _objects(
            "device",
            records,
            object_type=object_type,
            source=field,
            methods=AssessmentMethod(site=not is_cloud, tool=object_type == "password_product"),
        )
        for item in generated:
            item.id = f"device_{len(objects) + 1}"
            if all(existing.name != item.name for existing in objects):
                objects.append(item)
    return objects


def _string_list(value: Any) -> list[str]:
    if value is None or value == "":
        return []
    if isinstance(value, str):
        return [item.strip() for item in value.split("、") if item.strip()]
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    raise AssessmentObjectInputError("list-valued assessment fields must be arrays or `、`-separated strings")


def _optional_text(value: Any) -> str | None:
    text = str(value or "").strip()
    return text or None


def _first_non_empty(values: dict[str, Any], *keys: str) -> str:
    for key in keys:
        text = str(values.get(key) or "").strip()
        if text:
            return text
    return ""


def _single_application_name(applications: list[AssessmentObject]) -> str | None:
    return applications[0].name if len(applications) == 1 else None


_CONTRACT_FIELDS = {
    "id",
    "name",
    "isEvaluation",
    "channelType",
    "application",
    "securityRequirements",
    "relatedAssets",
}
