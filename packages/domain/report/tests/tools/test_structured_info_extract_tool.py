from __future__ import annotations

import asyncio
import json
from typing import Any
import pytest
from pydantic import ValidationError

from langchain_core.messages import HumanMessage, SystemMessage

from crypto_agent_domain.report.capabilities.structured_info_extract_tool import StructuredInfoExtractToolClass
from crypto_agent_domain.report.capabilities.structured_info_extract_tool.types import (
    ExtractionRuntimeConfig,
    StructuredInfoExtractInput,
)
from crypto_agent_domain.report.domain.material_extraction import FieldGroup, TextSource, build_field_groups, content_hash
from crypto_agent_domain.report.tools import ToolExecutionContext, ToolExecutor, ToolRegistry


def _source(text: str) -> TextSource:
    return TextSource(
        source_id="source-a",
        source_type="uploaded_file",
        source_ref="file-a",
        source_name="a.txt",
        content_hash=content_hash(text),
        content=text,
    )


def _dense_search(segments, queries, limit, corpus_uri):
    _ = limit, corpus_uri
    ranking = [segment.segment_id for segment in segments]
    return {query: ranking for query in queries}


def _group(group_id: str) -> FieldGroup:
    return next(group for group in build_field_groups() if group.group_id == group_id)


def test_grouped_extraction_returns_traceable_projection(tmp_path) -> None:
    calls = 0

    async def model(messages: list[Any]) -> str:
        nonlocal calls
        calls += 1
        assert any(isinstance(item, SystemMessage) for item in messages)
        context = next(item.content for item in messages if isinstance(item, HumanMessage))
        segment_id = json.loads(context)[0]["segment_id"]
        return json.dumps(
            {
                "group_id": "general_overview",
                "claims": [
                    {
                        "field_path": "系统名称",
                        "value": "测试系统",
                        "evidence": [{"segment_id": segment_id, "quote": "测试系统"}],
                        "entity_id": None,
                    }
                ],
            },
            ensure_ascii=False,
        )

    async def run() -> None:
        registry = ToolRegistry()
        registry.register(StructuredInfoExtractToolClass(model_invoke=model, dense_search=_dense_search))
        result = await ToolExecutor(registry).execute(
            "structured_info_extract",
            {
                "sources": [_source("被测对象为测试系统。")],
                "data_dir": str(tmp_path),
                "groups": [_group("general_overview")],
            },
            ToolExecutionContext(),
        )
        output = result.result.data
        assert calls == 1
        assert output.model_call_count == 1
        assert output.accepted_mapped_claim_count == 1
        assert output.projection.key_info["系统名称"] == "测试系统"
        assert output.claims[0].anchors[0].quote == "测试系统"
        expected_run_id = f"extract_{content_hash({
            'corpus': output.extraction_corpus_id,
            'group': 'general_overview',
            'schema_version': output.schema_version,
            'prompt_version': output.prompt_version,
            'model_name': output.model_name,
        })[:20]}"
        assert output.claims[0].candidate_claims[0].extractor_run_id == expected_run_id

    asyncio.run(run())


def test_grouped_extraction_regenerates_after_schema_validation_error(tmp_path) -> None:
    calls = 0

    async def model(messages: list[Any]) -> str:
        nonlocal calls
        calls += 1
        if calls == 1:
            return "not json"
        assert "校验错误" in messages[-1].content
        return json.dumps({"group_id": "general_overview", "claims": []})

    async def run() -> None:
        registry = ToolRegistry()
        registry.register(StructuredInfoExtractToolClass(model_invoke=model, dense_search=_dense_search))
        result = await ToolExecutor(registry).execute(
            "structured_info_extract",
            {
                "sources": [_source("被测对象为测试系统。")],
                "data_dir": str(tmp_path),
                "groups": [_group("general_overview")],
            },
            ToolExecutionContext(),
        )

        assert calls == 2
        assert result.result.data.failed_group_count == 0

    asyncio.run(run())


