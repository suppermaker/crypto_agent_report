from __future__ import annotations

import math
import re
import unicodedata
from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import Any, Mapping

from .identity import build_claim_id
from .schema import FIELD_DEFINITIONS
from .types import ConstraintViolation, ExtractedClaim, FieldClaim, FieldDefinition, ResolvedClaim, TextEvidenceAnchor, TextSegment

_NUMBER_PATTERN = re.compile(r"[+-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?")
_SCALED_NUMBER_PATTERN = re.compile(
    r"[+-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?"
    r"(?:\s*[十百千万亿](?:\s*(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?)?)*"
)
_IDENTIFIER_PATTERN = re.compile(r"[A-Za-z0-9]+(?:[-._/:][A-Za-z0-9]+)*")
_DATE_PATTERNS = (
    re.compile(r"(?P<year>\d{4})/(?P<month>\d{1,2})/(?P<day>\d{1,2})"),
    re.compile(r"(?P<year>\d{4})-(?P<month>\d{1,2})-(?P<day>\d{1,2})"),
    re.compile(r"(?P<year>\d{4})年(?P<month>\d{1,2})月(?P<day>\d{1,2})日"),
)
_NUMBER_MULTIPLIERS = {"百": Decimal(100), "千": Decimal(1_000), "万": Decimal(10_000), "亿": Decimal(100_000_000)}


class ClaimValidationError(ValueError):
    pass


def validate_resolved_constraints(
    claims: tuple[ResolvedClaim, ...] | list[ResolvedClaim],
    *,
    definitions: Mapping[str, FieldDefinition] = FIELD_DEFINITIONS,
) -> None:
    _, violations = apply_resolved_constraints(claims, definitions=definitions)
    if violations:
        raise ClaimValidationError(violations[0].message)


def apply_resolved_constraints(
    claims: tuple[ResolvedClaim, ...] | list[ResolvedClaim],
    *,
    definitions: Mapping[str, FieldDefinition] = FIELD_DEFINITIONS,
) -> tuple[tuple[ResolvedClaim, ...], tuple[ConstraintViolation, ...]]:
    """Mark dependency-invalid claims while retaining value and evidence for audit."""
    retained = list(claims)
    violations: dict[tuple[str, str, str], ConstraintViolation] = {}
    while True:
        accepted = {claim.field_path: claim.value for claim in retained if claim.status == "accepted"}
        invalid_paths: set[str] = set()
        for field_path in sorted(accepted):
            definition = definitions[field_path]
            for constraint in definition.constraints:
                kind = str(constraint.get("kind") or "")
                dependency = str(constraint["field_path"])
                if not _constraint_satisfied(
                    constraint,
                    accepted.get(dependency),
                    field_value=accepted[field_path],
                ):
                    invalid_paths.add(field_path)
                    key = (field_path, dependency, kind)
                    violations.setdefault(
                        key,
                        ConstraintViolation(
                            field_path=field_path,
                            dependency_field_path=dependency,
                            kind=kind,
                            message=f"field_dependency_not_satisfied:{field_path}:{dependency}",
                        ),
                    )
        if not invalid_paths:
            break
        retained = [
            claim.model_copy(update={"status": "constraint_violated", "resolution_reason": "field_dependency_not_satisfied"})
            if claim.field_path in invalid_paths else claim
            for claim in retained
        ]
    return tuple(retained), tuple(violations[key] for key in sorted(violations))


def _constraint_satisfied(
    constraint: Mapping[str, Any], dependency_value: Any, *, field_value: Any
) -> bool:
    kind = constraint.get("kind")
    if kind == "requires_value":
        return dependency_value in constraint.get("allowed", [])
    if kind == "contains_value":
        return isinstance(dependency_value, str) and any(
            item in dependency_value.split("、") for item in constraint.get("allowed", [])
        )
    if kind == "matches_pattern":
        return isinstance(dependency_value, str) and re.fullmatch(
            str(constraint["pattern"]), dependency_value
        ) is not None
    if kind == "integer_capture_equals":
        if not isinstance(dependency_value, str) or isinstance(field_value, bool) or not isinstance(field_value, int):
            return False
        match = re.fullmatch(str(constraint["pattern"]), dependency_value)
        return match is not None and int(match.group("value")) == field_value
    raise ClaimValidationError(f"unsupported_field_constraint:{kind}")


