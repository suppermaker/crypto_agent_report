from crypto_agent_domain.report.domain.report_retrieval import (
    ChapterEvidenceBundle,
    RequirementEvidenceResult,
    build_chapter_evidence_quality_report,
)


def test_evidence_quality_reports_missing_material_without_false_success() -> None:
    bundle = ChapterEvidenceBundle(
        chapter_id="section_4_1_1_2",
        corpus_id="corpus-a",
        requirements=[
            RequirementEvidenceResult(requirement_id="physical", required=True, status="not_found"),
            RequirementEvidenceResult(requirement_id="network", required=True, status="satisfied"),
        ],
        missing_required_requirements=["physical"],
    )
    report = build_chapter_evidence_quality_report(bundle)
    assert report.required_evidence_count == 2
    assert report.retrieved_evidence_count == 0
    assert report.material_coverage == 0.5
    assert report.status == "generated_with_insufficient_material"
