from __future__ import annotations

import re
from typing import Any


LAYER_MAPPING = {
    1: ("physical_environment", "物理和环境安全"),
    2: ("network_communications", "网络和通信安全"),
    3: ("devices_computing", "设备和计算安全"),
    4: ("applications_data", "应用和数据安全"),
    5: ("management_system", "管理制度"),
    6: ("personnal_management", "人员管理"),
    7: ("construction_operations", "建设运行"),
    8: ("emergency_response", "应急处置"),
}

_LEVEL_WEIGHTS = [10, 20, 10, 30, 8, 8, 8, 6]
_LAYER_SPECS = [
    ("appendix_a_1", ["identity", "access_integrity", "surveillance_integrity"], True, [1.0, 0.7, 0.7]),
    ("appendix_a_2", ["identity", "comm_integrity", "data_confidentiality", "nac_integrity", "access_auth"], True, [1.0, 0.7, 1.0, 0.4, 0.4]),
    ("appendix_a_3", ["identity", "channel_sercurity", "information_integrity", "label_integrity", "log_integrity", "program_integrity"], True, [1.0, 1.0, 0.4, 0.4, 0.4, 0.7]),
    ("appendix_a_4", ["identity", "control_integrity", "label_integrity", "transmission_confidentiality", "storage_confidentiality", "transmission_integrity", "storage_integrity", "non_repudiation"], True, [1.0, 0.4, 0.4, 1.0, 1.0, 0.7, 0.7, 1.0]),
    ("appendix_a_5", ["security_management", "key_management", "operate_procedure", "revision_policy", "release_process", "record_retention"], False, [1.0, 0.7, 0.7, 0.7, 0.7, 0.7]),
    ("appendix_a_6", ["understand_system", "job_responsibility", "train_evaluation", "personnel_evaluation", "confidentiality_departure"], False, [0.7, 1.0, 0.7, 0.7, 0.7]),
    ("appendix_a_7", ["application_plan", "management_strategy", "implementation_plan", "security_assessment", "attack_defense"], False, [1.0, 1.0, 0.7, 1.0, 0.7]),
    ("appendix_a_8", ["emergency_strategy", "incident_handle", "report_situation"], False, [1.0, 0.7, 0.7]),
]


def parse_score(value: Any, *, field: str) -> float | str:
    if value == "/":
        return "/"
    if isinstance(value, bool):
        raise ValueError(f"{field} score cannot be boolean")
    if isinstance(value, (int, float)):
        score = float(value)
    elif isinstance(value, str):
        text = value.strip()
        match = re.fullmatch(
            r"(?:调整前分值：[0-9]+(?:\.[0-9]+)?\s*)?调整后分值：([0-9]+(?:\.[0-9]+)?)",
            text,
        )
        if match:
            score = float(match.group(1))
        else:
            try:
                score = float(text)
            except ValueError as exc:
                raise ValueError(f"{field} has invalid score: {value!r}") from exc
    else:
        raise ValueError(f"{field} score is required")
    if not 0.0 <= score <= 1.0:
        raise ValueError(f"{field} score must be between 0 and 1")
    return score


def summarize_section_5_2_counts(var_5_2: dict[str, Any], *, special_count: int = 0) -> dict[str, int]:
    counts = {"compliant": 0, "partial": 0, "non_compliant": 0, "not_applicable": 0}
    found_rows = False
    for layer_key, _ in LAYER_MAPPING.values():
        layer_data = var_5_2.get(layer_key)
        rooms = layer_data.get("rooms") if isinstance(layer_data, dict) else None
        if not isinstance(rooms, list):
            continue
        for room in rooms:
            if not isinstance(room, dict):
                continue
            index = 1
            while any(f"v{index + offset}" in room for offset in range(4)):
                values = [room.get(f"v{index + offset}") for offset in range(4)]
                if any(value is not None for value in values):
                    found_rows = True
                    for key, value in zip(counts, values):
                        counts[key] += _count(value, f"{layer_key}.v{index}")
                index += 5
    if not found_rows:
        root_fields = {"compliant": "v1", "partial": "v2", "non_compliant": "v3", "not_applicable": "v4"}
        if not all(field in var_5_2 for field in root_fields.values()):
            raise ValueError("section_5_2 contains neither row counts nor complete root totals")
        counts = {key: _count(var_5_2[field], f"section_5_2.{field}") for key, field in root_fields.items()}
    counts["special"] = _count(special_count, "special_count")
    counts["total"] = sum(counts[key] for key in ("compliant", "partial", "non_compliant", "not_applicable", "special"))
    counts["defect"] = counts["partial"] + counts["non_compliant"]
    return counts


