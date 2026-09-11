import pytest

from crypto_agent_domain.report.domain.report_schema import PromptOutputContractError, validate_prompt_output


def test_table_contract_accepts_enum_values_without_restricting_free_text() -> None:
    payload = {
        "var_4_1_1_1_table_1": {
            "rooms": [{"name": "arbitrary natural language", "v1": "符合", "v2": "不适用", "v3": "部分符合"}]
        }
    }
    assert validate_prompt_output("prompt_4_1_1_1_table1", payload) == payload


def test_table_contract_rejects_invalid_enum() -> None:
    with pytest.raises(PromptOutputContractError, match="invalid enum"):
        validate_prompt_output(
            "prompt_4_1_1_1_table1",
            {"var_4_1_1_1_table_1": {"rooms": [{"v1": "基本符合"}]}},
        )


def test_table_contract_rejects_wrong_root_structure() -> None:
    with pytest.raises(PromptOutputContractError, match="missing required root"):
        validate_prompt_output("prompt_4_1_1_1_table1", {"wrong": {}})


def test_unconfigured_free_text_prompt_remains_unconstrained() -> None:
    payload = {"free_text": "any evidence-grounded prose"}
    assert validate_prompt_output("prompt_free_text", payload) == payload
