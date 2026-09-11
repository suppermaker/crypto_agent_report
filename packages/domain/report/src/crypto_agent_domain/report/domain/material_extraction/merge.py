from __future__ import annotations

from collections import defaultdict
from typing import Iterable, Mapping

from .identity import canonical_json
from .schema import FIELD_DEFINITIONS
from .types import FieldClaim, ResolvedClaim, TextEvidenceAnchor


def merge_claims(
    claims: Iterable[FieldClaim],
    *,
    source_precedence: Mapping[str, int] | None = None,
    source_supersedes: Mapping[str, str] | None = None,
) -> tuple[ResolvedClaim, ...]:
    grouped: dict[tuple[str, str | None], list[FieldClaim]] = defaultdict(list)
    for claim in claims:
        if claim.validation_status == "accepted":
            grouped[(claim.field_path, claim.entity_id)].append(claim)

    output: list[ResolvedClaim] = []
    for (field_path, entity_id), candidates in sorted(grouped.items(), key=lambda item: (item[0][0], item[0][1] or "")):
        definition = FIELD_DEFINITIONS.get(field_path)
        if definition is None:
            raise ValueError(f"unknown field cannot be merged: {field_path}")
        if definition.cardinality == "many" and entity_id is None:
            collection_result = _merge_collection(
                field_path,
                candidates,
                definition.entity_identity_fields,
                source_precedence or {},
                source_supersedes or {},
            )
            if collection_result is not None:
                output.append(collection_result)
                continue
        by_value: dict[str, list[FieldClaim]] = defaultdict(list)
        for candidate in candidates:
            by_value[canonical_json(candidate.value)].append(candidate)
        if len(by_value) == 1:
            same_value = next(iter(by_value.values()))
            output.append(_accepted(field_path, entity_id, same_value, reason="identical_values_merged"))
            continue

        supersession_winner = _supersession_winner(by_value, source_supersedes or {})
        if supersession_winner is not None:
            output.append(_accepted(field_path, entity_id, supersession_winner, reason="explicit_source_supersession"))
            continue

        winner = _precedence_winner(by_value, source_precedence or {})
        if winner is not None:
            output.append(_accepted(field_path, entity_id, winner, reason="explicit_source_precedence"))
            continue
        output.append(
            ResolvedClaim(
                field_path=field_path,
                entity_id=entity_id,
                status="conflicted",
                value=None,
                candidate_claim_ids=tuple(sorted(candidate.claim_id for candidate in candidates)),
                candidate_claims=tuple(sorted(candidates, key=lambda candidate: candidate.claim_id)),
                anchors=_unique_anchors(anchor for candidate in candidates for anchor in candidate.anchors),
                resolution_reason="equal_authority_values_conflict",
            )
        )
    return tuple(output)


def _supersession_winner(
    by_value: Mapping[str, list[FieldClaim]], source_supersedes: Mapping[str, str]
) -> list[FieldClaim] | None:
    if not source_supersedes:
        return None
    value_sources = {
        value: {anchor.source_id for claim in claims for anchor in claim.anchors}
        for value, claims in by_value.items()
    }

    def supersedes(descendant: str, ancestor: str) -> bool:
        seen: set[str] = set()
        cursor = descendant
        while cursor in source_supersedes:
            if cursor in seen:
                raise ValueError("source supersession graph contains a cycle")
            seen.add(cursor)
            cursor = source_supersedes[cursor]
            if cursor == ancestor:
                return True
        return False

    winners: list[str] = []
    for candidate_value, candidate_sources in value_sources.items():
        other_sources = {
            source
            for value, sources in value_sources.items()
            if value != candidate_value
            for source in sources
        }
        if other_sources and all(
            any(supersedes(candidate, other) for candidate in candidate_sources)
            for other in other_sources
        ):
            winners.append(candidate_value)
    return by_value[winners[0]] if len(winners) == 1 else None


