import json
import re
from typing import Any, Dict, List, Optional, Union


NA_MARK = "/"
TECHNICAL_APPENDIX_IDS = {"appendix_a_1", "appendix_a_2", "appendix_a_3", "appendix_a_4"}
MANAGEMENT_APPENDIX_IDS = {"appendix_a_5", "appendix_a_6", "appendix_a_7", "appendix_a_8"}


def _round4(value: float) -> float:
    return round(float(value), 4)


def _format_score_number(value: float) -> Union[int, float]:
    rounded = _round4(value)
    if abs(rounded) < 1e-12:
        rounded = 0.0
    if float(rounded).is_integer():
        return int(rounded)
    return rounded


def _to_float(value: Any) -> Optional[float]:
    if isinstance(value, (int, float)):
        return float(value)
    if not isinstance(value, str):
        return None
    text = value.strip()
    if not text or text in {"/", "／"}:
        return None
    try:
        return float(text)
    except ValueError:
        # 兼容 "调整后分值：0.125"、"部分符合/0.25" 等混合字符串
        matches = re.findall(r"-?\d+(?:\.\d+)?", text)
        if not matches:
            return None
        try:
            return float(matches[-1])
        except ValueError:
            return None


def _normalize_existing_score(value: Any) -> Optional[Union[str, int, float]]:
    if value is None:
        return None
    text = str(value).strip()
    if text in {"/", "／", "不适用"}:
        return NA_MARK
    number = _to_float(value)
    if number is None:
        return None
    return _format_score_number(number)


def _parse_yn_na(value: Any) -> Optional[str]:
    if value is None:
        return None

    if isinstance(value, bool):
        return "yes" if value else "no"

    if isinstance(value, (int, float)):
        numeric = float(value)
        if abs(numeric) <= 1e-12:
            return "no"
        if abs(numeric - 1.0) <= 1e-12:
            return "yes"
        return None

    text = str(value).strip()
    if not text:
        return None

    lowered = text.lower().replace("（", "(").replace("）", ")").replace("／", "/")
    compact = re.sub(r"\s+", "", lowered)

    # 数字字符串兜底（如 "1"、"0"）
    if re.fullmatch(r"-?\d+(?:\.\d+)?", compact):
        numeric = float(compact)
        if abs(numeric) <= 1e-12:
            return "no"
        if abs(numeric - 1.0) <= 1e-12:
            return "yes"
        return None

    if compact in {"/", "na", "n/a", "不适用"}:
        return "na"

    if compact in {"√", "✓", "✔", "✅", "是", "符合", "true", "yes", "y"}:
        return "yes"

    if compact in {"×", "✗", "✕", "✖", "✘", "❌", "否", "不符合", "false", "no", "n", "x"}:
        return "no"

    # 仅做符号/标准字面值的轻量兜底，不做语义关键词推断
    if "不适用" in compact:
        return "na"

    if any(token in compact for token in ("×", "✗", "✕", "✖", "✘", "❌", "不符合")):
        return "no"

    if any(token in compact for token in ("√", "✓", "✔", "✅")):
        return "yes"

    if compact == "符合":
        return "yes"

    return None


def _normalize_indicator_value(value: Any) -> Any:
    state = _parse_yn_na(value)
    if state == "yes":
        return "√"
    if state == "no":
        return "×"
    if state == "na":
        return NA_MARK
    return value


def calculate_technical_object_score(
    d_value: Any,
    a_value: Any,
    k_value: Any,
    *, 
    ra: float = 1.0,
    rk: float = 1.0,
) -> Optional[Union[str, int, float]]:
    """
    固定评分函数（技术要求）：
    - D="/": "/"
    - D="×": 0
    - D="√" 时基于 A/K 组合赋值，并支持 Ra/Rk 修正参数。
    """
    print(f"[评分计算] 开始计算技术指标评分: D={d_value}, A={a_value}, K={k_value}, Ra={ra}, Rk={rk}")
    d_state = _parse_yn_na(d_value)
    if d_state == "na":
        print(f"[评分计算] 技术指标评分结果: 不适用")
        return NA_MARK
    if d_state == "no":
        print(f"[评分计算] 技术指标评分结果: 0")
        return 0
    if d_state != "yes":
        return None

    a_state = _parse_yn_na(a_value)
    k_state = _parse_yn_na(k_value)

    # D 已判定为有效应用时，A/K 出现 "/" 视为不满足
    if a_state == "na":
        a_state = "no"
    if k_state == "na":
        k_state = "no"

    if a_state not in {"yes", "no"} or k_state not in {"yes", "no"}:
        return None

    ra = max(float(ra), 0.0)
    rk = max(float(rk), 0.0)

    if a_state == "yes" and k_state == "yes":
        result = 1
    elif a_state == "yes" and k_state == "no":
        result = _format_score_number(0.5 * rk)
    elif a_state == "no" and k_state == "yes":
        result = _format_score_number(0.5 * ra)
    else:
        result = _format_score_number(0.25 * ra * rk)
    print(f"[评分计算] 技术指标评分结果: {result}")
    return result


