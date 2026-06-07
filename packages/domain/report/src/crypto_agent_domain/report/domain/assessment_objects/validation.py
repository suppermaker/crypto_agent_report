from __future__ import annotations

from typing import Any


class AssessmentObjectConsistencyError(ValueError):
    def __init__(self, chapter_id: str, message: str) -> None:
        super().__init__(message)
        self.chapter_id = chapter_id


SECTION_TABLE_MAP = {
    "section_3_3_2_1": {
        "var_3_3_2_1_table_1": "physical",
        "var_3_3_2_1_table_2": "network_channels",
        "var_3_3_2_1_table_3": "device_computing",
        "var_3_3_2_1_table_4": "applications",
    }
}

APPENDIX_TABLE_MAP = {
    "appendix_a_1": ("var_A_1_table_1", "physical"),
    "appendix_a_2": ("var_A_2_table_1", "network_channels"),
    "appendix_a_3": ("var_A_3_table_1", "device_computing"),
}

A4_UNIT_REGISTRY = {
    "identity": "app_users",
    "control_integrity": "applications",
    "label_integrity": "applications",
    "transmission_confidentiality": "important_data",
    "storage_confidentiality": "important_data",
    "transmission_integrity": "important_data",
    "storage_integrity": "important_data",
    "non_repudiation": "non_repudiation_scenarios",
}


def validate_assessment_object_consistency(
    chapter_id: str,
    chapter_payload: dict[str, Any],
    all_data: dict[str, Any],
) -> None:
    registry = _registry(all_data)
    if not registry:
        return
    if chapter_id in SECTION_TABLE_MAP:
        for table_key, registry_key in SECTION_TABLE_MAP[chapter_id].items():
            table = chapter_payload.get(table_key)
            if isinstance(table, dict):
                _assert_names(chapter_id, f"{table_key}.rooms", _room_names(table), _registry_names(registry, registry_key))
        return
    if chapter_id in APPENDIX_TABLE_MAP:
        table_key, registry_key = APPENDIX_TABLE_MAP[chapter_id]
        table = chapter_payload.get(table_key)
        if isinstance(table, dict):
            expected = _registry_names(registry, registry_key)
            for unit_name, unit_data in table.items():
                if isinstance(unit_data, dict) and "rooms" in unit_data:
                    _assert_names(chapter_id, f"{table_key}.{unit_name}.rooms", _room_names(unit_data), expected)
        return
    if chapter_id == "appendix_a_4":
        table = chapter_payload.get("var_A_4_table_1")
        if not isinstance(table, dict):
            return
        for unit_name, registry_key in A4_UNIT_REGISTRY.items():
            unit_data = table.get(unit_name)
            if not isinstance(unit_data, dict):
                continue
            expected = _registry_names(registry, registry_key)
            if not expected and unit_name == "non_repudiation":
                continue
            _assert_names(chapter_id, f"var_A_4_table_1.{unit_name}.rooms", _room_names(unit_data), expected)


def _registry(all_data: dict[str, Any]) -> dict[str, Any]:
    payload = all_data.get("assessment_objects")
    if not isinstance(payload, dict):
        return {}
    registry = payload.get("assessment_objects")
    return registry if isinstance(registry, dict) else {}


def _registry_names(registry: dict[str, Any], key: str) -> list[str]:
    values = registry.get(key)
    if not isinstance(values, list):
        return []
    return [str(item.get("name") or "").strip() for item in values if isinstance(item, dict) and str(item.get("name") or "").strip()]


def _room_names(unit_data: dict[str, Any]) -> list[str]:
    rooms = unit_data.get("rooms")
    if not isinstance(rooms, list):
        return []
    return [str(item.get("name") or "").strip() for item in rooms if isinstance(item, dict) and str(item.get("name") or "").strip()]


def _assert_names(chapter_id: str, path: str, actual: list[str], expected: list[str]) -> None:
    if actual == expected:
        return
    raise AssessmentObjectConsistencyError(
        chapter_id,
        f"assessment object mismatch at {path}: expected={expected}, actual={actual}",
    )
