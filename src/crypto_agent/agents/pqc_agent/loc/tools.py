import os
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional

from langchain_core.tools import tool

from crypto_agent.toolkits.code_search.plugins.location_tools.repo_ops.repo_ops import (
    set_current_issue,
)
from crypto_agent.toolkits.code_search.tools import (
    explore_tree_structure as _base_explore_tree_structure,
    get_entity_contents as _base_get_entity_contents,
    search_code_snippets as _base_search_code_snippets,
)

INDEX_ROOT = Path(os.environ.get("INDEX_PATH", "workspace/index_instance")).resolve()
GRAPH_INDEX_DIR = INDEX_ROOT / "index/graph_index_v2.3"
BM25_INDEX_DIR = INDEX_ROOT / "index/BM25_index"

_LOADED_REPOS: Dict[str, Dict[str, str]] = {}


@dataclass(frozen=True)
class RepositoryInfo:
    """Lightweight descriptor for repositories with prebuilt indices."""

    name: str
    description: str


AVAILABLE_REPOS: Dict[str, RepositoryInfo] = {
    "liboqs-python": RepositoryInfo(
        name="liboqs-python",
        description="Python bindings and tooling for the Open Quantum Safe liboqs library.",
    )
}


def _validate_index_root() -> None:
    """Ensure required graph and BM25 index directories exist on disk."""
    if not GRAPH_INDEX_DIR.exists():
        raise FileNotFoundError(
            f"Graph index directory not found at {GRAPH_INDEX_DIR}. Run index build scripts first."
        )
    if not BM25_INDEX_DIR.exists():
        raise FileNotFoundError(
            f"BM25 index directory not found at {BM25_INDEX_DIR}. Run index build scripts first."
        )


def _ensure_env_vars() -> None:
    """Synchronize environment variables expected by the code search toolkit."""
    os.environ["GRAPH_INDEX_DIR"] = str(GRAPH_INDEX_DIR)
    os.environ["BM25_INDEX_DIR"] = str(BM25_INDEX_DIR)


def _assert_repo_available(repo_name: str) -> None:
    """Validate that persisted indices for `repo_name` are present."""
    graph_path = GRAPH_INDEX_DIR / f"{repo_name}.pkl"
    bm25_path = BM25_INDEX_DIR / repo_name
    if not graph_path.exists():
        raise FileNotFoundError(
            f"Graph index for repo '{repo_name}' not found at {graph_path}."
        )
    if not bm25_path.exists():
        raise FileNotFoundError(
            f"BM25 index for repo '{repo_name}' not found at {bm25_path}."
        )


def _build_instance(repo_name: str) -> Dict[str, str]:
    """Create a minimal SWE-bench-style instance payload for `repo_name`."""
    return {
        "instance_id": repo_name,
        "repo": repo_name,
        "base_commit": "HEAD",
        "patch": "",
        "problem_statement": f"Code reasoning context for {repo_name}.",
    }


def _list_available_repo_names() -> str:
    """Return a human-readable list of supported repository names."""

    names = ", ".join(AVAILABLE_REPOS.keys())
    return names or "(none configured)"


def _resolve_repo_info(repo_name: Optional[str]) -> RepositoryInfo:
    """Resolve repository metadata from configured options."""

    if repo_name is None:
        if not AVAILABLE_REPOS:
            raise ValueError("No repositories are configured for loading.")
        return next(iter(AVAILABLE_REPOS.values()))

    repo_info = AVAILABLE_REPOS.get(repo_name)
    if repo_info:
        return repo_info

    raise ValueError(
        f"Repository '{repo_name}' is not supported. Available repositories: {_list_available_repo_names()}."
    )


def _ensure_repo_loaded(repo_name: Optional[str]) -> str:
    """Load repository indices if they are not already initialised.

    Args:
        repo_name: Desired repository name or `None` to default to the first available option.

    Returns:
        The repository name that was activated.
    """

    repo_info = _resolve_repo_info(repo_name)
    repo_name = repo_info.name

    _validate_index_root()
    _ensure_env_vars()
    _assert_repo_available(repo_name)

    if repo_name not in _LOADED_REPOS:
        _LOADED_REPOS[repo_name] = _build_instance(repo_name)

    instance_data = _LOADED_REPOS[repo_name]
    set_current_issue(instance_data=instance_data)

    return repo_name


