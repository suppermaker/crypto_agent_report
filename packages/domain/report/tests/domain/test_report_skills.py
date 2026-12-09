from pathlib import Path

import pytest

from crypto_agent_domain.report.domain.report_skills import discover_skills, load_skill_instructions


def _write_skill(root: Path, name: str, body: bytes, *, description: str = "Chapter workflow") -> None:
    directory = root / name
    directory.mkdir()
    header = f"---\nname: {name}\ndescription: {description}\n---\n"
    (directory / "SKILL.md").write_bytes(header.encode("utf-8") + body)


def test_catalog_reads_only_metadata_and_decodes_only_the_selected_body(tmp_path: Path) -> None:
    _write_skill(tmp_path, "risk-analysis", "按证据生成风险分析。".encode("utf-8"))
    _write_skill(tmp_path, "other-chapter", b"\xff")

    catalog = discover_skills(tmp_path)
    assert {name: entry.description for name, entry in catalog.items()} == {
        "risk-analysis": "Chapter workflow",
        "other-chapter": "Chapter workflow",
    }
    assert load_skill_instructions("risk-analysis", root=tmp_path) == "按证据生成风险分析。"
    with pytest.raises(ValueError, match="instructions must be UTF-8"):
        load_skill_instructions("other-chapter", root=tmp_path)


def test_configured_skill_must_exist(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="Unknown report Skill 'missing'"):
        load_skill_instructions("missing", root=tmp_path)


def test_invalid_metadata_fails_during_discovery(tmp_path: Path) -> None:
    _write_skill(tmp_path, "risk-analysis", b"Instructions", description="''")
    with pytest.raises(ValueError, match="requires a nonempty description"):
        discover_skills(tmp_path)
