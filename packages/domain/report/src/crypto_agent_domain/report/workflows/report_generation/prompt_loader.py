from __future__ import annotations

from pathlib import Path
from typing import Dict, Tuple

_PACKAGE_ROOT = Path(__file__).resolve().parents[5]
PROMPTS_DIR = _PACKAGE_ROOT / "skills" / "report-generation" / "prompts"

_INDEX: Dict[str, Path] | None = None
_CACHE: Dict[str, str] = {}


def _read_text_raw(path: Path) -> str:
    with path.open("r", encoding="utf-8", newline="") as file:
        return file.read()


def _parse_frontmatter(raw_text: str, source: Path) -> Tuple[Dict[str, str], int]:
    if not raw_text.startswith("---\n"):
        return {}, 0

    metadata: Dict[str, str] = {}
    cursor = len("---\n")

    while cursor < len(raw_text):
        next_newline = raw_text.find("\n", cursor)
        if next_newline == -1:
            raise ValueError(f"Invalid frontmatter in {source}: missing closing delimiter")

        line = raw_text[cursor:next_newline]
        cursor = next_newline + 1

        if line == "---":
            return metadata, cursor

        if not line.strip():
            continue

        if ":" not in line:
            raise ValueError(f"Invalid frontmatter line in {source}: {line!r}")

        key, value = line.split(":", 1)
        metadata[key.strip()] = value.strip()

    raise ValueError(f"Invalid frontmatter in {source}: missing closing delimiter")


def _build_index() -> Dict[str, Path]:
    index: Dict[str, Path] = {}
    if not PROMPTS_DIR.exists():
        return index

    for prompt_path in sorted(PROMPTS_DIR.rglob("*.md")):
        if prompt_path.name == "SKILL.md":
            continue

        raw_text = _read_text_raw(prompt_path)
        metadata, _ = _parse_frontmatter(raw_text, prompt_path)
        prompt_name = metadata.get("name")
        if not prompt_name:
            raise ValueError(f"Prompt markdown is missing required 'name' metadata: {prompt_path}")

        existing = index.get(prompt_name)
        if existing is not None:
            raise ValueError(
                f"Duplicate prompt name '{prompt_name}' in {existing} and {prompt_path}"
            )

        index[prompt_name] = prompt_path

    return index


def _load_markdown_prompt(prompt_name: str) -> str | None:
    global _INDEX

    if _INDEX is None:
        _INDEX = _build_index()

    prompt_path = _INDEX.get(prompt_name)
    if prompt_path is None:
        return None

    raw_text = _read_text_raw(prompt_path)
    _, body_start = _parse_frontmatter(raw_text, prompt_path)
    return raw_text[body_start:]


def _load_legacy_prompt(prompt_name: str) -> str | None:
    from .preprocessor import prompts as preprocessor_prompts
    from .writer.prompts import prompt as writer_prompt_lib

    for source in (preprocessor_prompts, writer_prompt_lib):
        prompt_text = getattr(source, prompt_name, None)
        if isinstance(prompt_text, str):
            return prompt_text
    return None


def load_prompt(prompt_name: str) -> str:
    cached = _CACHE.get(prompt_name)
    if cached is not None:
        return cached

    prompt_text = _load_markdown_prompt(prompt_name)
    if prompt_text is None:
        prompt_text = _load_legacy_prompt(prompt_name)

    if prompt_text is None:
        raise KeyError(f"Prompt not found: {prompt_name}")

    _CACHE[prompt_name] = prompt_text
    return prompt_text
