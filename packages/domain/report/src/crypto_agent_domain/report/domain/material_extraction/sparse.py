from __future__ import annotations

import math
import unicodedata
from collections import Counter
from dataclasses import dataclass
from typing import Iterable, Mapping, Sequence


TOKENIZER_VERSION = "unicode-alnum-cjk-1-2gram/v1"


def _is_cjk(character: str) -> bool:
    codepoint = ord(character)
    return (
        0x3400 <= codepoint <= 0x4DBF
        or 0x4E00 <= codepoint <= 0x9FFF
        or 0xF900 <= codepoint <= 0xFAFF
        or 0x20000 <= codepoint <= 0x2EBEF
        or 0x30000 <= codepoint <= 0x323AF
    )


def tokenize_unicode(text: str, *, version: str = TOKENIZER_VERSION) -> list[str]:
    """Tokenize Unicode alphanumerics and contiguous CJK text deterministically."""
    if version != TOKENIZER_VERSION:
        raise ValueError(f"unsupported sparse tokenizer version: {version!r}")
    if not isinstance(text, str):
        raise TypeError("text must be a string")

    tokens: list[str] = []
    alphanumeric: list[str] = []
    cjk: list[str] = []

    def flush_alphanumeric() -> None:
        if alphanumeric:
            tokens.append("".join(alphanumeric).casefold())
            alphanumeric.clear()

    def flush_cjk() -> None:
        if not cjk:
            return
        sequence = "".join(cjk)
        tokens.extend(sequence)
        tokens.extend(sequence[index : index + 2] for index in range(len(sequence) - 1))
        cjk.clear()

    for character in unicodedata.normalize("NFKC", text):
        if _is_cjk(character):
            flush_alphanumeric()
            cjk.append(character)
            continue
        flush_cjk()
        if unicodedata.category(character)[0] in {"L", "N"}:
            alphanumeric.append(character)
        else:
            flush_alphanumeric()

    flush_alphanumeric()
    flush_cjk()
    return tokens


@dataclass(frozen=True, slots=True)
class BM25Config:
    k1: float = 1.5
    b: float = 0.75
    tokenizer_version: str = TOKENIZER_VERSION

    def __post_init__(self) -> None:
        if self.k1 <= 0:
            raise ValueError("BM25 k1 must be positive")
        if not 0 <= self.b <= 1:
            raise ValueError("BM25 b must be between 0 and 1")
        if self.tokenizer_version != TOKENIZER_VERSION:
            raise ValueError(
                f"unsupported sparse tokenizer version: {self.tokenizer_version!r}"
            )


@dataclass(frozen=True, slots=True)
class SparseSearchResult:
    document_id: str
    score: float


class BM25Index:
    """An immutable Okapi BM25 index over explicitly identified documents."""

    def __init__(
        self,
        documents: Mapping[str, str] | Iterable[tuple[str, str]],
        *,
        config: BM25Config | None = None,
    ) -> None:
        self.config = config or BM25Config()
        items = list(documents.items() if isinstance(documents, Mapping) else documents)
        if not items:
            raise ValueError("BM25 corpus must contain at least one document")

        document_ids = [document_id for document_id, _ in items]
        if any(not document_id for document_id in document_ids):
            raise ValueError("BM25 document IDs must be non-empty")
        if len(document_ids) != len(set(document_ids)):
            raise ValueError("BM25 document IDs must be unique")
        if any(not isinstance(text, str) for _, text in items):
            raise TypeError("BM25 document text must be a string")

        self._document_ids = tuple(document_ids)
        self._term_frequencies = tuple(
            Counter(tokenize_unicode(text, version=self.config.tokenizer_version))
            for _, text in items
        )
        self._document_lengths = tuple(
            sum(term_frequency.values()) for term_frequency in self._term_frequencies
        )
        self._average_document_length = sum(self._document_lengths) / len(items)

        document_frequencies: Counter[str] = Counter()
        for term_frequency in self._term_frequencies:
            document_frequencies.update(term_frequency.keys())
        self._inverse_document_frequencies = {
            term: math.log(
                1
                + (len(items) - frequency + 0.5)
                / (frequency + 0.5)
            )
            for term, frequency in document_frequencies.items()
        }

    @property
    def document_ids(self) -> tuple[str, ...]:
        return self._document_ids

    def search(self, query: str, *, limit: int) -> list[SparseSearchResult]:
        if limit <= 0:
            raise ValueError("BM25 search limit must be positive")
        query_terms = set(tokenize_unicode(query, version=self.config.tokenizer_version))
        if not query_terms:
            raise ValueError("BM25 query must contain at least one searchable token")

        results: list[SparseSearchResult] = []
        for document_id, term_frequency, document_length in zip(
            self._document_ids,
            self._term_frequencies,
            self._document_lengths,
            strict=True,
        ):
            score = self._score_document(
                query_terms=query_terms,
                term_frequency=term_frequency,
                document_length=document_length,
            )
            if score > 0:
                results.append(SparseSearchResult(document_id=document_id, score=score))

        results.sort(key=lambda result: (-result.score, result.document_id))
        return results[:limit]

    def _score_document(
        self,
        *,
        query_terms: set[str],
        term_frequency: Counter[str],
        document_length: int,
    ) -> float:
        length_ratio = (
            document_length / self._average_document_length
            if self._average_document_length
            else 0.0
        )
        length_normalization = 1 - self.config.b + self.config.b * length_ratio

        score = 0.0
        for term in query_terms:
            frequency = term_frequency.get(term, 0)
            if not frequency:
                continue
            numerator = frequency * (self.config.k1 + 1)
            denominator = frequency + self.config.k1 * length_normalization
            score += self._inverse_document_frequencies[term] * numerator / denominator
        return score


def build_bm25_index(
    documents: Sequence[tuple[str, str]], *, config: BM25Config | None = None
) -> BM25Index:
    return BM25Index(documents, config=config)