def test_empty_group_retrieval_is_reported_without_model_call(tmp_path) -> None:
    calls = 0

    async def model(messages: list[Any]) -> str:
        nonlocal calls
        calls += 1
        return json.dumps({"group_id": "general_overview", "claims": []})

    def empty_dense(segments, queries, limit, corpus_uri):
        return {query: [] for query in queries}

    async def run() -> None:
        registry = ToolRegistry()
        registry.register(StructuredInfoExtractToolClass(model_invoke=model, dense_search=empty_dense))
        result = await ToolExecutor(registry).execute(
            "structured_info_extract",
            {
                "sources": [_source("zzzzzz")],
                "data_dir": str(tmp_path),
                "groups": [_group("general_overview")],
            },
            ToolExecutionContext(),
        )
        output = result.result.data
        assert calls == 0
        assert output.model_call_count == 0
        assert output.failed_group_count == 1
        assert output.issues[0].message == "group_candidate_context_is_empty"

    asyncio.run(run())


def test_invalid_claim_is_rejected_without_discarding_the_group(tmp_path) -> None:
    async def model(messages: list[Any]) -> str:
        context = next(item.content for item in messages if isinstance(item, HumanMessage))
        segment_id = json.loads(context)[0]["segment_id"]
        return json.dumps(
            {
                "group_id": "general_overview",
                "claims": [
                    {
                        "field_path": "unknown-field",
                        "value": "伪造值",
                        "evidence": [{"segment_id": segment_id, "quote": "测试系统"}],
                    }
                ],
            },
            ensure_ascii=False,
        )

    async def run() -> None:
        registry = ToolRegistry()
        registry.register(StructuredInfoExtractToolClass(model_invoke=model, dense_search=_dense_search))
        result = await ToolExecutor(registry).execute(
            "structured_info_extract",
            {
                "sources": [_source("被测对象为测试系统。")],
                "data_dir": str(tmp_path),
                "groups": [_group("general_overview")],
            },
            ToolExecutionContext(),
        )
        output = result.result.data
        assert output.failed_group_count == 0
        assert output.accepted_mapped_claim_count == 0
        assert output.projection.merged_info == {}
        assert output.issues[0].stage == "validation"
        assert output.issues[0].fatal is False

    asyncio.run(run())


def test_model_is_called_once_per_group_not_per_segment(tmp_path) -> None:
    calls: list[str] = []

    async def model(messages: list[Any]) -> str:
        system = next(item.content for item in messages if isinstance(item, SystemMessage))
        group_id = "general_overview" if "general_overview" in system else "general_physical"
        calls.append(group_id)
        return json.dumps({"group_id": group_id, "claims": []})

    async def run() -> None:
        registry = ToolRegistry()
        registry.register(StructuredInfoExtractToolClass(model_invoke=model, dense_search=_dense_search))
        long_text = "系统材料。" * 1000
        result = await ToolExecutor(registry).execute(
            "structured_info_extract",
            {
                "sources": [_source(long_text)],
                "data_dir": str(tmp_path),
                "groups": [_group("general_overview"), _group("general_physical")],
                "config": {"segmentation": {"target_tokens": 40, "max_tokens": 50, "overlap_tokens": 5}},
            },
            ToolExecutionContext(),
        )
        assert result.result.data.segment_count > 2
        assert result.result.data.model_call_count == 2
        assert len(calls) == 2

    asyncio.run(run())


def test_default_schema_uses_24_calls_independent_of_segment_count(tmp_path) -> None:
    calls = 0

    async def model(messages: list[Any]) -> str:
        nonlocal calls
        calls += 1
        system = next(item.content for item in messages if isinstance(item, SystemMessage))
        group = next(group for group in build_field_groups() if group.group_id in system)
        return json.dumps({"group_id": group.group_id, "claims": []})

    async def run() -> None:
        registry = ToolRegistry()
        registry.register(StructuredInfoExtractToolClass(model_invoke=model, dense_search=_dense_search))
        result = await ToolExecutor(registry).execute(
            "structured_info_extract",
            {
                "sources": [_source("材料正文。" * 2000)],
                "data_dir": str(tmp_path),
                "config": {"segmentation": {"target_tokens": 30, "max_tokens": 40, "overlap_tokens": 5}},
            },
            ToolExecutionContext(),
        )
        assert result.result.data.segment_count > 24
        assert result.result.data.group_count == 24
        assert result.result.data.model_call_count == 24
        assert calls == 24

    asyncio.run(run())


