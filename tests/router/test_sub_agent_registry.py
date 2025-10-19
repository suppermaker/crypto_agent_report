import importlib
import sys
from pathlib import Path

import pytest

from crypto_agent.router.sub_agent_registry import SubAgentRegistry


def _write_package(
    root: Path,
    top_level: str,
    agent_name: str,
    body: str,
) -> str:
    package_dir = root / top_level
    agent_dir = package_dir / agent_name
    agent_dir.mkdir(parents=True, exist_ok=True)

    for pkg in (package_dir, agent_dir):
        init_file = pkg / "__init__.py"
        if not init_file.exists():
            init_file.write_text("")

    agent_file = agent_dir / "graph.py"
    agent_file.write_text(body)
    importlib.invalidate_caches()

    return f"{top_level}.{agent_name}.graph"


def _cleanup_modules(prefix: str) -> None:
    targets = [
        name
        for name in sys.modules
        if name == prefix or name.startswith(f"{prefix}.")
    ]
    for name in targets:
        sys.modules.pop(name, None)


def test_registry_discovers_valid_agent(tmp_path, monkeypatch):
    top_pkg = "pkg_registry_one"
    module_body = """
description = "Alpha agent"
capabilities = {"coding", "research"}


class AlphaAgent:
    name = "alpha-agent"


agent = AlphaAgent()
"""
    _write_package(tmp_path, top_pkg, "alpha", module_body)
    monkeypatch.syspath_prepend(str(tmp_path))

    try:
        registry = SubAgentRegistry(
            root_path=tmp_path,
            relative_glob_patterns=(f"{top_pkg}/*/graph.py",),
        )
        assert set(registry.keys()) == {"alpha"}
        alpha = registry["alpha"]
        assert alpha.name == "alpha"
        assert alpha.description == "Alpha agent"
        assert alpha.capabilities == {"coding", "research"}
        assert alpha.agent.__class__.__name__ == "AlphaAgent"
    finally:
        _cleanup_modules(top_pkg)


def test_registry_skips_modules_without_agent(tmp_path, monkeypatch):
    top_pkg = "pkg_registry_two"
    module_body = """
description = "Missing agent"
"""
    _write_package(tmp_path, top_pkg, "beta", module_body)
    monkeypatch.syspath_prepend(str(tmp_path))

    try:
        registry = SubAgentRegistry(
            root_path=tmp_path,
            relative_glob_patterns=(f"{top_pkg}/*/graph.py",),
        )
        assert "beta" not in registry
        assert registry == {}
    finally:
        _cleanup_modules(top_pkg)


def test_registry_skips_agent_when_metadata_invalid(tmp_path, monkeypatch):
    top_pkg = "pkg_registry_three"
    module_body = """
description = {"text": "not a string"}
capabilities = ["invalid"]


class GammaAgent:
    name = "gamma-agent"


agent = GammaAgent()
"""
    _write_package(tmp_path, top_pkg, "gamma", module_body)
    monkeypatch.syspath_prepend(str(tmp_path))

    try:
        registry = SubAgentRegistry(
            root_path=tmp_path,
            relative_glob_patterns=(f"{top_pkg}/*/graph.py",),
        )
        assert "gamma" not in registry
    finally:
        _cleanup_modules(top_pkg)


def test_registry_skips_agent_when_instance_is_none(tmp_path, monkeypatch):
    top_pkg = "pkg_registry_four"
    module_body = """
description = "Has none agent"
capabilities = {"coding"}
agent = None
"""
    _write_package(tmp_path, top_pkg, "delta", module_body)
    monkeypatch.syspath_prepend(str(tmp_path))

    try:
        registry = SubAgentRegistry(
            root_path=tmp_path,
            relative_glob_patterns=(f"{top_pkg}/*/graph.py",),
        )
        assert "delta" not in registry
    finally:
        _cleanup_modules(top_pkg)


def test_path_to_import_requires_relative_path(tmp_path):
    base = tmp_path / "base"
    base.mkdir()
    unrelated = tmp_path / "other" / "module.py"
    unrelated.parent.mkdir(parents=True)
    unrelated.touch()

    with pytest.raises(ValueError):
        SubAgentRegistry.path_to_import(unrelated, base)
