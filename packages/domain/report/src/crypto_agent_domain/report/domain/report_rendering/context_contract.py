from __future__ import annotations

from copy import deepcopy
from typing import Any


_EMPTY_IMAGE_LISTS = {
    "var_2_2_images",
    "var_3_2_3_images",
    *(f"var_A_{index}_images" for index in range(1, 9)),
    "var_B_2_1_images",
    "var_B_4_1_images",
}

_OPTIONAL_DEFAULTS: dict[str, Any] = {
    **{key: [] for key in _EMPTY_IMAGE_LISTS},
    "var_B_1_table_1": {"text": {"type": "", "date": "", "firm": "", "money": "", "unit_price": ""}, "images": []},
    "var_B_2_table_1": {"date_in": "", "date_out": "", "firm": "", "personnel": ""},
    "var_B_2_table_2": {"text": {"date_in": "", "date_out": "", "firm": "", "site": "", "personnel": ""}, "images": []},
    "var_B_3_table_1": {"images": []},
    "var_B_3_table_2": {"images": []},
    "var_B_3_table_3": {"text": {"name": "", "date": ""}, "images": []},
    "var_B_3_table_4": {"text": {"date": ""}, "images": []},
    "var_B_4_table_1": {"rooms": []},
    "var_B_5_table_1": {"text": {"name": "", "date": ""}, "images": []},
}


def complete_render_context(context: dict[str, Any]) -> dict[str, Any]:
    """Add only contractually optional template fields; never synthesize report facts."""
    completed = {key: deepcopy(value) for key, value in _OPTIONAL_DEFAULTS.items()}
    completed.update(context)
    return completed


def missing_required_variables(template_variables: set[str], context: dict[str, Any]) -> list[str]:
    return sorted(template_variables - context.keys())