def validate_extracted_claim(
    claim: ExtractedClaim,
    *,
    segments: Mapping[str, TextSegment],
    extractor_run_id: str,
    allowed_field_paths: set[str] | frozenset[str] | None = None,
    definitions: Mapping[str, FieldDefinition] = FIELD_DEFINITIONS,
) -> FieldClaim:
    if allowed_field_paths is not None and claim.field_path not in allowed_field_paths:
        raise ClaimValidationError(f"field_not_allowed:{claim.field_path}")
    definition = definitions.get(claim.field_path)
    if definition is None:
        raise ClaimValidationError(f"unknown_field:{claim.field_path}")
    _validate_value(claim.value, definition.value_schema, path=claim.field_path)
    if definition.cardinality == "entity_property_many" and not claim.entity_id:
        raise ClaimValidationError(f"missing_entity_id:{claim.field_path}")
    if definition.cardinality != "entity_property_many" and claim.entity_id is not None:
        raise ClaimValidationError(f"unexpected_entity_id:{claim.field_path}")
    if not claim.evidence:
        raise ClaimValidationError(f"missing_evidence:{claim.field_path}")
    _validate_evidence_coverage(claim, definition)

    anchors: list[TextEvidenceAnchor] = []
    for evidence in claim.evidence:
        segment = segments.get(evidence.segment_id)
        if segment is None:
            raise ClaimValidationError(f"unknown_segment:{evidence.segment_id}")
        match_starts = _all_occurrences(segment.text, evidence.quote)
        if not match_starts:
            raise ClaimValidationError(f"quote_not_found:{evidence.segment_id}")
        for match_start in match_starts:
            match_end = match_start + len(evidence.quote)
            anchors.append(
                TextEvidenceAnchor(
                    source_id=segment.source_id,
                    source_name=segment.source_name,
                    segment_id=segment.segment_id,
                    quote=evidence.quote,
                    segment_char_start=match_start,
                    segment_char_end=match_end,
                    source_char_start=segment.char_start + match_start,
                    source_char_end=segment.char_start + match_end,
                    entity_index=evidence.entity_index,
                    property_path=evidence.property_path,
                )
            )
    evidence_anchors = anchors
    anchors = _validate_value_evidence_support(claim, definition, anchors, segments)
    if definition.cardinality == "entity_property_many":
        _validate_entity_identity_support(claim, definition, evidence_anchors, anchors)
    anchor_payloads = [anchor.model_dump(mode="json") for anchor in anchors]
    return FieldClaim(
        claim_id=build_claim_id(
            field_path=claim.field_path,
            value=claim.value,
            anchors=anchor_payloads,
            extractor_run_id=extractor_run_id,
            entity_id=claim.entity_id,
        ),
        field_path=claim.field_path,
        value=claim.value,
        anchors=tuple(anchors),
        entity_id=claim.entity_id,
        extractor_run_id=extractor_run_id,
    )


def _validate_entity_identity_support(
    claim: ExtractedClaim,
    definition: FieldDefinition,
    evidence_anchors: list[TextEvidenceAnchor],
    value_anchors: list[TextEvidenceAnchor],
) -> None:
    """Bind every team-member property to an explicitly quoted member name."""
    entity_id = str(claim.entity_id or "")
    if definition.legacy_key == "assessment_team_member_name" and claim.value != entity_id:
        raise ClaimValidationError(f"entity_id_must_equal_member_name:{claim.field_path}")
    identity = _normalize_match_text(entity_id)
    statements = [
        anchor for anchor in evidence_anchors
        if identity in _normalize_match_text(anchor.quote)
    ]
    if any(
        not any(
            statement.segment_id == value_anchor.segment_id
            and statement.segment_char_start <= value_anchor.segment_char_start
            and statement.segment_char_end >= value_anchor.segment_char_end
            for statement in statements
        )
        for value_anchor in value_anchors
    ):
        raise ClaimValidationError(f"entity_identity_not_supported_by_evidence:{claim.field_path}")


