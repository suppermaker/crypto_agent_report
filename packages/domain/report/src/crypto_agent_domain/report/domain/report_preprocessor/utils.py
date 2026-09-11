from __future__ import annotations

import re
from typing import Any


def generate_prompts(schema: Any, target_depth: int, prompt_template: str) -> list[dict[str, str]]:
    """Generate the legacy prompt manifest for callers migrating to field groups."""
    generated: list[dict[str, str]] = []

    def flatten_leaves(node: Any, current_path: str) -> list[str]:
        if isinstance(node, dict):
            lines: list[str] = []
            for key, value in node.items():
                path = f"{current_path}-{key}" if current_path else str(key)
                lines.extend(flatten_leaves(value, path))
            return lines
        note = str(node).replace("\n", " ") or (
            "如用户提供信息中未解析到此字段，不允许将此字段加入到你的输出JSON中，直接忽略输出该字段"
        )
        return [f'字段："{current_path}"；备注：{note}。']

    def traverse(node: Any, level: int, prefix: str) -> None:
        if level == target_depth or not isinstance(node, dict):
            generated.append(
                {
                    "path": prefix,
                    "prompt": prompt_template.format(
                        path=prefix,
                        info_list_text="\n".join(flatten_leaves(node, prefix)),
                    ),
                }
            )
            return
        for key, value in node.items():
            path = f"{prefix}-{key}" if prefix else str(key)
            traverse(value, level + 1, path)

    if target_depth < 1:
        raise ValueError("target_depth must be positive")
    traverse(schema, 1, "")
    return generated


def split_text_to_chunks(text: str, chunk_size: int = 20_000, window_size: int = 1_000) -> list[str]:
    """Preserve the published legacy character-chunking API for external callers."""
    if not isinstance(text, str):
        raise ValueError("输入必须是字符串类型")
    if chunk_size <= 0 or window_size < 0:
        raise ValueError("chunk_size must be positive and window_size must be non-negative")
    chunks: list[str] = []
    remaining = text
    while len(remaining) > chunk_size:
        start = max(0, chunk_size - window_size)
        end = min(len(remaining), chunk_size + window_size)
        window = remaining[start:end]
        target = chunk_size - start
        newlines = [index for index, character in enumerate(window) if character == "\n"]
        if newlines:
            split_at = start + min(newlines, key=lambda index: abs(index - target)) + 1
        else:
            terminators = list(re.finditer(r"[。！？.!?]", window))
            split_at = (
                start + min(terminators, key=lambda match: abs(match.start() - target)).end()
                if terminators
                else chunk_size
            )
        chunks.append(remaining[:split_at])
        remaining = remaining[split_at:]
    if remaining:
        chunks.append(remaining)
    return chunks