def calculate_5_2_summary(all_data: dict[str, Any]) -> dict[str, Any]:
    layer_payloads: dict[str, Any] = {}
    layer_scores: list[float | str] = []
    totals = [0, 0, 0, 0]
    for index, (chapter_id, units, technical, weights) in enumerate(_LAYER_SPECS, start=1):
        chapter = all_data.get(chapter_id)
        if not isinstance(chapter, dict):
            raise ValueError(f"required chapter is missing: {chapter_id}")
        table_keys = [key for key in chapter if key.startswith("var_A_")]
        if len(table_keys) != 1 or not isinstance(chapter[table_keys[0]], dict):
            raise ValueError(f"{chapter_id} must contain exactly one var_A_* table")
        table = chapter[table_keys[0]]
        scores = [parse_score(_unit_score(table, unit, technical, chapter_id), field=f"{chapter_id}.{unit}") for unit in units]
        room: dict[str, Any] = {}
        for unit_index, score in enumerate(scores):
            flags = _score_flags(score)
            totals = [total + flag for total, flag in zip(totals, flags)]
            offset = unit_index * 5
            for field_index, value in enumerate([*flags, score], start=1):
                room[f"v{offset + field_index}"] = value
        layer_score = _weighted_average(scores, weights, allow_not_applicable=True)
        layer_scores.append(layer_score)
        layer_payloads[LAYER_MAPPING[index][0]] = {"rooms": [room], "score": layer_score}
    technical_score = _weighted_average(layer_scores[:4], _LEVEL_WEIGHTS[:4])
    management_score = _weighted_average(layer_scores[4:], _LEVEL_WEIGHTS[4:])
    final_score = round(float(technical_score) * 70 + float(management_score) * 30, 2)
    table = {**layer_payloads, "v1": totals[0], "v2": totals[1], "v3": totals[2], "v4": totals[3], "v5": final_score}
    return {"var_5_2_table_1": table, "_section_5_2_summary_counts": summarize_section_5_2_counts(table)}


def _unit_score(table: dict[str, Any], unit: str, technical: bool, chapter_id: str) -> Any:
    payload = table.get(unit)
    if not isinstance(payload, dict):
        raise ValueError(f"required assessment unit is missing: {chapter_id}.{unit}")
    field = "score" if technical else "v3"
    if field not in payload:
        raise ValueError(f"required score is missing: {chapter_id}.{unit}.{field}")
    return payload[field]


def _score_flags(score: float | str) -> list[int]:
    if score == "/":
        return [0, 0, 0, 1]
    if score == 1.0:
        return [1, 0, 0, 0]
    if score == 0.0:
        return [0, 0, 1, 0]
    return [0, 1, 0, 0]


def _weighted_average(
    scores: list[float | str],
    weights: list[float | int],
    *,
    allow_not_applicable: bool = False,
) -> float | str:
    included = [(float(score), float(weight)) for score, weight in zip(scores, weights) if score != "/"]
    if not included:
        if allow_not_applicable:
            return "/"
        raise ValueError("cannot calculate a weighted score when every assessment unit is not applicable")
    numerator = sum(score * weight for score, weight in included)
    denominator = sum(weight for _, weight in included)
    return round(numerator / denominator, 4)


def _count(value: Any, field: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{field} must be a non-negative integer")
    return value
