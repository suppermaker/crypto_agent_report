from __future__ import annotations

import math

TOKEN_ESTIMATOR = "utf8-bytes-ceil-div-3/v1"
DEFAULT_CONTEXT_WINDOW_TOKENS = 8_192
DEFAULT_OUTPUT_RESERVE_TOKENS = 2_048


def estimate_tokens(text: str) -> int:
    """Return a documented conservative estimate when provider tokenization is unavailable."""
    if not text:
        return 0
    return max(1, math.ceil(len(text.encode("utf-8")) / 3))


def available_input_tokens(
    *,
    context_window_tokens: int = DEFAULT_CONTEXT_WINDOW_TOKENS,
    output_reserve_tokens: int = DEFAULT_OUTPUT_RESERVE_TOKENS,
) -> int:
    if context_window_tokens <= 0 or output_reserve_tokens < 0:
        raise ValueError("context and output token budgets must be non-negative")
    available = context_window_tokens - output_reserve_tokens
    if available <= 0:
        raise ValueError("output reserve leaves no input token budget")
    return available
