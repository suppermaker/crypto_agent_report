from __future__ import annotations

from pathlib import Path

from crypto_agent_domain.report.agent import REPORTAgent
from crypto_agent_domain.report.domain.report_prompt_loader import PROMPTS_DIR, load_prompt
from crypto_agent_domain.report.tools.registries import (
    build_memory_tool_registry,
    build_default_tool_registry,
    build_material_tool_registry,
    build_writer_tool_registry,
)
from crypto_agent_domain.report.workflows.report_lifecycle.runtime_config import DEFAULT_TEMPLATE_ROOT

REPORT_ROOT = Path("packages/domain/report/src/crypto_agent_domain/report").resolve()
REPORT_PACKAGE_ROOT = REPORT_ROOT.parents[2]
REPORT_SKILL = REPORT_PACKAGE_ROOT / "skills" / "report-generation" / "SKILL.md"
OLD_IMPORT_MARKERS = (
    "crypto_agent_domain.report.workflows.orchestrator",
    "workflows.orchestrator",
    "workflows/orchestrator",
    "crypto_agent_domain.report.tools.report_tools",
    "crypto_agent_domain.report.tools.runtime",
    "crypto_agent_domain.report.routing",
)


def _python_files(root: Path) -> list[Path]:
    return [
        path
        for path in root.rglob("*.py")
        if "__pycache__" not in path.parts and "docs" not in path.relative_to(root).parts
    ]


def _is_under(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def test_runtime_assets_are_loaded_from_assets_package() -> None:
    assert PROMPTS_DIR == REPORT_ROOT / "assets" / "prompts"
    assert load_prompt("ask_prompt").strip()
    assert DEFAULT_TEMPLATE_ROOT == REPORT_ROOT / "assets" / "templates"
    assert (DEFAULT_TEMPLATE_ROOT / "report_template_v3.docx").is_file()


def test_orchestrator_compatibility_package_is_removed() -> None:
    assert not (REPORT_ROOT / "workflows" / "orchestrator").exists()


def test_internal_code_does_not_import_old_paths() -> None:
    offenders: list[str] = []
    for path in _python_files(REPORT_ROOT):
        text = path.read_text(encoding="utf-8")
        if any(marker in text for marker in OLD_IMPORT_MARKERS):
            offenders.append(str(path))
    assert offenders == []


def test_domain_and_integrations_respect_dependency_boundaries() -> None:
    forbidden_by_root = {
        REPORT_ROOT / "domain": (
            "crypto_agent_domain.report.workflows",
            "crypto_agent_domain.report.orchestration",
            "crypto_agent_domain.report.capabilities",
            "crypto_agent_domain.report.integrations",
            "crypto_agent_domain.report.tools",
        ),
        REPORT_ROOT / "integrations": (
            "crypto_agent_domain.report.workflows",
            "crypto_agent_domain.report.orchestration",
        ),
    }
    offenders: list[str] = []
    for root, markers in forbidden_by_root.items():
        for path in _python_files(root):
            text = path.read_text(encoding="utf-8")
            if any(marker in text for marker in markers):
                offenders.append(str(path))
    assert offenders == []


def test_registry_tool_names_are_unchanged() -> None:
    assert sorted(build_default_tool_registry()._tools) == [
        "attachment_info",
        "core_info_chapter_map",
        "dependency_context",
        "document_embedding",
        "file_read",
        "image_agent_tool",
        "image_session_read",
        "memory_read",
        "memory_search",
        "memory_write",
        "score_summary",
        "structured_info_extract",
        "writer_artifact_store",
    ]
    assert sorted(build_material_tool_registry()._tools) == [
        "attachment_info",
        "core_info_chapter_map",
        "document_embedding",
        "structured_info_extract",
    ]
    assert sorted(build_writer_tool_registry()._tools) == [
        "chapter_evidence_retrieval",
        "dependency_context",
        "image_session_read",
        "score_summary",
        "writer_artifact_store",
    ]
    assert sorted(build_memory_tool_registry()._tools) == [
        "artifact_read",
        "memory_read",
        "memory_search",
        "memory_write",
    ]


def test_report_agent_graph_still_compiles() -> None:
    graph = REPORTAgent().build_graph()
    assert graph is not None


def test_report_agent_publishes_structured_capability_manifest() -> None:
    manifest = REPORTAgent.capability_metadata()

    assert manifest["manifest_version"] == "1.0"
    assert manifest["agent_version"] == "0.1.0"
    assert set(manifest["input_types"]) >= {"text", "image", "document", "report_material"}
    assert {item["id"] for item in manifest["operations"]} == {
        "manage_materials",
        "generate_report",
        "report_interaction",
        "edit_report",
        "image_processing",
        "qa_problem",
    }
    assert {item["id"] for item in manifest["permissions"]} >= {
        "model_access",
        "report_storage",
        "uploaded_files",
    }
    assert "report_docx" in manifest["output_types"]


def test_report_skill_references_current_runtime_paths() -> None:
    text = REPORT_SKILL.read_text(encoding="utf-8")
    assert "report_generation" not in text
    references = (
        "src/crypto_agent_domain/report/workflows/report_lifecycle",
        "src/crypto_agent_domain/report/domain/report_schema/schema.py",
        "src/crypto_agent_domain/report/domain/report_prompt_loader/loader.py",
        "src/crypto_agent_domain/report/assets/prompts",
        "src/crypto_agent_domain/report/assets/templates/report_template_v3.docx",
    )
    for reference in references:
        assert reference in text
        assert (REPORT_PACKAGE_ROOT / reference).exists(), reference


def test_non_legacy_report_docs_do_not_reference_removed_runtime_paths() -> None:
    offenders: list[str] = []
    roots = (REPORT_PACKAGE_ROOT / "README.md", REPORT_PACKAGE_ROOT / "skills")
    for root in roots:
        paths = [root] if root.is_file() else list(root.rglob("*.md"))
        for path in paths:
            text = path.read_text(encoding="utf-8")
            if "report_generation" in text or "tools/report_tools" in text:
                offenders.append(str(path))
    assert offenders == []
