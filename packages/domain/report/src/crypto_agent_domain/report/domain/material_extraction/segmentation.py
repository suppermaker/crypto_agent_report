from __future__ import annotations

import re
from dataclasses import dataclass

from .identity import build_segment_id, content_hash
from .types import SegmentationConfig, TextSegment, TextSource

# Counting every non-whitespace code point gives segment budgets a strict source-size
# upper bound instead of allowing an arbitrarily long identifier to count as one token.
_TOKEN_PATTERN = re.compile(r"[^\s]", re.UNICODE)
_STRONG_BOUNDARY = re.compile(r"(?:\n\s*\n|[。！？!?]\s*)$", re.UNICODE)
SEGMENTATION_VERSION = "text-segmentation/v1"


@dataclass(frozen=True)
class _Token:
    start: int
    end: int


def tokenize_with_offsets(text: str) -> tuple[tuple[int, int], ...]:
    """Return deterministic lexical token offsets without external tokenizer state."""
    return tuple((match.start(), match.end()) for match in _TOKEN_PATTERN.finditer(text))


def segment_source(source: TextSource, config: SegmentationConfig | None = None) -> list[TextSegment]:
    config = config or SegmentationConfig()
    _validate_config(config)
    if source.content_hash != content_hash(source.content):
        raise ValueError("text source content_hash does not match its content")
    tokens = [_Token(*offsets) for offsets in tokenize_with_offsets(source.content)]
    if not tokens:
        return []

    segments: list[TextSegment] = []
    start_token = 0
    while start_token < len(tokens):
        hard_end = min(start_token + config.max_tokens, len(tokens))
        target_end = min(start_token + config.target_tokens, hard_end)
        end_token = _select_boundary(source.content, tokens, target_end, hard_end)
        char_start = tokens[start_token].start
        char_end = tokens[end_token - 1].end
        text = source.content[char_start:char_end]
        segment_id = build_segment_id(
            source_id=source.source_id,
            source_content_hash=source.content_hash,
            char_start=char_start,
            char_end=char_end,
            segmentation=config,
        )
        segments.append(
            TextSegment(
                segment_id=segment_id,
                source_id=source.source_id,
                source_name=source.source_name,
                ordinal=len(segments),
                char_start=char_start,
                char_end=char_end,
                text=text,
                token_count=end_token - start_token,
                content_hash=content_hash(text),
            )
        )
        if end_token == len(tokens):
            break
        start_token = max(start_token + 1, end_token - config.overlap_tokens)
    return segments


def segment_sources(
    sources: list[TextSource] | tuple[TextSource, ...], config: SegmentationConfig | None = None
) -> list[TextSegment]:
    output: list[TextSegment] = []
    for source in sources:
        output.extend(segment_source(source, config))
    return output


def _select_boundary(text: str, tokens: list[_Token], target_end: int, hard_end: int) -> int:
    if hard_end == len(tokens):
        return hard_end
    for candidate in range(target_end, hard_end + 1):
        previous_end = tokens[candidate - 1].end
        next_start = tokens[candidate].start if candidate < len(tokens) else len(text)
        if _STRONG_BOUNDARY.search(text, max(0, previous_end - 3), next_start):
            return candidate
    return hard_end


def _validate_config(config: SegmentationConfig) -> None:
    if config.version != SEGMENTATION_VERSION:
        raise ValueError(f"unsupported segmentation version: {config.version}")
    if config.target_tokens > config.max_tokens:
        raise ValueError("target_tokens must not exceed max_tokens")
    if config.overlap_tokens >= config.max_tokens:
        raise ValueError("overlap_tokens must be less than max_tokens")
