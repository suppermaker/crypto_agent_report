from pathlib import Path
import types
from unittest.mock import Mock

import pytest

from crypto_agent.agents.pqc_agent.loc import tools as loc_tools


@pytest.fixture(autouse=True)
def reset_module_state(monkeypatch):
    monkeypatch.setattr(loc_tools, "_LOADED_REPOS", {})


@pytest.fixture
def loc_test_env(tmp_path, monkeypatch):
    repo_name = "dummy_repo"
    index_root = tmp_path / "index"
    graph_dir = index_root / "graph_index_v2.3"
    bm25_dir = index_root / "BM25_index"
    graph_dir.mkdir(parents=True)
    bm25_dir.mkdir()

    (graph_dir / f"{repo_name}.pkl").write_text("stub")
    (bm25_dir / repo_name).mkdir()

    monkeypatch.setattr(loc_tools, "INDEX_ROOT", index_root)
    monkeypatch.setattr(loc_tools, "GRAPH_INDEX_DIR", graph_dir)
    monkeypatch.setattr(loc_tools, "BM25_INDEX_DIR", bm25_dir)
    monkeypatch.setattr(
        loc_tools,
        "AVAILABLE_REPOS",
        {repo_name: loc_tools.RepositoryInfo(name=repo_name, description="")},
    )

    search_mock = Mock(return_value="search-result")
    entity_mock = Mock(return_value="entity-result")
    explore_mock = Mock(return_value="explore-result")
    set_issue_mock = Mock()

    monkeypatch.setattr(
        loc_tools, "_base_search_code_snippets", types.SimpleNamespace(func=search_mock)
    )
    monkeypatch.setattr(
        loc_tools, "_base_get_entity_contents", types.SimpleNamespace(func=entity_mock)
    )
    monkeypatch.setattr(
        loc_tools,
        "_base_explore_tree_structure",
        types.SimpleNamespace(func=explore_mock),
    )
    monkeypatch.setattr(loc_tools, "set_current_issue", set_issue_mock)

    return {
        "repo_name": repo_name,
        "search_mock": search_mock,
        "entity_mock": entity_mock,
        "explore_mock": explore_mock,
        "set_issue_mock": set_issue_mock,
        "graph_dir": graph_dir,
        "bm25_dir": bm25_dir,
    }


@pytest.fixture
def real_index_env(monkeypatch):
    repo_name = "liboqs-python"
    index_root = Path("workspace/index_instance/index").resolve()
    graph_dir = index_root / "graph_index_v2.3"
    bm25_dir = index_root / "BM25_index"

    if not graph_dir.exists() or not bm25_dir.exists():
        pytest.skip("Real index directories are not available")

    graph_file = graph_dir / f"{repo_name}.pkl"
    bm25_repo_dir = bm25_dir / repo_name

    if not graph_file.exists() or not bm25_repo_dir.exists():
        pytest.skip("liboqs-python index assets are missing")

    monkeypatch.setenv("INDEX_PATH", str(index_root))
    monkeypatch.setattr(loc_tools, "INDEX_ROOT", index_root)
    monkeypatch.setattr(loc_tools, "GRAPH_INDEX_DIR", graph_dir)
    monkeypatch.setattr(loc_tools, "BM25_INDEX_DIR", bm25_dir)
    monkeypatch.setattr(
        loc_tools,
        "AVAILABLE_REPOS",
        {repo_name: loc_tools.RepositoryInfo(name=repo_name, description="")},
    )

    return repo_name


def test_search_code_snippets_delegates_to_underlying_tool(loc_test_env):
    repo_name = loc_test_env["repo_name"]

    result = loc_tools.search_code_snippets.invoke(
        {
            "repo_name": repo_name,
            "search_terms": ["needle"],
            "line_nums": [42],
            "file_path_or_pattern": "src/**/*.py",
        }
    )

    assert result == "search-result"
    loc_test_env["search_mock"].assert_called_with(
        search_terms=["needle"],
        line_nums=[42],
        file_path_or_pattern="src/**/*.py",
    )


def test_get_entity_contents_delegates(loc_test_env):
    repo_name = loc_test_env["repo_name"]

    result = loc_tools.get_entity_contents.invoke(
        {"repo_name": repo_name, "entity_names": ["module:Class.method"]}
    )

    assert result == "entity-result"
    loc_test_env["entity_mock"].assert_called_once_with(
        entity_names=["module:Class.method"]
    )


def test_explore_tree_structure_delegates(loc_test_env):
    repo_name = loc_test_env["repo_name"]

    result = loc_tools.explore_tree_structure.invoke(
        {
            "repo_name": repo_name,
            "start_entities": ["src/module.py"],
            "direction": "upstream",
            "traversal_depth": 1,
            "entity_type_filters": ["function"],
            "dependency_type_filters": ["invokes"],
        }
    )

    assert result == "explore-result"
    loc_test_env["explore_mock"].assert_called_once_with(
        start_entities=["src/module.py"],
        direction="upstream",
        traversal_depth=1,
        entity_type_filter=["function"],
        dependency_type_filter=["invokes"],
    )


@pytest.mark.integration
def test_search_code_snippets_real_index_returns_content(real_index_env):
    repo_name = real_index_env

    result = loc_tools.search_code_snippets.invoke(
        {"repo_name": repo_name, "search_terms": ["oqs/oqs.py"]}
    )

    assert "KeyEncapsulation" in result


@pytest.mark.integration
def test_get_entity_contents_real_index_returns_class(real_index_env):
    repo_name = real_index_env

    result = loc_tools.get_entity_contents.invoke(
        {
            "repo_name": repo_name,
            "entity_names": ["oqs/oqs.py:KeyEncapsulation"],
        }
    )

    assert "class KeyEncapsulation" in result


@pytest.mark.integration
def test_explore_tree_structure_real_index_traces_dependencies(real_index_env):
    repo_name = real_index_env

    result = loc_tools.explore_tree_structure.invoke(
        {
            "repo_name": repo_name,
            "start_entities": ["oqs/oqs.py:KeyEncapsulation"],
            "direction": "upstream",
            "traversal_depth": 1,
        }
    )

    assert "KeyEncapsulation" in result