def _validate_evidence_coverage(claim: ExtractedClaim, definition: FieldDefinition) -> None:
    if definition.cardinality != "many":
        if any(item.entity_index is not None or item.property_path is not None for item in claim.evidence):
            raise ClaimValidationError(f"unexpected_property_evidence:{claim.field_path}")
        return
    if not isinstance(claim.value, list):
        return
    expected = {
        (index, str(property_name))
        for index, entity in enumerate(claim.value)
        if isinstance(entity, dict)
        for property_name, value in entity.items()
        if value not in (None, "", [], {})
    }
    actual = {(item.entity_index, item.property_path) for item in claim.evidence}
    missing = sorted(expected - actual)
    if missing:
        raise ClaimValidationError(f"missing_property_evidence:{claim.field_path}:{missing}")
    extra = sorted(actual - expected, key=lambda item: (item[0] is None, item[0] or -1, item[1] or ""))
    if extra:
        raise ClaimValidationError(f"unexpected_property_evidence:{claim.field_path}:{extra}")


def _validate_value_evidence_support(
    claim: ExtractedClaim,
    definition: FieldDefinition,
    anchors: list[TextEvidenceAnchor],
    segments: Mapping[str, TextSegment],
) -> list[TextEvidenceAnchor]:
    if definition.cardinality == "many" and isinstance(claim.value, list):
        evidence_by_property: dict[tuple[int | None, str | None], list[TextEvidenceAnchor]] = {}
        for anchor in anchors:
            evidence_by_property.setdefault((anchor.entity_index, anchor.property_path), []).append(anchor)
        selected: list[TextEvidenceAnchor] = []
        for entity_index, entity in enumerate(claim.value):
            if not isinstance(entity, dict):
                continue
            for property_name, value in entity.items():
                if value in (None, "", [], {}):
                    continue
                property_anchors = evidence_by_property.get((entity_index, str(property_name)), [])
                property_schema = definition.value_schema["items"]["properties"][property_name]
                supported = _supporting_anchors(value, property_anchors, property_schema, segments)
                if not supported:
                    raise ClaimValidationError(
                        f"value_not_supported_by_evidence:{claim.field_path}[{entity_index}].{property_name}"
                    )
                selected.extend(supported)
        return _unique_anchors(selected)
    supported = _supporting_anchors(claim.value, anchors, definition.value_schema, segments)
    if not supported:
        raise ClaimValidationError(f"value_not_supported_by_evidence:{claim.field_path}")
    return _unique_anchors(supported)


def _supporting_anchors(
    value: Any,
    anchors: list[TextEvidenceAnchor],
    schema: Mapping[str, Any],
    segments: Mapping[str, TextSegment],
) -> list[TextEvidenceAnchor]:
    if not anchors:
        return []
    if schema.get("format") == "date" and isinstance(value, str):
        expected = _parse_date(value)
        return [anchor for anchor in anchors if _date_anchor_value(anchor, segments) == expected]
    if "allowedTokens" in schema and isinstance(value, str):
        separator = str(schema.get("separator", "、"))
        options = [item for item in value.split(separator) if item]
        if not options:
            return []
        selected: list[TextEvidenceAnchor] = []
        allowed = tuple(str(item) for item in schema["allowedTokens"])
        for option in options:
            matches = _option_supporting_anchors(
                option, anchors, segments, allowed, enforce_cjk_boundary=True
            )
            if not matches:
                return []
            selected.extend(matches)
        return _unique_anchors(selected)
    if isinstance(value, list):
        if not value:
            return []
        item_schema = schema.get("items", {})
        selected: list[TextEvidenceAnchor] = []
        for item in value:
            matches = _supporting_anchors(item, anchors, item_schema, segments)
            if not matches:
                return []
            selected.extend(matches)
        return _unique_anchors(selected)
    if isinstance(value, dict):
        properties = schema.get("properties", {})
        selected: list[TextEvidenceAnchor] = []
        for key, item in value.items():
            if item in (None, "", [], {}):
                continue
            matches = _supporting_anchors(item, anchors, properties.get(key, {}), segments)
            if not matches:
                return []
            selected.extend(matches)
        return _unique_anchors(selected)
    if isinstance(value, bool):
        return [
            anchor
            for anchor in anchors
            if _boolean_anchor_value(anchor, segments) is value
        ]
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        expected = Decimal(str(value))
        return [anchor for anchor in anchors if _numeric_anchor_value(anchor, segments) == expected]
    if "enum" in schema and isinstance(value, str):
        return _option_supporting_anchors(
            value, anchors, segments, tuple(str(item) for item in schema["enum"]), binary_enum=True
        )
    expected = _normalize_match_text(str(value))
    selected = [anchor for anchor in anchors if _normalize_match_text(anchor.quote) == expected]
    if _IDENTIFIER_PATTERN.fullmatch(str(value)):
        selected = [anchor for anchor in selected if _identifier_anchor_value(anchor, segments) == expected]
    elif str(value) and str(value)[-1].isascii() and str(value)[-1].isalnum():
        selected = [anchor for anchor in selected if _ascii_edge_is_complete(anchor, segments, trailing=True)]
    elif str(value) and str(value)[0].isascii() and str(value)[0].isalnum():
        selected = [anchor for anchor in selected if _ascii_edge_is_complete(anchor, segments, trailing=False)]
    return selected


