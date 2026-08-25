from __future__ import annotations

from crypto_agent_domain.report.workflows.report_lifecycle.prompts import (
    ORCHESTRATOR_SYSTEM_PROMPT,
    STABLE_BLOCK,
    build_system_prompt,
    dynamic_block,
)


def test_system_prompt_keeps_stable_block_prefix() -> None:
    prompt = build_system_prompt(phase="writer", flags={"ctx": True})

    assert prompt.startswith(STABLE_BLOCK)
    assert "phase: writer" in prompt
    assert "ctx=True" in prompt


def test_default_system_prompt_is_compatible_constant() -> None:
    assert ORCHESTRATOR_SYSTEM_PROMPT == build_system_prompt()
    assert "read_local_file" in ORCHESTRATOR_SYSTEM_PROMPT
    assert "run_image_agent_tool" in ORCHESTRATOR_SYSTEM_PROMPT


def test_dynamic_block_stays_small() -> None:
    assert len(dynamic_block(flags={"a": 1, "b": "x"})) < 200


def test_dynamic_block_sanitizes_runtime_values() -> None:
    block = dynamic_block(
        phase="writer\n- injected: true",
        language="zh<script>",
        flags={"x\nbad": "1\n2"},
    )

    assert "injected: true" not in block
    assert "<script>" not in block
    assert "x_bad=1_2" in block