def get_loaded_repos() -> list[str]:
    """Return a sorted list of repository names whose indices are loaded."""
    return sorted(_LOADED_REPOS.keys())


def load_repository_indices(repo_names: list[str]) -> str:
    """Load prebuilt indices for the given repositories so they can be searched.

    Args:
        repo_names: Repository identifiers matching folders under the index root.

    Returns:
        A list of repository names that were successfully loaded.
    """
    if not repo_names:
        raise ValueError("Provide at least one repository to load.")

    loaded = []
    for name in repo_names:
        repo_name = name.strip()
        if not repo_name:
            continue
        loaded.append(_ensure_repo_loaded(repo_name))

    if not loaded:
        raise ValueError("No valid repository name supplied.")

    return loaded


@tool("search_code_snippets", parse_docstring=True)
def search_code_snippets(
    repo_name: str,
    search_terms: list[str] = None,
    line_nums: list[int] = None,
    file_path_or_pattern: str = "**/*.py",
) -> str:
    """Search the codebase for snippets using search terms or line numbers.

    This tool retrieves whole entities, matches keywords, or fetches specific lines while
    optionally filtering by file path or glob pattern.

    Notes:
        * When `search_terms` are provided, each term is handled as follows:
            - Terms formatted as `file_path:QualifiedName` (for example,
              `src/helpers/math_helpers.py:MathUtils.calculate_sum`) return the full
              entity implementation.
            - Terms that are file paths return the entire file contents.
            - Terms that match a file, class, or function name return the associated entities.
            - When no entity matches, a best-effort snippet search is performed.
        * When `line_nums` is provided, snippets are retrieved from the file specified by
          `file_path_or_pattern`.

    Args:
        repo_name: Repository name. Loaded automatically when necessary.
        search_terms: Names, keywords, or selectors to search. See Notes for selector
            formats such as providing an entire file path or combining a path with a
            qualified name separated by the word "colon".
        line_nums: Line numbers to extract from the file defined by
            `file_path_or_pattern`.
        file_path_or_pattern: Glob pattern or file path that limits the search scope.
            Defaults to `**/*.py`. Must resolve to a single file when `line_nums` is
            provided.

    Returns:
        str: Formatted search results containing code snippets, entities, or full file
        contents.

    Examples:
        Search for the full content of a file:
            result = search_code_snippets(
                repo_name="liboqs-python",
                search_terms=["src/my_file.py"],
            )

        Search for a specific function:
            result = search_code_snippets(
                repo_name="liboqs-python",
                search_terms=["src/my_file.py:MyClass.func_name"],
            )

        Search for specific lines within a file:
            result = search_code_snippets(
                repo_name="liboqs-python",
                line_nums=[10, 15],
                file_path_or_pattern="src/example.py",
            )

        Search for a module name within a file pattern:
            result = search_code_snippets(
                repo_name="liboqs-python",
                search_terms=["MyClass"],
                file_path_or_pattern="src/**/*.py",
            )
    """
    _ensure_repo_loaded(repo_name)
    func = getattr(_base_search_code_snippets, "func", None)
    if func is None:
        raise RuntimeError(
            "Underlying search tool does not expose a callable function."
        )
    return func(
        search_terms=search_terms,
        line_nums=line_nums,
        file_path_or_pattern=file_path_or_pattern,
    )


@tool("get_entity_contents", parse_docstring=True)
def get_entity_contents(repo_name: str, entity_names: list[str]) -> str:
    """Retrieve complete implementations for the specified entities.

    The tool resolves function, class, or file paths and returns their full contents.

    Entity Name Format:
        * `file_path:QualifiedName` targets a function or class (for example,
          `src/helpers/math_helpers.py:MathUtils.calculate_sum`).
        * `file_path` alone retrieves the full file content (for example, `src/my_file.py`).

    Args:
        repo_name (str): Repository name. Loaded automatically when necessary.
        entity_names (List[str]): Fully qualified entity identifiers to fetch.

    Returns:
        str: Concatenated entity definitions gathered from the index.

    Examples:
        Fetch a specific function implementation:
            get_entity_contents(
                repo_name="liboqs-python",
                entity_names=["src/my_file.py:MyClass.func_name"],
            )

        Fetch the entire contents of a file:
            get_entity_contents(
                repo_name="liboqs-python",
                entity_names=["src/my_file.py"],
            )
    """
    _ensure_repo_loaded(repo_name)
    func = getattr(_base_get_entity_contents, "func", None)
    if func is None:
        raise RuntimeError(
            "Underlying entity tool does not expose a callable function."
        )
    return func(entity_names=entity_names)