def _option_supporting_anchors(
    value: str,
    anchors: list[TextEvidenceAnchor],
    segments: Mapping[str, TextSegment],
    options: tuple[str, ...],
    *,
    binary_enum: bool = False,
    enforce_cjk_boundary: bool = False,
) -> list[TextEvidenceAnchor]:
    normalized_value = _normalize_match_text(value)
    normalized_options = tuple(_normalize_match_text(option) for option in options)
    selected: list[TextEvidenceAnchor] = []
    for anchor in anchors:
        segment_text = segments[anchor.segment_id].text
        for relative_start, relative_end in _normalized_spans(anchor.quote, normalized_value):
            start = anchor.segment_char_start + relative_start
            end = anchor.segment_char_start + relative_end
            overlapping: list[str] = []
            for option in normalized_options:
                for option_start, option_end in _normalized_spans(segment_text, option):
                    if option_start <= start and option_end >= end:
                        overlapping.append(option)
            if not overlapping or max(overlapping, key=len) != normalized_value:
                continue
            probe = anchor.model_copy(
                update={"segment_char_start": start, "segment_char_end": end, "quote": segment_text[start:end]}
            )
            if _IDENTIFIER_PATTERN.fullmatch(value):
                if _identifier_anchor_value(probe, segments) != normalized_value:
                    continue
            elif enforce_cjk_boundary and end < len(segment_text) and _is_cjk(segment_text[end]) and segment_text[end] not in {"和", "与", "及"}:
                continue
            if binary_enum and set(normalized_options) == {"是", "否"} and _binary_enum_is_interrogative_or_negated(
                segment_text, start, end
            ):
                continue
            selected.append(anchor)
            break
    return _unique_anchors(selected)


def _normalization_map(text: str) -> tuple[str, list[int]]:
    normalized_parts: list[str] = []
    raw_indices: list[int] = []
    for index, character in enumerate(text):
        normalized = _normalize_match_text(character)
        normalized_parts.append(normalized)
        raw_indices.extend([index] * len(normalized))
    return "".join(normalized_parts), raw_indices


def _normalized_spans(text: str, normalized_token: str) -> list[tuple[int, int]]:
    normalized_text, raw_indices = _normalization_map(text)
    spans: list[tuple[int, int]] = []
    for match in re.finditer(re.escape(normalized_token), normalized_text):
        spans.append((raw_indices[match.start()], raw_indices[match.end() - 1] + 1))
    return spans


def _numeric_anchor_value(
    anchor: TextEvidenceAnchor, segments: Mapping[str, TextSegment]
) -> Decimal | None:
    raw_text = segments[anchor.segment_id].text
    text = _normalize_match_text(raw_text)
    normalized_start = len(_normalize_match_text(raw_text[: anchor.segment_char_start]))
    normalized_end = len(_normalize_match_text(raw_text[: anchor.segment_char_end]))
    containing = [
        match
        for match in _SCALED_NUMBER_PATTERN.finditer(text)
        if match.start() < normalized_end and match.end() > normalized_start
    ]
    if len(containing) != 1:
        return None
    try:
        value = _parse_scaled_number(containing[0].group(0))
    except InvalidOperation:
        return None
    return value


