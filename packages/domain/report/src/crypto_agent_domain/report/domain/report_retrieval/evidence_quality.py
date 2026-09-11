from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from .types import ChapterEvidenceBundle


class ChapterEvidenceQualityReport(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    chapter_id: str
    required_evidence_count: int = Field(ge=0)
    retrieved_evidence_count: int = Field(ge=0)
    missing_required_count: int = Field(ge=0)
    material_coverage: float = Field(ge=0.0, le=1.0)
    status: str


def build_chapter_evidence_quality_report(bundle: ChapterEvidenceBundle) -> ChapterEvidenceQualityReport:
    required = [item for item in bundle.requirements if item.required]
    satisfied = [item for item in required if item.status == "satisfied"]
    retrieved = sum(len(item.chunks) for item in bundle.requirements)
    missing = len(bundle.missing_required_requirements)
    return ChapterEvidenceQualityReport(
        chapter_id=bundle.chapter_id,
        required_evidence_count=len(required),
        retrieved_evidence_count=retrieved,
        missing_required_count=missing,
        material_coverage=len(satisfied) / len(required) if required else 1.0,
        status="complete" if not missing else "generated_with_insufficient_material",
    )
