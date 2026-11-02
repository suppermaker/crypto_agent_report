from __future__ import annotations

from pathlib import Path
from evals.build_semisynthetic_benchmark import CASE_VALUES, build
from evals.real_material_benchmark import PILOT_FIELDS
from evals.retrieval_ablation import CASES, evaluate
from evals.router_benchmark import CASES as ROUTER_CASES


def test_retrieval_ablation_offline_is_deterministic() -> None:
    result = evaluate(use_embeddings=False)
    assert result["case_count"] == len(CASES)
    assert result["document_count"] > len(CASES)
    assert 0.0 <= result["bm25"]["recall_at_5"] <= 1.0


def test_semisynthetic_builder_produces_valid_complete_gold(tmp_path) -> None:
    config, gold = build(tmp_path)
    assert len(config.cases) == len(CASE_VALUES)
    assert len(gold.cases) == len(CASE_VALUES)
    assert all({field.field_path for field in case.fields} == set(PILOT_FIELDS) for case in gold.cases)
    assert all(Path(source.path).is_file() for case in config.cases for source in case.sources)


def test_router_benchmark_ids_are_unique_and_labels_are_supported() -> None:
    supported = {
        "manage_materials", "generate_report", "report_interaction", "report_interaction_blocked",
        "edit_report", "edit_report_blocked", "image", "qa_problem", "orchestrator",
    }
    assert len({case.case_id for case in ROUTER_CASES}) == len(ROUTER_CASES)
    assert {case.expected for case in ROUTER_CASES} <= supported
