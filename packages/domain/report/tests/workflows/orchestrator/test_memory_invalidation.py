from types import SimpleNamespace

import pytest

from crypto_agent_domain.report.workflows.report_lifecycle.services.invalidation import compute_impacted_chapters


def test_impacted_chapters_include_reverse_dependency_closure():
    stale = SimpleNamespace(memory_id="m1", chapter_ids=[], evidence_ids=["e1"])
    sections = {
        "a": SimpleNamespace(evidence_ids=["e1"]),
        "b": SimpleNamespace(evidence_ids=[]),
        "c": SimpleNamespace(evidence_ids=[]),
        "unrelated": SimpleNamespace(evidence_ids=[]),
    }
    dependencies = {"a": [], "b": ["a"], "c": ["b"], "unrelated": []}
    assert compute_impacted_chapters(
        stale_records=[stale], section_index=sections, dependency_map=dependencies
    ) == ["a", "b", "c"]


def test_unmapped_stale_memory_fails_fast():
    stale = SimpleNamespace(memory_id="m1", chapter_ids=[], evidence_ids=[])
    with pytest.raises(ValueError, match="not mapped"):
        compute_impacted_chapters(
            stale_records=[stale], section_index={}, dependency_map={}
        )


def test_new_reverse_dependent_is_not_filtered_by_old_artifact():
    stale = SimpleNamespace(memory_id="m1", chapter_ids=["a"], evidence_ids=[])
    assert compute_impacted_chapters(
        stale_records=[stale],
        section_index={"a": SimpleNamespace(evidence_ids=[])},
        dependency_map={"a": [], "new_b": ["a"]},
    ) == ["a", "new_b"]
