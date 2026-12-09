from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO

import yaml

SKILLS_DIR = Path(__file__).resolve().parents[1] / "assets" / "skills"
_SKILL_NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


@dataclass(frozen=True, slots=True)
class SkillMetadata:
    name: str
    description: str
    path: Path


def _read_metadata(source: BinaryIO, path: Path) -> SkillMetadata:
    if source.readline().rstrip(b"\r\n") != b"---":
        raise ValueError(f"Skill requires YAML frontmatter: {path}")
    header: list[bytes] = []
    for line in source:
        if line.rstrip(b"\r\n") == b"---":
            break
        header.append(line)
    else:
        raise ValueError(f"Skill frontmatter has no closing delimiter: {path}")

    try:
        metadata = yaml.safe_load(b"".join(header).decode("utf-8"))
    except (UnicodeError, yaml.YAMLError) as exc:
        raise ValueError(f"Invalid skill frontmatter: {path}") from exc
    if not isinstance(metadata, dict):
        raise ValueError(f"Skill frontmatter must be a mapping: {path}")

    name = metadata.get("name")
    if (
        not isinstance(name, str)
        or len(name) > 64
        or not _SKILL_NAME.fullmatch(name)
        or name != path.parent.name
    ):
        raise ValueError(f"Invalid skill name or directory mismatch: {path}")
    description = metadata.get("description")
    if not isinstance(description, str) or not description.strip() or len(description) > 1024:
        raise ValueError(f"Skill requires a nonempty description of up to 1024 characters: {path}")
    return SkillMetadata(name, description.strip(), path)


def discover_skills(root: Path = SKILLS_DIR) -> dict[str, SkillMetadata]:
    catalog = {}
    for directory in sorted(root.iterdir()):
        if directory.is_dir():
            path = directory / "SKILL.md"
            with path.open("rb") as source:
                metadata = _read_metadata(source, path)
            catalog[metadata.name] = metadata
    return catalog


def load_skill_instructions(name: str, *, root: Path = SKILLS_DIR) -> str:
    skill = discover_skills(root).get(name)
    if skill is None:
        raise ValueError(f"Unknown report Skill {name!r} in {root}")
    with skill.path.open("rb") as source:
        if _read_metadata(source, skill.path) != skill:
            raise ValueError(f"Skill metadata changed during loading: {skill.path}")
        try:
            instructions = source.read().decode("utf-8").strip()
        except UnicodeError as exc:
            raise ValueError(f"Skill instructions must be UTF-8: {skill.path}") from exc
    if not instructions:
        raise ValueError(f"Skill instructions are empty: {skill.path}")
    return instructions
