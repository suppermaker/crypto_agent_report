import ast
from pathlib import Path

import pytest

from crypto_agent_domain.report.workflows.report_generation import prompt_loader
from crypto_agent_domain.report.workflows.report_generation.preprocessor import (
    prompts as preprocessor_prompts,
)
from crypto_agent_domain.report.workflows.report_generation.writer.prompts import (
    prompt as writer_prompt_lib,
)


WRITER_PROMPT_SOURCE = Path(
    "packages/domain/report/src/crypto_agent_domain/report/workflows/report_generation/writer/prompts/prompt.py"
)


@pytest.fixture(autouse=True)
def reset_loader_state():
    original_dir = prompt_loader.PROMPTS_DIR
    prompt_loader.PROMPTS_DIR = original_dir
    prompt_loader._INDEX = None
    prompt_loader._CACHE.clear()
    try:
        yield
    finally:
        prompt_loader.PROMPTS_DIR = original_dir
        prompt_loader._INDEX = None
        prompt_loader._CACHE.clear()


def _write_prompt(path: Path, name: str, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f"---\nname: {name}\ndescription: test prompt\n---\n{body}",
        encoding="utf-8",
    )


def _parse_prompt_body(path: Path) -> str:
    with path.open("r", encoding="utf-8", newline="") as file:
        raw = file.read()
    if raw.startswith("---\n"):
        marker = "\n---\n"
        end = raw.find(marker, 4)
        if end != -1:
            return raw[end + len(marker) :]
    return raw


def _parse_writer_prompts_from_source() -> dict[str, str]:
    mod = ast.parse(WRITER_PROMPT_SOURCE.read_text(encoding="utf-8"))
    prompts: dict[str, str] = {}
    for node in mod.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(
            node.targets[0], ast.Name
        ):
            name = node.targets[0].id
            try:
                value = ast.literal_eval(node.value)
            except Exception:
                continue
            if isinstance(value, str):
                prompts[name] = value
    return prompts


def _writer_markdown_assets() -> dict[str, Path]:
    assets: dict[str, Path] = {}
    for path in prompt_loader.PROMPTS_DIR.rglob("*.md"):
        if path.name == "SKILL.md" or "preprocessor" in path.parts:
            continue
        assets[path.stem] = path
    return assets


def test_load_prompt_reads_writer_markdown_asset():
    loaded = prompt_loader.load_prompt("prompt_4_1_1_1_table1")
    assert loaded == writer_prompt_lib.prompt_4_1_1_1_table1


def test_load_prompt_reads_preprocessor_markdown_asset():
    loaded = prompt_loader.load_prompt("ask_prompt")
    assert loaded == preprocessor_prompts.ask_prompt


def test_load_prompt_falls_back_to_legacy_when_markdown_missing(tmp_path: Path):
    prompt_loader.PROMPTS_DIR = tmp_path
    prompt_loader._INDEX = None
    prompt_loader._CACHE.clear()

    loaded = prompt_loader.load_prompt("ask_prompt")
    assert loaded == preprocessor_prompts.ask_prompt


def test_load_prompt_raises_for_duplicate_markdown_names(tmp_path: Path):
    _write_prompt(tmp_path / "a.md", "duplicate_prompt", "first")
    _write_prompt(tmp_path / "nested" / "b.md", "duplicate_prompt", "second")

    prompt_loader.PROMPTS_DIR = tmp_path
    prompt_loader._INDEX = None

    with pytest.raises(ValueError, match="Duplicate prompt name"):
        prompt_loader.load_prompt("duplicate_prompt")


def test_load_prompt_raises_for_missing_prompt_without_fallback(monkeypatch, tmp_path: Path):
    prompt_loader.PROMPTS_DIR = tmp_path
    prompt_loader._INDEX = None
    prompt_loader._CACHE.clear()
    monkeypatch.setattr(prompt_loader, "_load_legacy_prompt", lambda prompt_name: None)

    with pytest.raises(KeyError, match="Prompt not found"):
        prompt_loader.load_prompt("missing_prompt")


def test_writer_markdown_assets_match_writer_prompt_source():
    source_prompts = _parse_writer_prompts_from_source()
    markdown_assets = _writer_markdown_assets()

    assert set(markdown_assets) == set(source_prompts)

    for name, source_body in source_prompts.items():
        assert _parse_prompt_body(markdown_assets[name]) == source_body