def _parse_scaled_number(expression: str) -> Decimal:
    tokens = re.findall(r"[+-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?|[十百千万亿]", expression)
    total = Decimal(0)
    section = Decimal(0)
    pending: Decimal | None = None
    index = 0
    while index < len(tokens):
        token = tokens[index]
        if token not in _NUMBER_MULTIPLIERS:
            if pending is not None:
                raise InvalidOperation("adjacent numbers require an explicit unit")
            pending = Decimal(token.replace(",", ""))
            index += 1
            continue
        unit = _NUMBER_MULTIPLIERS[token]
        if unit < Decimal(10_000):
            section += (pending if pending is not None else Decimal(1)) * unit
            pending = None
        else:
            section += pending if pending is not None else Decimal(0)
            pending = None
            if section == 0:
                section = Decimal(1)
            total += section * unit
            section = Decimal(0)
        index += 1
    return total + section + (pending if pending is not None else Decimal(0))


def _date_anchor_value(
    anchor: TextEvidenceAnchor, segments: Mapping[str, TextSegment]
) -> tuple[int, int, int] | None:
    raw_text = segments[anchor.segment_id].text
    normalized_text, raw_indices = _normalization_map(raw_text)
    containing: list[tuple[int, int, int]] = []
    for pattern in _DATE_PATTERNS:
        for match in pattern.finditer(normalized_text):
            raw_start = raw_indices[match.start()]
            raw_end = raw_indices[match.end() - 1] + 1
            if not (raw_start <= anchor.segment_char_start and raw_end >= anchor.segment_char_end):
                continue
            before = raw_text[raw_start - 1] if raw_start else ""
            after = raw_text[raw_end] if raw_end < len(raw_text) else ""
            if (before and before.isascii() and before.isalnum()) or (
                after and after.isascii() and after.isalnum()
            ):
                continue
            values = tuple(int(match.group(name)) for name in ("year", "month", "day"))
            try:
                datetime(*values)
            except ValueError:
                continue
            containing.append(values)
    return containing[0] if len(set(containing)) == 1 else None


def _identifier_anchor_value(
    anchor: TextEvidenceAnchor, segments: Mapping[str, TextSegment]
) -> str | None:
    raw_text = segments[anchor.segment_id].text
    text = _normalize_match_text(raw_text)
    normalized_start = len(_normalize_match_text(raw_text[: anchor.segment_char_start]))
    normalized_end = len(_normalize_match_text(raw_text[: anchor.segment_char_end]))
    containing = [
        match.group(0)
        for match in _IDENTIFIER_PATTERN.finditer(text)
        if match.start() <= normalized_start and match.end() >= normalized_end
    ]
    return _normalize_match_text(containing[0]) if len(containing) == 1 else None


def _ascii_edge_is_complete(
    anchor: TextEvidenceAnchor,
    segments: Mapping[str, TextSegment],
    *,
    trailing: bool,
) -> bool:
    text = segments[anchor.segment_id].text
    neighbor_index = anchor.segment_char_end if trailing else anchor.segment_char_start - 1
    if neighbor_index < 0 or neighbor_index >= len(text):
        return True
    neighbor = text[neighbor_index]
    return not (neighbor.isascii() and (neighbor.isalnum() or neighbor in "-._/:"))


def _boolean_anchor_value(
    anchor: TextEvidenceAnchor, segments: Mapping[str, TextSegment]
) -> bool | None:
    token = _normalize_match_text(anchor.quote)
    text = segments[anchor.segment_id].text
    if token in {"true", "false"}:
        identifier = _identifier_anchor_value(anchor, segments)
        return token == "true" if identifier == token else None
    if token not in {"是", "否"}:
        return None
    if _binary_enum_is_interrogative_or_negated(
        text, anchor.segment_char_start, anchor.segment_char_end
    ):
        return None
    return token == "是"


def _parse_date(text: str) -> tuple[int, int, int] | None:
    text = _normalize_match_text(text)
    parsed: set[tuple[int, int, int]] = set()
    for pattern in _DATE_PATTERNS:
        for match in pattern.finditer(text):
            values = tuple(int(match.group(name)) for name in ("year", "month", "day"))
            try:
                datetime(*values)
            except ValueError:
                continue
            parsed.add(values)
    return next(iter(parsed)) if len(parsed) == 1 else None


