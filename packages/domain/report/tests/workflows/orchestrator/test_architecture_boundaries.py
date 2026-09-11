from __future__ import annotations

import ast
from pathlib import Path


REPORT_ROOT = Path("packages/domain/report/src/crypto_agent_domain/report")
REPORT_LIFECYCLE_ROOT = REPORT_ROOT / "workflows" / "report_lifecycle"


def _python_files(root: Path) -> list[Path]:
    return [path for path in root.rglob("*.py") if "__pycache__" not in path.parts]


def test_orchestrator_compatibility_package_is_removed() -> None:
    assert not (REPORT_ROOT / "workflows" / "orchestrator").exists()


def test_legacy_reexport_packages_are_removed() -> None:
    assert not (REPORT_ROOT / "routing").exists()
    assert not (REPORT_ROOT / "tools" / "report_tools").exists()
    assert not (REPORT_ROOT / "tools" / "runtime").exists()


def test_report_lifecycle_graph_is_split_into_runtime_routing_builder_and_nodes() -> None:
    expected_paths = [
        REPORT_LIFECYCLE_ROOT / "graph_builder.py",
        REPORT_LIFECYCLE_ROOT / "runtime_config.py",
        REPORT_LIFECYCLE_ROOT / "routing.py",
        REPORT_LIFECYCLE_ROOT / "nodes" / "base.py",
        REPORT_LIFECYCLE_ROOT / "nodes" / "session_nodes.py",
        REPORT_LIFECYCLE_ROOT / "nodes" / "material_nodes.py",
        REPORT_LIFECYCLE_ROOT / "nodes" / "generation_nodes.py",
        REPORT_LIFECYCLE_ROOT / "nodes" / "publish_nodes.py",
        REPORT_LIFECYCLE_ROOT / "nodes" / "interaction_nodes.py",
    ]

    missing = [str(path) for path in expected_paths if not path.exists()]
    assert missing == []


def test_score_summary_algorithms_stay_runtime_independent() -> None:
    algorithms_path = REPORT_ROOT / "domain" / "score_summary" / "algorithms.py"
    module = ast.parse(algorithms_path.read_text(encoding="utf-8"))
    forbidden_imports = {"os", "pathlib", "threading"}
    seen: set[str] = set()

    for node in ast.walk(module):
        if isinstance(node, ast.Import):
            seen.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            seen.add(node.module.split(".")[0])

    assert forbidden_imports.isdisjoint(seen)


def test_legacy_report_generation_runtime_package_is_not_restored() -> None:
    assert not (REPORT_ROOT / "workflows" / "report_generation").exists()

    offenders: list[str] = []
    for path in _python_files(REPORT_ROOT):
        text = path.read_text(encoding="utf-8")
        if "workflows.report_generation" in text or "workflows/report_generation" in text:
            offenders.append(str(path))
    assert offenders == []