def calculate_management_indicator_score(result_value: Any) -> Optional[Union[str, int, float]]:
    text = "" if result_value is None else str(result_value).strip()
    print(f"[评分计算] 开始计算管理指标评分: {text}")
    mapping: Dict[str, Union[str, int, float]] = {
        "符合": 1,
        "部分符合": 0.5,
        "基本符合": 0.5,
        "不符合": 0,
        "不适用": NA_MARK,
        "/": NA_MARK,
        "／": NA_MARK,
        "N/A": NA_MARK,
        "n/a": NA_MARK,
    }
    result = mapping.get(text)
    print(f"[评分计算] 管理指标评分结果: {result}")
    return result


def calculate_average_score(values: List[Any]) -> Union[str, int, float]:
    print(f"[评分计算] 开始计算平均分: {values}")
    numeric_values: List[float] = []
    for value in values:
        number = _to_float(value)
        if number is not None:
            numeric_values.append(number)

    if not numeric_values:
        print(f"[评分计算] 平均分结果: 不适用")
        return NA_MARK
    result = _format_score_number(sum(numeric_values) / len(numeric_values))
    print(f"[评分计算] 平均分结果: {result}")
    return result


def calculate_compensated_score(base_score: Any, pa_score: Any) -> Optional[Union[str, int, float]]:
    """
    A.4 跨层弥补（仅在 PB=0 时触发）：Score = MAX(0.5*PA, PB)。
    """
    print(f"[评分计算] 开始计算弥补评分: base_score={base_score}, pa_score={pa_score}")
    pb = _to_float(base_score)
    pa = _to_float(pa_score)
    if pb is None or pa is None:
        print(f"[评分计算] 弥补评分结果: None")
        return None
    if abs(pb) > 1e-12:
        result = _format_score_number(pb)
        print(f"[评分计算] 弥补评分结果: {result}")
        return result
    result = _format_score_number(max(0.5 * pa, pb))
    print(f"[评分计算] 弥补评分结果: {result}")
    return result


def _extract_appendix_table(chapter_payload: Any, preferred_key: Optional[str] = None) -> Optional[Dict[str, Any]]:
    if not isinstance(chapter_payload, dict):
        return None
    if preferred_key and isinstance(chapter_payload.get(preferred_key), dict):
        return chapter_payload[preferred_key]
    for key, value in chapter_payload.items():
        if isinstance(value, dict) and key.startswith("var_A_"):
            return value
    return None


def _normalize_technical_table(table_data: Dict[str, Any]) -> None:
    for unit_data in table_data.values():
        if not isinstance(unit_data, dict):
            continue

        rooms = unit_data.get("rooms")
        if not isinstance(rooms, list):
            continue

        room_scores: List[Any] = []
        for room in rooms:
            if not isinstance(room, dict):
                continue

            # 先将输入归一化，避免 "×（不符合）"、"1/0" 等写法导致评分分支漏判
            room["v2"] = _normalize_indicator_value(room.get("v2"))
            room["v3"] = _normalize_indicator_value(room.get("v3"))
            room["v4"] = _normalize_indicator_value(room.get("v4"))

            ra = _to_float(room.get("ra"))
            rk = _to_float(room.get("rk"))
            if ra is None:
                ra = 1.0
            if rk is None:
                rk = 1.0

            computed_score = calculate_technical_object_score(
                room.get("v2"),
                room.get("v3"),
                room.get("v4"),
                ra=ra,
                rk=rk,
            )

            if computed_score is None:
                normalized_existing = _normalize_existing_score(room.get("score"))
                if normalized_existing is None:
                    print(
                        f"[评分计算][警告] 技术项评分无法解析，按0分处理: "
                        f"name={room.get('name')}, v2={room.get('v2')}, v3={room.get('v3')}, v4={room.get('v4')}, score={room.get('score')}"
                    )
                    computed_score = 0
                else:
                    computed_score = normalized_existing

            room["score"] = computed_score
            room_scores.append(computed_score)

        unit_data["score"] = calculate_average_score(room_scores)


