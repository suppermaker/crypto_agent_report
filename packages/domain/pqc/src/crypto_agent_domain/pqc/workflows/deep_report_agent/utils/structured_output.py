from __future__ import annotations

from typing import Any, Type, TypeVar

from pydantic import BaseModel


T = TypeVar("T", bound=BaseModel)


def invoke_structured(llm: Any, *, schema: Type[T], prompt: str) -> T:
    """Invoke an LLM using tool/function calling structured output.

    Assumes the backend supports tool/function calling.
    Raises exception on failure.
    """

    runnable = llm.with_structured_output(schema)
    out = runnable.invoke(prompt)
    if isinstance(out, schema):
        return out
    return schema.model_validate(out)