@tool("explore_tree_structure", parse_docstring=True)
def explore_tree_structure(
    repo_name: str,
    start_entities: list[str],
    direction: str = "downstream",
    traversal_depth: int = 2,
    entity_type_filters: list[str] = None,
    dependency_type_filters: list[str] = None,
) -> str:
    """Traverse the repository graph to inspect dependencies around entities.

    The traversal moves upstream, downstream, or both ways with optional depth limits and
    filters for entity and dependency types.

    Code Graph Definition:
        * Entity types: `directory`, `file`, `class`, `function`.
        * Dependency types: `contains`, `imports`, `invokes`, `inherits`.
        * Hierarchy:
            - Directories contain files and subdirectories.
            - Files contain classes and functions.
            - Classes contain inner classes and methods.
            - Functions can contain inner functions.
        * Interactions:
            - Files, classes, and functions can import classes and functions.
            - Classes can inherit from other classes.
            - Classes and functions can invoke others (invocations in `__init__` are
              attributed to the class).
        * Entity IDs combine file paths and module paths (for example,
          `interface/C.py:C.method_a.inner_func`).

    Notes:
        * `traversal_depth` controls how many graph hops are explored.
        * `entity_type_filters` and `dependency_type_filters` narrow the traversal to
          selected entity or relationship types.

    Args:
        repo_name (str): Repository name. Loaded automatically when necessary.
        start_entities (List[str]): Entities (class, function, file, or directory) that seed
            the traversal. Classes and functions must use selectors described in Notes
            (path combined with a qualified name, joined by the word "colon"). Files or
            directories require only their path (for example, `src/module_a.py` or `src/`).
        direction (str): Traversal direction. `upstream` explores dependencies the inputs
            rely on, `downstream` finds dependents of the inputs, and `both` traverses in
            each direction.
        traversal_depth (int): Maximum depth. Use `-1` for unlimited exploration (subject
            to internal limits). Non-negative integers restrict the depth.
        entity_type_filters (Optional[List[str]]): Entity types to include (for example,
            `class`, `function`, `file`, `directory`). When `None`, all types are
            considered.
        dependency_type_filters (Optional[List[str]]): Dependency types to include (for example,
            `contains`, `imports`, `invokes`, `inherits`). When `None`, all
            relationships are considered.

    Returns:
        str: Textual rendering of the traversed dependency structure.

    Examples:
        Explore outward dependencies two levels deep:
            explore_tree_structure(
                repo_name="liboqs-python",
                start_entities=["src/module_a.py:ClassA"],
                direction="downstream",
                traversal_depth=2,
                dependency_type_filters=["invokes", "imports"],
            )

        Explore inward dependencies without a depth limit:
            explore_tree_structure(
                repo_name="liboqs-python",
                start_entities=["src/module_b.py:FunctionY"],
                direction="upstream",
                traversal_depth=-1,
            )

        Inspect repository structure:
            explore_tree_structure(
                repo_name="liboqs-python",
                start_entities=["/"],
                traversal_depth=2,
                dependency_type_filters=["contains"],
            )

        Generate class diagrams with inheritance links:
            explore_tree_structure(
                repo_name="liboqs-python",
                start_entities=selected_entity_ids,
                direction="both",
                traversal_depth=-1,
                dependency_type_filters=["inherits"],
            )
    """
    _ensure_repo_loaded(repo_name)
    func = getattr(_base_explore_tree_structure, "func", None)
    if func is None:
        raise RuntimeError(
            "Underlying explore tool does not expose a callable function."
        )
    return func(
        start_entities=start_entities,
        direction=direction,
        traversal_depth=traversal_depth,
        entity_type_filter=entity_type_filters,
        dependency_type_filter=dependency_type_filters,
    )
