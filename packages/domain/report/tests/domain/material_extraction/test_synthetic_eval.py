from pathlib import Path
import runpy


def test_synthetic_eval_uses_schema_queries_and_validates_projection() -> None:
    module = runpy.run_path(
        str(Path(__file__).resolve().parents[3] / "evals" / "material_extraction_synthetic.py")
    )
    report = module["evaluate"]()

    assert report["case_count"] == 30
    assert report["schema_query_rrf_recall_at_10"] == 1.0
    assert report["validated_projection_f1"] == 1.0
    assert report["configured_group_model_calls"] == 24
    assert report["model_call_reduction"] > 0.9