def _apply_a4_compensation(a4_table: Dict[str, Any], a2_table: Optional[Dict[str, Any]]) -> None:
    if not isinstance(a2_table, dict):
        return

    compensation_map = {
        "transmission_confidentiality": "data_confidentiality",
        "transmission_integrity": "comm_integrity",
    }

    for a4_unit_name, a2_unit_name in compensation_map.items():
        a4_unit = a4_table.get(a4_unit_name)
        a2_unit = a2_table.get(a2_unit_name)
        if not isinstance(a4_unit, dict) or not isinstance(a2_unit, dict):
            continue

        a4_rooms = a4_unit.get("rooms")
        a2_rooms = a2_unit.get("rooms")
        if not isinstance(a4_rooms, list) or not isinstance(a2_rooms, list):
            continue

        pa_candidates: List[Dict[str, Any]] = []
        for room in a2_rooms:
            if not isinstance(room, dict):
                continue
            score = _to_float(room.get("score"))
            if score is None:
                continue
            pa_candidates.append(
                {
                    "name": str(room.get("name") or "").strip(),
                    "score": score,
                }
            )

        if not pa_candidates:
            continue

        pa_scores = [candidate["score"] for candidate in pa_candidates]

        def _pick_pa_for_room(room_obj: Dict[str, Any], list_idx: int) -> Optional[float]:
            room_name = str(room_obj.get("name") or "").strip()
            room_v1 = str(room_obj.get("v1") or "")

            # 1) 优先按名称精确匹配
            if room_name:
                for candidate in pa_candidates:
                    if room_name == candidate["name"]:
                        return candidate["score"]

            # 2) 再按 v1 文本中包含 A.2 信道名匹配
            for candidate in pa_candidates:
                candidate_name = candidate["name"]
                if candidate_name and candidate_name in room_v1:
                    return candidate["score"]

            # 3) 兜底按 idx / 列表顺序
            room_idx = room_obj.get("idx")
            if isinstance(room_idx, int) and 1 <= room_idx <= len(pa_scores):
                return pa_scores[room_idx - 1]
            if list_idx < len(pa_scores):
                return pa_scores[list_idx]
            return max(pa_scores)

        for idx, room in enumerate(a4_rooms):
            if not isinstance(room, dict):
                continue

            # 按提示词规则，仅当应用层原始分为 0 才允许跨层弥补
            base_score = _to_float(room.get("score"))
            if base_score is None or abs(base_score) > 1e-12:
                continue

            pa = _pick_pa_for_room(room, idx)
            compensated = calculate_compensated_score(base_score, pa)
            if compensated is not None:
                room["score"] = compensated

        a4_unit["score"] = calculate_average_score(
            [room.get("score") for room in a4_rooms if isinstance(room, dict)]
        )


def _normalize_management_table(table_data: Dict[str, Any]) -> None:
    indicator_scores: List[Any] = []
    for indicator_name, indicator in table_data.items():
        if indicator_name == "score" or not isinstance(indicator, dict):
            continue

        score = calculate_management_indicator_score(indicator.get("v2"))
        if score is None:
            score = _normalize_existing_score(indicator.get("v3"))
        if score is None:
            print(
                f"[评分计算][警告] 管理项评分无法解析，按0分处理: "
                f"indicator={indicator_name}, v2={indicator.get('v2')}, v3={indicator.get('v3')}"
            )
            score = 0

        indicator["v3"] = score
        indicator_scores.append(score)

    table_data["score"] = calculate_average_score(indicator_scores)


def normalize_appendix_scores(
    chapter_id: str, chapter_payload: Any, generated_data: Optional[Dict[str, Any]] = None
) -> Any:
    """
    统一打分入口：对附录 A.1~A.8 的评分赋值和均值计算进行固定化处理。
    """
    if not isinstance(chapter_payload, dict):
        return chapter_payload

    generated_data = generated_data or {}
    table_data = _extract_appendix_table(chapter_payload)
    if not isinstance(table_data, dict):
        return chapter_payload

    # 只对 A.1~A.8 进行评分计算并输出日志
    if chapter_id in TECHNICAL_APPENDIX_IDS or chapter_id in MANAGEMENT_APPENDIX_IDS:
        print(f"[评分计算] 开始处理附录 {chapter_id} 的评分")
    
    if chapter_id in TECHNICAL_APPENDIX_IDS:
        _normalize_technical_table(table_data)
        if chapter_id == "appendix_a_4":
            a2_table = _extract_appendix_table(
                generated_data.get("appendix_a_2", {}),
                preferred_key="var_A_2_table_1",
            )
            _apply_a4_compensation(table_data, a2_table)
        return chapter_payload

    if chapter_id in MANAGEMENT_APPENDIX_IDS:
        _normalize_management_table(table_data)
        return chapter_payload

    return chapter_payload
       #111
       
