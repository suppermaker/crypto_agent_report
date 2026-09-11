from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Sequence


@dataclass(frozen=True, slots=True)
class RankedCandidate:
    segment_id: str
    score: float


@dataclass(frozen=True, slots=True)
class GroupCandidate:
    segment_id: str
    score: float
    field_ids: tuple[str, ...]
    token_count: int


def _validate_ranking(ranking: Sequence[str], *, ranking_name: str) -> None:
    if any(not segment_id for segment_id in ranking):
        raise ValueError(f"{ranking_name} contains an empty segment ID")
    if len(ranking) != len(set(ranking)):
        raise ValueError(f"{ranking_name} contains duplicate segment IDs")


def reciprocal_rank_fusion(
    rankings: Sequence[Sequence[str]],
    *,
    rank_constant: int = 60,
    limit: int | None = None,
) -> list[RankedCandidate]:
    """Fuse independent rankings using standard reciprocal rank fusion."""
    if not rankings:
        raise ValueError("RRF requires at least one ranking")
    if rank_constant < 0:
        raise ValueError("RRF rank_constant must be non-negative")
    if limit is not None and limit <= 0:
        raise ValueError("RRF limit must be positive when provided")

    scores: dict[str, float] = {}
    best_rank: dict[str, int] = {}
    for ranking_index, ranking in enumerate(rankings):
        _validate_ranking(ranking, ranking_name=f"ranking[{ranking_index}]")
        for rank, segment_id in enumerate(ranking, start=1):
            scores[segment_id] = scores.get(segment_id, 0.0) + 1 / (
                rank_constant + rank
            )
            best_rank[segment_id] = min(best_rank.get(segment_id, rank), rank)

    fused = [
        RankedCandidate(segment_id=segment_id, score=score)
        for segment_id, score in scores.items()
    ]
    fused.sort(
        key=lambda candidate: (
            -candidate.score,
            best_rank[candidate.segment_id],
            candidate.segment_id,
        )
    )
    return fused if limit is None else fused[:limit]


def fuse_dense_and_sparse(
    *,
    dense_ranking: Sequence[str],
    sparse_ranking: Sequence[str],
    rank_constant: int = 60,
    limit: int,
) -> list[RankedCandidate]:
    return reciprocal_rank_fusion(
        [dense_ranking, sparse_ranking],
        rank_constant=rank_constant,
        limit=limit,
    )


def select_group_candidates(
    *,
    field_rankings: Mapping[str, Sequence[RankedCandidate]],
    segment_token_counts: Mapping[str, int],
    token_budget: int,
    limit_per_field: int | None = None,
) -> list[GroupCandidate]:
    """Select a budgeted union while preserving every field's best evidence."""
    if not field_rankings:
        raise ValueError("candidate selection requires at least one field ranking")
    if token_budget <= 0:
        raise ValueError("candidate token budget must be positive")
    if limit_per_field is not None and limit_per_field <= 0:
        raise ValueError("per-field candidate limit must be positive when provided")

    aggregate_scores: dict[str, float] = {}
    field_matches: dict[str, set[str]] = {}
    best_ranks: dict[str, int] = {}
    required_segment_ids: set[str] = set()

    for field_id in sorted(field_rankings):
        if not field_id:
            raise ValueError("field IDs must be non-empty")
        ranking = field_rankings[field_id]
        selected_ranking = ranking if limit_per_field is None else ranking[:limit_per_field]
        if not selected_ranking:
            continue
        segment_ids = [candidate.segment_id for candidate in selected_ranking]
        _validate_ranking(segment_ids, ranking_name=f"field ranking {field_id!r}")
        required_segment_ids.add(selected_ranking[0].segment_id)
        for rank, candidate in enumerate(selected_ranking, start=1):
            if candidate.score < 0:
                raise ValueError("candidate scores must be non-negative")
            aggregate_scores[candidate.segment_id] = (
                aggregate_scores.get(candidate.segment_id, 0.0) + candidate.score
            )
            field_matches.setdefault(candidate.segment_id, set()).add(field_id)
            best_ranks[candidate.segment_id] = min(
                best_ranks.get(candidate.segment_id, rank), rank
            )

    missing_token_counts = sorted(set(aggregate_scores) - set(segment_token_counts))
    if missing_token_counts:
        raise ValueError(
            "missing token counts for candidate segments: "
            + ", ".join(missing_token_counts)
        )
    invalid_token_counts = sorted(
        segment_id
        for segment_id in aggregate_scores
        if segment_token_counts[segment_id] <= 0
    )
    if invalid_token_counts:
        raise ValueError(
            "candidate token counts must be positive: "
            + ", ".join(invalid_token_counts)
        )

    candidates = [
        GroupCandidate(
            segment_id=segment_id,
            score=score,
            field_ids=tuple(sorted(field_matches[segment_id])),
            token_count=segment_token_counts[segment_id],
        )
        for segment_id, score in aggregate_scores.items()
    ]
    candidates.sort(
        key=lambda candidate: (
            -candidate.score,
            best_ranks[candidate.segment_id],
            candidate.segment_id,
        )
    )

    candidates_by_id = {candidate.segment_id: candidate for candidate in candidates}
    required_candidates = [
        candidate for candidate in candidates if candidate.segment_id in required_segment_ids
    ]
    required_token_count = sum(candidate.token_count for candidate in required_candidates)
    if required_token_count > token_budget:
        raise ValueError(
            "candidate token budget cannot cover every field's top candidate: "
            f"required {required_token_count}, available {token_budget}"
        )

    selected_ids = set(required_segment_ids)
    consumed_tokens = required_token_count
    for candidate in candidates:
        if candidate.segment_id in selected_ids:
            continue
        if consumed_tokens + candidate.token_count > token_budget:
            continue
        selected_ids.add(candidate.segment_id)
        consumed_tokens += candidate.token_count

    # Preserve the global evidence ranking in the final extraction context.
    return [
        candidates_by_id[segment_id]
        for segment_id in (candidate.segment_id for candidate in candidates)
        if segment_id in selected_ids
    ]