def _merge_collection(
    field_path: str,
    candidates: list[FieldClaim],
    identity_fields: tuple[str, ...],
    source_precedence: Mapping[str, int],
    source_supersedes: Mapping[str, str],
) -> ResolvedClaim | None:
    if not identity_fields or any(not isinstance(candidate.value, list) for candidate in candidates):
        return None
    raw_entities: list[tuple[dict[str, object], FieldClaim, int]] = []
    for candidate in candidates:
        for item_index, item in enumerate(candidate.value):
            if not isinstance(item, dict):
                return None
            raw_entities.append((item, candidate, item_index))

    entities, ambiguous = _partition_collection_entities(raw_entities, identity_fields)
    if ambiguous:
        return ResolvedClaim(
            field_path=field_path,
            status="conflicted",
            value=None,
            candidate_claim_ids=tuple(sorted(claim.claim_id for claim in candidates)),
            candidate_claims=tuple(sorted(candidates, key=lambda claim: claim.claim_id)),
            anchors=_unique_anchors(anchor for claim in candidates for anchor in claim.anchors),
            resolution_reason="ambiguous_partial_entity_identity",
        )

    merged_items: list[dict[str, object]] = []
    supporting_claims: list[FieldClaim] = []
    remapped_anchors: list[TextEvidenceAnchor] = []
    for output_index, (identity, entity_records) in enumerate(entities):
        merged: dict[str, object] = {}
        entity_claims: list[FieldClaim] = []
        property_candidates: dict[str, list[tuple[object, FieldClaim]]] = defaultdict(list)
        for item, candidate, original_index in entity_records:
            for key, value in item.items():
                property_candidates[key].append((value, candidate))
        for key, values_and_claims in property_candidates.items():
            by_value: dict[str, list[FieldClaim]] = defaultdict(list)
            raw_values: dict[str, object] = {}
            for value, candidate in values_and_claims:
                value_key = canonical_json(value)
                raw_values[value_key] = value
                by_value[value_key].append(candidate)
            if len(by_value) == 1:
                winner = next(iter(by_value.values()))
            else:
                winner = _supersession_winner(by_value, source_supersedes)
                if winner is None:
                    winner = _precedence_winner(by_value, source_precedence)
                if winner is None:
                    return ResolvedClaim(
                        field_path=field_path,
                        status="conflicted",
                        value=None,
                        candidate_claim_ids=tuple(sorted(claim.claim_id for claim in candidates)),
                        candidate_claims=tuple(sorted(candidates, key=lambda claim: claim.claim_id)),
                        anchors=_unique_anchors(anchor for claim in candidates for anchor in claim.anchors),
                        resolution_reason=f"entity_property_conflict:{identity}",
                    )
            winner_key = next(value_key for value_key, claims in by_value.items() if claims is winner)
            merged[key] = raw_values[winner_key]
            entity_claims.extend(winner)
            winner_ids = {claim.claim_id for claim in winner}
            remapped_anchors.extend(
                anchor.model_copy(update={"entity_index": output_index})
                for _, candidate, original_index in entity_records
                if candidate.claim_id in winner_ids
                for anchor in candidate.anchors
                if anchor.entity_index == original_index and anchor.property_path == key
            )
        merged_items.append(merged)
        supporting_claims.extend(entity_claims)
    return ResolvedClaim(
        field_path=field_path,
        status="accepted",
        value=merged_items,
        candidate_claim_ids=tuple(sorted({claim.claim_id for claim in supporting_claims})),
        anchors=_unique_anchors(remapped_anchors),
        resolution_reason="collection_entities_merged_by_explicit_identity",
    )


def _partition_collection_entities(
    raw_entities: list[tuple[dict[str, object], FieldClaim, int]],
    identity_fields: tuple[str, ...],
) -> tuple[list[tuple[str, list[tuple[dict[str, object], FieldClaim, int]]]], bool]:
    """Partition by non-conflicting identity signatures without transitive bridge merges."""
    primary = identity_fields[0]
    by_primary: dict[str, list[tuple[dict[str, object], FieldClaim, int]]] = defaultdict(list)
    for record in raw_entities:
        by_primary[canonical_json(record[0].get(primary))].append(record)

    output: list[tuple[str, list[tuple[dict[str, object], FieldClaim, int]]]] = []
    for primary_key, records in sorted(
        by_primary.items(),
        key=lambda item: min(raw_entities.index(record) for record in item[1]),
    ):
        signatures = [
            tuple(item.get(name) if item.get(name) not in (None, "") else None for name in identity_fields)
            for item, _, _ in records
        ]
        representatives: list[tuple[object | None, ...]] = []
        for signature in signatures:
            if any(
                _identity_subsumes(other, signature) and other != signature
                for other in signatures
            ):
                continue
            if signature not in representatives:
                representatives.append(signature)
        assignments: list[list[tuple[dict[str, object], FieldClaim, int]]] = [
            [] for _ in representatives
        ]
        for record, signature in zip(records, signatures, strict=True):
            matches = [
                index for index, representative in enumerate(representatives)
                if _identity_compatible(signature, representative)
            ]
            if len(matches) != 1:
                return [], True
            assignments[matches[0]].append(record)
        for representative, assigned in sorted(
            zip(representatives, assignments, strict=True),
            key=lambda item: min(raw_entities.index(record) for record in item[1]),
        ):
            output.append((canonical_json(representative), assigned))
    return output, False


def _identity_compatible(left: tuple[object | None, ...], right: tuple[object | None, ...]) -> bool:
    return all(a is None or b is None or a == b for a, b in zip(left, right, strict=True))


def _identity_subsumes(candidate: tuple[object | None, ...], partial: tuple[object | None, ...]) -> bool:
    return _identity_compatible(candidate, partial) and all(
        candidate_value is not None or partial_value is None
        for candidate_value, partial_value in zip(candidate, partial, strict=True)
    )


def _precedence_winner(
    by_value: Mapping[str, list[FieldClaim]], source_precedence: Mapping[str, int]
) -> list[FieldClaim] | None:
    if not source_precedence:
        return None
    scored: list[tuple[int, str, list[FieldClaim]]] = []
    for value_key, claims in by_value.items():
        ranks = [source_precedence[anchor.source_id] for claim in claims for anchor in claim.anchors if anchor.source_id in source_precedence]
        scored.append((max(ranks) if ranks else -1, value_key, claims))
    best_rank = max(score for score, _, _ in scored)
    winners = [claims for score, _, claims in scored if score == best_rank]
    return winners[0] if best_rank >= 0 and len(winners) == 1 else None


def _accepted(field_path: str, entity_id: str | None, claims: list[FieldClaim], *, reason: str) -> ResolvedClaim:
    return ResolvedClaim(
        field_path=field_path,
        entity_id=entity_id,
        status="accepted",
        value=claims[0].value,
        candidate_claim_ids=tuple(sorted(claim.claim_id for claim in claims)),
        candidate_claims=tuple(sorted(claims, key=lambda claim: claim.claim_id)),
        anchors=_unique_anchors(anchor for claim in claims for anchor in claim.anchors),
        resolution_reason=reason,
    )


def _unique_anchors(anchors: Iterable[TextEvidenceAnchor]) -> tuple[TextEvidenceAnchor, ...]:
    unique = {canonical_json(anchor.model_dump(mode="json")): anchor for anchor in anchors}
    return tuple(unique[key] for key in sorted(unique))