def _unique_anchors(anchors: list[TextEvidenceAnchor]) -> list[TextEvidenceAnchor]:
    output: list[TextEvidenceAnchor] = []
    seen: set[tuple[Any, ...]] = set()
    for anchor in anchors:
        identity = (
            anchor.segment_id,
            anchor.segment_char_start,
            anchor.segment_char_end,
            anchor.entity_index,
            anchor.property_path,
        )
        if identity not in seen:
            seen.add(identity)
            output.append(anchor)
    return output


def _binary_enum_is_interrogative_or_negated(text: str, start: int, end: int) -> bool:
    before = text[start - 1] if start else ""
    after = text[end] if end < len(text) else ""
    if text[start:end] == "是":
        return before in {"不", "否"} or after in {"不", "否"}
    return before == "是"


def _is_cjk(character: str) -> bool:
    codepoint = ord(character)
    return 0x3400 <= codepoint <= 0x9FFF or 0xF900 <= codepoint <= 0xFAFF


def _normalize_match_text(value: str) -> str:
    return unicodedata.normalize("NFKC", str(value)).casefold()


def _all_occurrences(text: str, quote: str) -> list[int]:
    starts: list[int] = []
    offset = 0
    while True:
        index = text.find(quote, offset)
        if index < 0:
            return starts
        starts.append(index)
        offset = index + 1


def _validate_value(value: Any, schema: Mapping[str, Any], *, path: str) -> None:
    expected = schema.get("type")
    if expected == "string":
        if not isinstance(value, str):
            raise ClaimValidationError(f"invalid_type:{path}:expected_string")
        if len(value) < int(schema.get("minLength", 0)):
            raise ClaimValidationError(f"string_too_short:{path}")
    elif expected == "integer":
        if isinstance(value, bool) or not isinstance(value, int):
            raise ClaimValidationError(f"invalid_type:{path}:expected_integer")
        if "minimum" in schema and value < schema["minimum"]:
            raise ClaimValidationError(f"value_below_minimum:{path}")
    elif expected == "number":
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ClaimValidationError(f"invalid_type:{path}:expected_number")
    elif expected == "boolean":
        if not isinstance(value, bool):
            raise ClaimValidationError(f"invalid_type:{path}:expected_boolean")
    elif expected == "array":
        if not isinstance(value, list):
            raise ClaimValidationError(f"invalid_type:{path}:expected_array")
        if len(value) < int(schema.get("minItems", 0)):
            raise ClaimValidationError(f"array_too_short:{path}")
        for index, item in enumerate(value):
            _validate_value(item, schema["items"], path=f"{path}[{index}]")
    elif expected == "object":
        if not isinstance(value, dict):
            raise ClaimValidationError(f"invalid_type:{path}:expected_object")
        properties = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            unknown = set(value) - set(properties)
            if unknown:
                raise ClaimValidationError(f"unknown_properties:{path}:{sorted(unknown)}")
        missing = set(schema.get("required", ())) - set(value)
        if missing:
            raise ClaimValidationError(f"missing_properties:{path}:{sorted(missing)}")
        for key, item in value.items():
            if key in properties:
                _validate_value(item, properties[key], path=f"{path}.{key}")
    else:
        raise ClaimValidationError(f"unsupported_schema_type:{path}:{expected}")

    if "enum" in schema and value not in schema["enum"]:
        raise ClaimValidationError(f"value_not_in_enum:{path}")
    if "pattern" in schema and isinstance(value, str) and re.fullmatch(str(schema["pattern"]), value) is None:
        raise ClaimValidationError(f"value_does_not_match_pattern:{path}")
    if "pattern" in schema and isinstance(value, str) and schema["pattern"].startswith("^\\d{4}/"):
        try:
            datetime.strptime(value, "%Y/%m/%d")
        except ValueError as exc:
            raise ClaimValidationError(f"invalid_calendar_date:{path}") from exc
    if "allowedTokens" in schema and isinstance(value, str):
        separator = str(schema.get("separator", "、"))
        values = [item for item in value.split(separator) if item]
        if not values or any(item not in schema["allowedTokens"] for item in values):
            raise ClaimValidationError(f"value_contains_unknown_option:{path}")
