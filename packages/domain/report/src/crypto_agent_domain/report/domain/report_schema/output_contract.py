from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


ASSESSMENT_RESULTS = frozenset({"符合", "部分符合", "不符合", "不适用"})


class PromptOutputContract(BaseModel):
    """Structural and discrete-value contract; free-text leaf values stay unconstrained."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    required_root_keys: frozenset[str] = Field(min_length=1)
    allow_additional_root_keys: bool = False
    recursive_enum_fields: dict[str, frozenset[str]] = Field(default_factory=dict)


class PromptOutputContractError(ValueError):
    pass


PROMPT_OUTPUT_CONTRACTS: dict[str, PromptOutputContract] = {
    "prompt_4_1_1_1_table1": PromptOutputContract(
        required_root_keys=frozenset({"var_4_1_1_1_table_1"}),
        recursive_enum_fields={key: ASSESSMENT_RESULTS for key in ("v1", "v2", "v3")},
    ),
    "prompt_4_1_2_1_table1": PromptOutputContract(
        required_root_keys=frozenset({"var_4_1_2_1_table_1"}),
        recursive_enum_fields={key: ASSESSMENT_RESULTS for key in ("v1", "v2", "v3", "v4", "v5")},
    ),
    "prompt_4_1_3_1_table1": PromptOutputContract(
        required_root_keys=frozenset({"var_4_1_3_1_table_1"}),
        recursive_enum_fields={key: ASSESSMENT_RESULTS for key in ("v1", "v2", "v3", "v4")},
    ),
    "prompt_4_1_4_1_table1": PromptOutputContract(
        required_root_keys=frozenset({"var_4_1_4_1_table_1"}),
        recursive_enum_fields={key: ASSESSMENT_RESULTS for key in ("v1", "v2", "v3", "v4", "v5", "v6", "v7", "v8")},
    ),
    "prompt_4_1_4_1_table2": PromptOutputContract(
        required_root_keys=frozenset({"var_4_1_4_1_table_2"}),
        recursive_enum_fields={"v1": ASSESSMENT_RESULTS},
    ),
    "prompt_4_1_4_1_table3": PromptOutputContract(
        required_root_keys=frozenset({"var_4_1_4_1_table_3"}),
        recursive_enum_fields={"v1": ASSESSMENT_RESULTS},
    ),
    "prompt_4_1_4_1_table4": PromptOutputContract(
        required_root_keys=frozenset({"var_4_1_4_1_table_4"}),
        recursive_enum_fields={"v1": ASSESSMENT_RESULTS},
    ),
    "prompt_4_2_1_1_table1": PromptOutputContract(
        required_root_keys=frozenset({"var_4_2_1_1_table_1"}),
        recursive_enum_fields={key: ASSESSMENT_RESULTS for key in ("v1", "v2", "v3", "v4")},
    ),
    "prompt_4_2_2_1_table1": PromptOutputContract(
        required_root_keys=frozenset({"var_4_2_2_1_table_1"}),
        recursive_enum_fields={key: ASSESSMENT_RESULTS for key in ("v1", "v2", "v3", "v4", "v5")},
    ),
    "prompt_4_2_3_1_table1": PromptOutputContract(
        required_root_keys=frozenset({"var_4_2_3_1_table_1"}),
        recursive_enum_fields={key: ASSESSMENT_RESULTS for key in ("v1", "v2", "v3", "v4", "v5")},
    ),
    "prompt_4_2_4_1_table1": PromptOutputContract(
        required_root_keys=frozenset({"var_4_2_4_1_table_1"}),
        recursive_enum_fields={key: ASSESSMENT_RESULTS for key in ("v1", "v2", "v3")},
    ),
}


def validate_prompt_output(prompt_name: str, payload: dict[str, object]) -> dict[str, object]:
    contract = PROMPT_OUTPUT_CONTRACTS.get(prompt_name)
    if contract is None:
        return payload
    root_keys = set(payload)
    missing = contract.required_root_keys - root_keys
    unexpected = root_keys - contract.required_root_keys
    if missing:
        raise PromptOutputContractError(f"missing required root keys: {sorted(missing)}")
    if unexpected and not contract.allow_additional_root_keys:
        raise PromptOutputContractError(f"unexpected root keys: {sorted(unexpected)}")
    for root_key in contract.required_root_keys:
        _validate_enum_fields(payload[root_key], contract.recursive_enum_fields, path=root_key)
    return payload


def _validate_enum_fields(value: object, rules: dict[str, frozenset[str]], *, path: str) -> None:
    if isinstance(value, dict):
        for key, nested in value.items():
            nested_path = f"{path}.{key}"
            allowed = rules.get(str(key))
            if allowed is not None and nested not in (None, ""):
                if not isinstance(nested, str) or nested not in allowed:
                    raise PromptOutputContractError(
                        f"invalid enum at {nested_path}: expected one of {sorted(allowed)}"
                    )
            _validate_enum_fields(nested, rules, path=nested_path)
    elif isinstance(value, list):
        for index, nested in enumerate(value):
            _validate_enum_fields(nested, rules, path=f"{path}[{index}]")