def test_claim_cannot_reference_segment_outside_group_candidate_context(tmp_path) -> None:
    async def model(messages: list[Any]) -> str:
        context = json.loads(next(item.content for item in messages if isinstance(item, HumanMessage)))
        assert len(context) == 1
        return json.dumps(
            {
                "group_id": "general_overview",
                "claims": [
                    {
                        "field_path": "系统名称",
                        "value": "第二系统",
                        "evidence": [{"segment_id": forbidden_segment_id, "quote": "第二系统"}],
                    }
                ],
            },
            ensure_ascii=False,
        )

    first = _source("第一系统")
    second_text = "第二系统"
    second = TextSource(
        source_id="source-b",
        source_type="uploaded_file",
        source_ref="file-b",
        source_name="b.txt",
        content_hash=content_hash(second_text),
        content=second_text,
    )
    from crypto_agent_domain.report.domain.material_extraction import segment_source

    forbidden_segment_id = segment_source(second)[0].segment_id

    def first_only_dense(segments, queries, limit, corpus_uri):
        _ = limit, corpus_uri
        return {query: [segments[0].segment_id] for query in queries}

    async def run() -> None:
        registry = ToolRegistry()
        registry.register(StructuredInfoExtractToolClass(model_invoke=model, dense_search=first_only_dense))
        result = await ToolExecutor(registry).execute(
            "structured_info_extract",
            {
                "sources": [first, second],
                "data_dir": str(tmp_path),
                "groups": [_group("general_overview")],
                "config": {
                    "sparse_top_k": 1,
                    "field_fused_top_k": 1,
                    "segmentation": {
                        "target_tokens": 600,
                        "max_tokens": 800,
                        "overlap_tokens": 80,
                        "version": "text-segmentation/v1",
                    },
                },
            },
            ToolExecutionContext(),
        )
        assert result.result.data.failed_group_count == 1
        assert result.result.data.accepted_claim_count == 0

    asyncio.run(run())


def test_default_context_budget_covers_largest_field_group() -> None:
    config = ExtractionRuntimeConfig()
    largest_group = max(len(group.fields) for group in build_field_groups())
    assert config.group_context_token_budget >= largest_group * config.segmentation.max_tokens


def test_custom_group_budget_is_validated_against_actual_field_count(tmp_path) -> None:
    fields = tuple(field for group in build_field_groups() for field in group.fields)[:18]
    oversized = FieldGroup(group_id="oversized", title="oversized", fields=fields)
    with pytest.raises(ValidationError, match="configured groups"):
        StructuredInfoExtractInput(
            sources=(_source("材料"),),
            data_dir=str(tmp_path),
            groups=(oversized,),
            config=ExtractionRuntimeConfig(group_context_token_budget=13_600),
        )


def test_small_canonical_group_can_use_its_actual_minimum_budget(tmp_path) -> None:
    field = _group("general_overview").fields[0]
    configured = FieldGroup(group_id="one_field", title="one field", fields=(field,))

    parsed = StructuredInfoExtractInput(
        sources=(_source("材料"),),
        data_dir=str(tmp_path),
        groups=(configured,),
        config=ExtractionRuntimeConfig(group_context_token_budget=800),
    )

    assert parsed.config.group_context_token_budget == 800


def test_custom_field_definition_must_match_canonical_schema(tmp_path) -> None:
    field = _group("general_overview").fields[0].model_copy(
        update={"value_schema": {"type": "integer"}}
    )
    configured = FieldGroup(group_id="modified", title="modified", fields=(field,))

    with pytest.raises(ValidationError, match="canonical schema"):
        StructuredInfoExtractInput(
            sources=(_source("材料"),),
            data_dir=str(tmp_path),
            groups=(configured,),
            config=ExtractionRuntimeConfig(group_context_token_budget=800),
        )


def test_dense_stage_has_a_finite_deadline(tmp_path, monkeypatch) -> None:
    import time

    monkeypatch.setenv("REPORT_DENSE_STAGE_TIMEOUT_SECONDS", "0.01")

    def blocking_dense(*_args):
        time.sleep(0.1)
        return {}

    async def run() -> None:
        tool = StructuredInfoExtractToolClass(
            model_invoke=lambda _messages: None,  # type: ignore[arg-type]
            dense_search=blocking_dense,
        )
        with pytest.raises(TimeoutError):
            await tool.execute(
                StructuredInfoExtractInput(
                    sources=(_source("材料"),),
                    data_dir=str(tmp_path),
                    groups=(_group("general_overview"),),
                ),
                ToolExecutionContext(),
            )

    asyncio.run(run())
