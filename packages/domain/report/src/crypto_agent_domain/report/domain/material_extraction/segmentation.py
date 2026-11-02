from __future__ import annotations

import re
from dataclasses import dataclass

from .identity import build_segment_id, content_hash
from .types import SegmentationConfig, TextSegment, TextSource

_TOKEN_PATTERN = re.compile(r"[^\s]", re.UNICODE)
_STRONG_BOUNDARY = re.compile(r"(?:\n\s*\n|[。！？!?]\s*)$", re.UNICODE)
_NUMERIC_HEADING = re.compile(r"^(\d+(?:\.\d+)*)([.、])?(\s*)(\S.*)$")
_CHINESE_HEADING = re.compile(r"^第([一二三四五六七八九十百千0-9]+)(章|节|篇|部分)\s*(.*)$")
_TOC_LINE = re.compile(r"^目\s*录$")
_TOC_ENTRY = re.compile(r"(?:[.．…·]{2,}|\s)\s*\d+\s*$")
_VERSIONS = {"text-segmentation/v1", "text-segmentation/v2"}
SEGMENTATION_VERSION = "text-segmentation/v2"

@dataclass(frozen=True)
class _Token:
    start: int
    end: int

@dataclass(frozen=True)
class _Heading:
    start: int
    end: int
    level: int
    title: str

def tokenize_with_offsets(text: str) -> tuple[tuple[int, int], ...]:
    return tuple((match.start(), match.end()) for match in _TOKEN_PATTERN.finditer(text))

def segment_source(source: TextSource, config: SegmentationConfig | None = None) -> list[TextSegment]:
    config = config or SegmentationConfig()
    _validate_config(config)
    if source.content_hash != content_hash(source.content):
        raise ValueError("text source content_hash does not match its content")
    if config.version == "text-segmentation/v1" or source.source_type == "user_message":
        return _segment_ranges(source, config, [(0, len(source.content), (), None, "window")])
    headings, excluded = _scan_structure(source.content)
    if not headings:
        return _segment_ranges(source, config, [(a, b, (), None, "window") for a, b in _subtract_ranges(len(source.content), excluded)])
    ranges: list[tuple[int, int, tuple[str, ...], str | None, str]] = []
    for a, b in _subtract_ranges(headings[0].start, excluded):
        ranges.append((a, b, (), None, "window"))
    stack: list[tuple[int, str]] = []
    for index, heading in enumerate(headings):
        while stack and stack[-1][0] >= heading.level:
            stack.pop()
        stack.append((heading.level, heading.title))
        next_heading = headings[index + 1] if index + 1 < len(headings) else None
        end = next_heading.start if next_heading is not None else len(source.content)
        heading_only_parent = (
            next_heading is not None
            and next_heading.level > heading.level
            and not source.content[heading.end:end].strip()
        )
        if not heading_only_parent:
            ranges.append((heading.start, end, tuple(title for _, title in stack), heading.title, "section"))
    return _segment_ranges(source, config, ranges)

def segment_sources(sources: list[TextSource] | tuple[TextSource, ...], config: SegmentationConfig | None = None) -> list[TextSegment]:
    return [segment for source in sources for segment in segment_source(source, config)]

def _segment_ranges(source: TextSource, config: SegmentationConfig, ranges: list[tuple[int, int, tuple[str, ...], str | None, str]]) -> list[TextSegment]:
    segments: list[TextSegment] = []
    for range_start, range_end, chapter_path, section_title, kind in ranges:
        tokens = [_Token(range_start + a, range_start + b) for a, b in tokenize_with_offsets(source.content[range_start:range_end])]
        if not tokens:
            continue
        start_token = 0
        while start_token < len(tokens):
            hard_end = min(start_token + config.max_tokens, len(tokens))
            if len(tokens) <= config.max_tokens:
                end_token = len(tokens)
            else:
                target_end = min(start_token + config.target_tokens, hard_end)
                selector = _select_boundary_v1 if config.version == "text-segmentation/v1" else _select_boundary_v2
                end_token = selector(source.content, tokens, start_token, target_end, hard_end)
            char_start, char_end = tokens[start_token].start, tokens[end_token - 1].end
            text = source.content[char_start:char_end]
            retrieval_text = text if not chapter_path else f"章节路径：{' > '.join(chapter_path)}\n{text}"
            segment_id = build_segment_id(source_id=source.source_id, source_content_hash=source.content_hash, char_start=char_start, char_end=char_end, segmentation=config)
            segments.append(TextSegment(segment_id=segment_id, source_id=source.source_id, source_name=source.source_name, ordinal=len(segments), char_start=char_start, char_end=char_end, text=text, token_count=end_token-start_token, content_hash=content_hash(text), retrieval_text=retrieval_text, chapter_path=chapter_path, section_title=section_title, segment_kind=kind))
            if end_token == len(tokens): break
            start_token = max(start_token + 1, end_token - config.overlap_tokens)
    return segments

