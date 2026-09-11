from __future__ import annotations

import pytest

from crypto_agent_domain.report.domain.material_extraction.retrieval import (
    RankedCandidate,
    fuse_dense_and_sparse,
    reciprocal_rank_fusion,
    select_group_candidates,
)
from crypto_agent_domain.report.domain.material_extraction.sparse import (
    BM25Index,
    TOKENIZER_VERSION,
    tokenize_unicode,
)


def test_unicode_tokenizer_preserves_alphanumeric_terms_and_emits_cjk_ngrams() -> None:
    assert tokenize_unicode("SSL VPN，证书编号 GM2025-001") == [
        "ssl",
        "vpn",
        "证",
        "书",
        "编",
        "号",
        "证书",
        "书编",
        "编号",
        "gm2025",
        "001",
    ]
    with pytest.raises(ValueError, match="unsupported sparse tokenizer version"):
        tokenize_unicode("材料", version=TOKENIZER_VERSION + "-changed")


def test_bm25_ranks_exact_model_and_certificate_evidence() -> None:
    index = BM25Index(
        [
            ("general", "系统部署了密码产品并用于网络边界保护"),
            ("certificate", "SSL VPN 型号 SJJ1012，证书编号 GM2025-001"),
            ("unrelated", "办公区域位于青岛市"),
        ]
    )

    results = index.search("SJJ1012 GM2025-001", limit=3)

    assert [result.document_id for result in results] == ["certificate"]
    assert results[0].score > 0


def test_bm25_rejects_empty_corpus_and_unsearchable_query() -> None:
    with pytest.raises(ValueError, match="at least one document"):
        BM25Index([])
    index = BM25Index([("segment", "有效材料")])
    with pytest.raises(ValueError, match="searchable token"):
        index.search("---", limit=1)


def test_rrf_rewards_candidates_retrieved_by_both_routes() -> None:
    fused = fuse_dense_and_sparse(
        dense_ranking=["semantic", "shared"],
        sparse_ranking=["exact", "shared"],
        rank_constant=60,
        limit=3,
    )

    assert [candidate.segment_id for candidate in fused] == [
        "shared",
        "exact",
        "semantic",
    ]
    assert fused[0].score == pytest.approx(2 / 62)


def test_rrf_rejects_duplicate_ids_in_one_ranking() -> None:
    with pytest.raises(ValueError, match="duplicate segment IDs"):
        reciprocal_rank_fusion([["segment", "segment"]])


def test_group_selection_unions_field_candidates_and_respects_prefix_budget() -> None:
    selected = select_group_candidates(
        field_rankings={
            "certificate_number": [
                RankedCandidate("shared", 0.8),
                RankedCandidate("certificate", 0.4),
            ],
            "product_name": [
                RankedCandidate("shared", 0.7),
                RankedCandidate("product", 0.5),
            ],
        },
        segment_token_counts={"shared": 60, "product": 40, "certificate": 30},
        token_budget=100,
    )

    assert [candidate.segment_id for candidate in selected] == ["shared", "product"]
    assert selected[0].field_ids == ("certificate_number", "product_name")
    assert sum(candidate.token_count for candidate in selected) == 100


def test_group_selection_requires_explicit_token_counts() -> None:
    with pytest.raises(ValueError, match="missing token counts"):
        select_group_candidates(
            field_rankings={"system_name": [RankedCandidate("segment", 1.0)]},
            segment_token_counts={},
            token_budget=100,
        )


def test_group_selection_reports_no_context_when_every_field_ranking_is_empty() -> None:
    assert select_group_candidates(
        field_rankings={"system_name": [], "certificate": []},
        segment_token_counts={},
        token_budget=100,
    ) == []


def test_group_selection_reserves_budget_for_a_rare_fields_top_candidate() -> None:
    selected = select_group_candidates(
        field_rankings={
            "common_a": [
                RankedCandidate("common", 1.0),
                RankedCandidate("secondary", 0.8),
            ],
            "common_b": [
                RankedCandidate("common", 1.0),
                RankedCandidate("secondary", 0.8),
            ],
            "rare_certificate": [RankedCandidate("rare", 0.1)],
        },
        segment_token_counts={"common": 50, "secondary": 40, "rare": 30},
        token_budget=80,
    )

    assert [candidate.segment_id for candidate in selected] == ["common", "rare"]
    assert {field_id for candidate in selected for field_id in candidate.field_ids} == {
        "common_a",
        "common_b",
        "rare_certificate",
    }


def test_group_selection_rejects_budget_that_cannot_cover_each_field() -> None:
    with pytest.raises(ValueError, match="cannot cover every field's top candidate"):
        select_group_candidates(
            field_rankings={
                "system_name": [RankedCandidate("system", 1.0)],
                "certificate": [RankedCandidate("certificate", 0.1)],
            },
            segment_token_counts={"system": 60, "certificate": 50},
            token_budget=100,
        )