def _scan_structure(text: str) -> tuple[list[_Heading], list[tuple[int, int]]]:
    headings, excluded = [], []
    list_item_starts = _single_level_list_starts(text)
    in_toc = False
    toc_start = None
    offset = 0
    for raw_line in text.splitlines(keepends=True):
        line = raw_line.rstrip("\r\n")
        stripped = line.strip()
        line_start = offset + len(line) - len(line.lstrip())
        line_end = offset + len(line)
        offset += len(raw_line)
        if _TOC_LINE.fullmatch(stripped):
            in_toc, toc_start = True, line_start
            continue
        heading = None if line_start in list_item_starts else _parse_heading(stripped, line_start, line_end)
        if in_toc:
            if heading and not _TOC_ENTRY.search(stripped):
                excluded.append((toc_start or 0, line_start)); in_toc = False
            else:
                continue
        if heading: headings.append(heading)
    if in_toc: excluded.append((toc_start or 0, len(text)))
    return headings, excluded

def _single_level_list_starts(text: str) -> set[int]:
    entries: list[tuple[int, int, int]] = []
    offset = 0
    for line_index, raw_line in enumerate(text.splitlines(keepends=True)):
        line = raw_line.rstrip("\r\n")
        match = re.fullmatch(r"\s*(\d+)\.\s+\S.*", line)
        if match:
            entries.append((line_index, int(match.group(1)), offset + len(line) - len(line.lstrip())))
        offset += len(raw_line)

    list_starts: set[int] = set()
    run: list[tuple[int, int, int]] = []
    for entry in entries:
        if run and (entry[0] != run[-1][0] + 1 or entry[1] != run[-1][1] + 1):
            if len(run) >= 3:
                list_starts.update(item[2] for item in run)
            run = []
        run.append(entry)
    if len(run) >= 3:
        list_starts.update(item[2] for item in run)
    return list_starts


def _parse_heading(line: str, start: int, end: int) -> _Heading | None:
    if not line or len(line) > 100 or _TOC_ENTRY.search(line): return None
    chinese = _CHINESE_HEADING.fullmatch(line)
    if chinese:
        return _Heading(start, end, 1 if chinese.group(2) in {"章", "篇", "部分"} else 2, line)
    numeric = _NUMERIC_HEADING.fullmatch(line)
    if not numeric: return None
    number, delimiter, whitespace, title = numeric.groups()
    parts = number.split(".")
    if int(parts[0]) > 99 or len(parts) > 5 or any(int(part) > 99 for part in parts): return None
    if len(parts) == 1 and delimiter is None: return None
    if re.fullmatch(r"(?:19|20)\d{2}[-/.年]\d{1,2}[-/.月]\d{1,2}日?", line): return None
    if re.fullmatch(r"\d{1,3}(?:\.\d{1,3}){3}(?::\d+)?", line): return None
    if len(parts) == 1 and whitespace and any(mark in title for mark in "，,。；;：:"): return None
    if title.endswith(("。", "；", ";", "，", ",")): return None
    return _Heading(start, end, len(parts), line)

def _subtract_ranges(length: int, excluded: list[tuple[int, int]]) -> list[tuple[int, int]]:
    cursor, output = 0, []
    for start, end in sorted(excluded):
        if cursor < start: output.append((cursor, start))
        cursor = max(cursor, end)
    if cursor < length: output.append((cursor, length))
    return output

def _select_boundary_v1(text: str, tokens: list[_Token], start_token: int, target_end: int, hard_end: int) -> int:
    if hard_end == len(tokens):
        return hard_end
    for candidate in range(target_end, hard_end + 1):
        previous_end = tokens[candidate - 1].end
        next_start = tokens[candidate].start if candidate < len(tokens) else len(text)
        if _STRONG_BOUNDARY.search(text, max(0, previous_end - 3), next_start):
            return candidate
    return hard_end


def _select_boundary_v2(text: str, tokens: list[_Token], start_token: int, target_end: int, hard_end: int) -> int:
    if hard_end == len(tokens):
        return hard_end
    # Search around the target, but avoid selecting a tiny prefix after overlap.
    minimum = min(target_end, start_token + max(1, (target_end - start_token) // 2))
    candidates: dict[int, list[int]] = {0: [], 1: [], 2: []}
    for candidate in range(minimum, hard_end + 1):
        previous_end = tokens[candidate - 1].end
        next_start = tokens[candidate].start if candidate < len(tokens) else len(text)
        gap = text[previous_end:next_start]
        if re.search(r"\n\s*\n", gap):
            candidates[0].append(candidate)
        elif "\n" in gap:
            candidates[1].append(candidate)
        elif re.search(r"[。！？!?]\s*$", text[max(tokens[candidate - 1].start, previous_end - 1):next_start]):
            candidates[2].append(candidate)
    for priority in (0, 1, 2):
        if candidates[priority]:
            return min(candidates[priority], key=lambda candidate: (abs(candidate - target_end), candidate < target_end))
    return hard_end

def _validate_config(config: SegmentationConfig) -> None:
    if config.version not in _VERSIONS: raise ValueError(f"unsupported segmentation version: {config.version}")
    if config.target_tokens > config.max_tokens: raise ValueError("target_tokens must not exceed max_tokens")
    if config.overlap_tokens >= config.max_tokens: raise ValueError("overlap_tokens must be less than max_tokens")
