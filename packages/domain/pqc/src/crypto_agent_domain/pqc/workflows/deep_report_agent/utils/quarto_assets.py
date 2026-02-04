from __future__ import annotations

import hashlib
import re
from collections import defaultdict
from typing import Any, Dict, Iterable, List, Tuple

from ..core.states import GeneratedAsset


_DEF_ID_RE = re.compile(r"\{\s*#(?P<id>(?:tbl|fig|eq)-[A-Za-z0-9][\w-]*)")


def _stable_suffix(section_id: str) -> str:
    sid = str(section_id or "").strip()
    if not sid:
        return "root"
    return hashlib.md5(sid.encode("utf-8")).hexdigest()[:6]


def namespace_quarto_crossrefs(*, text: str, section_id: str) -> str:
    """Namespace tbl/fig/eq ids inside a section to avoid collisions.

    - Rewrites id definitions like `{#tbl-params}` or `{#fig-arch ...}`.
    - Rewrites references like `@tbl-params`.

    The suffix is deterministic per section_id to keep output stable across runs.
    This is a safety net. The primary mitigation is feeding a global asset list
    into the LLM prompt so it reuses existing assets instead of regenerating.
    """

    suffix = _stable_suffix(section_id)
    sfx = f"-{suffix}"

    if not (text or "").strip():
        return ""

    # Avoid double-suffixing (idempotent) by only rewriting ids not already suffixed.
    def _needs_suffix(asset_id: str) -> bool:
        return not asset_id.endswith(sfx)

    # Rewrite definitions: `{#tbl-...` / `{#fig-...` / `{#eq-...`.
    def _def_repl(m: re.Match[str]) -> str:
        asset_id = m.group("id")
        if not _needs_suffix(asset_id):
            return m.group(0)
        # keep `{#` prefix as-is (including spaces after `{`)
        prefix = m.group(0).split("#", 1)[0] + "#"
        return f"{prefix}{asset_id}{sfx}"

    out = _DEF_ID_RE.sub(_def_repl, str(text))

    # Rewrite references: `@tbl-...` etc.
    # We intentionally do not use a word boundary on the left because pandoc crossrefs
    # commonly appear as `(@tbl-x)` and `[@tbl-x]`.
    ref_re = re.compile(r"@(?P<id>(?:tbl|fig|eq)-[A-Za-z0-9][\w-]*)")

    def _ref_repl(m: re.Match[str]) -> str:
        asset_id = m.group("id")
        if not _needs_suffix(asset_id):
            return m.group(0)
        return f"@{asset_id}{sfx}"

    return ref_re.sub(_ref_repl, out)


def extract_quarto_assets(*, text: str, section_id: str) -> List[GeneratedAsset]:
    """Extract Quarto asset ids (tbl/fig/eq) from a section.

    Caption extraction is best-effort:
    - Tables: look for caption lines like `: ... {#tbl-...}`
    - Figures: look for image lines like `![caption](...){#fig-... ...}`
    - Equations: caption is left empty; we track only ids.
    """

    t = str(text or "")
    if not t.strip():
        return []

    assets: List[GeneratedAsset] = []
    seen: set[Tuple[str, str]] = set()  # (type, id)

    # Tables: caption line immediately after table in Quarto markdown.
    for m in re.finditer(
        r"^:\s*(?P<cap>.+?)\s*\{\s*#(?P<id>tbl-[A-Za-z0-9][\w-]*)[^}]*\}\s*$", t, re.M
    ):
        aid = m.group("id")
        key = ("table", aid)
        if key in seen:
            continue
        seen.add(key)
        assets.append(
            GeneratedAsset(
                id=aid,
                type="table",
                caption=m.group("cap").strip(),
                section_id=section_id,
            )
        )

    # Figures: image line with label attached.
    for m in re.finditer(
        r"^!\[(?P<cap>.*?)\]\([^)]*\)\s*\{[^}]*#(?P<id>fig-[A-Za-z0-9][\w-]*)[^}]*\}\s*$",
        t,
        re.M,
    ):
        aid = m.group("id")
        key = ("figure", aid)
        if key in seen:
            continue
        seen.add(key)
        assets.append(
            GeneratedAsset(
                id=aid,
                type="figure",
                caption=(m.group("cap") or "").strip(),
                section_id=section_id,
            )
        )

    # Equations: label on same line as closing $$.
    for m in re.finditer(
        r"\$\$\s*\{\s*#(?P<id>eq-[A-Za-z0-9][\w-]*)[^}]*\}\s*$", t, re.M
    ):
        aid = m.group("id")
        key = ("equation", aid)
        if key in seen:
            continue
        seen.add(key)
        assets.append(
            GeneratedAsset(id=aid, type="equation", caption="", section_id=section_id)
        )

    return assets


def merge_assets(
    existing: Iterable[GeneratedAsset], new: Iterable[GeneratedAsset]
) -> List[GeneratedAsset]:
    """Merge assets with stable de-duplication (type+id)."""

    out: List[GeneratedAsset] = []
    seen: set[Tuple[str, str]] = set()
    for a in list(existing or []) + list(new or []):
        if a is None:
            continue
        key = (str(a.type), str(a.id))
        if key in seen:
            continue
        seen.add(key)
        out.append(a)
    return out


def format_assets_for_prompt(
    assets: Iterable[GeneratedAsset], *, max_items: int = 30
) -> str:
    """Format assets as compact prompt text for LLM context."""

    items = list(assets or [])
    if not items:
        return "(none)"

    # Keep a deterministic order: type -> section_id -> id.
    items.sort(key=lambda a: (str(a.type), str(a.section_id), str(a.id)))
    items = items[: max(0, int(max_items or 0))]

    lines: List[str] = []
    for a in items:
        t = str(a.type)
        ref = "@" + str(a.id)
        sec = str(a.section_id or "")
        cap = str(a.caption or "").strip()
        if cap:
            lines.append(f"- {t}: {ref} ({sec}) — {cap}")
        else:
            lines.append(f"- {t}: {ref} ({sec})")
    return "\n".join(lines)


# ===================== 跨章节引用解析 =====================

# 命名空间后缀格式：6 位十六进制，或特殊值 "root"
_NAMESPACE_SUFFIX_RE = re.compile(r"-([0-9a-f]{6}|root)$")


def strip_namespace_suffix(asset_id: str) -> str:
    """Strip the namespace suffix from an asset id.

    Examples:
        tbl-hqc-params-895a07  ->  tbl-hqc-params
        fig-arch-root          ->  fig-arch
        eq-main                ->  eq-main  (no suffix)
    """
    return _NAMESPACE_SUFFIX_RE.sub("", asset_id)


def resolve_crossref_ids(
    markdown: str,
    *,
    issues_log: List[Dict[str, Any]] | None = None,
) -> str:
    """Resolve cross-section references by mapping base ids to their full namespaced ids.

    This is a post-processing step before rendering. It fixes references that were
    incorrectly namespaced to a different section than where the asset was defined.

    Algorithm:
    1. Collect all asset id definitions from the markdown.
    2. Build a base_id -> [full_id, ...] mapping (preserving document order).
    3. For each reference:
       - If it matches an existing definition, keep it.
       - If not, try to find a matching base_id and rewrite to the first full_id.
       - If multiple definitions exist for the same base_id, log a warning but use first.
    """
    if not (markdown or "").strip():
        return markdown

    # Step 1: Collect all definitions (in document order)
    definitions: List[str] = []
    definitions_set: set[str] = set()
    for m in _DEF_ID_RE.finditer(markdown):
        aid = m.group("id")
        if aid not in definitions_set:
            definitions.append(aid)
            definitions_set.add(aid)

    if not definitions:
        return markdown

    # Step 2: Build base_id -> [full_ids] mapping (preserving order)
    base_to_full: Dict[str, List[str]] = defaultdict(list)
    for full_id in definitions:
        base_id = strip_namespace_suffix(full_id)
        base_to_full[base_id].append(full_id)

    # Step 3: Rewrite references
    ref_re = re.compile(r"@(?P<id>(?:tbl|fig|eq)-[A-Za-z0-9][\w-]*)")

    def _resolve_ref(m: re.Match[str]) -> str:
        ref_id = m.group("id")

        # Case 1: Reference matches an existing definition exactly
        if ref_id in definitions_set:
            return m.group(0)

        # Case 2: Try to find by stripping suffix and looking up base
        base_id = strip_namespace_suffix(ref_id)

        # Check if the base_id (which may equal ref_id if no suffix) has definitions
        if base_id in base_to_full:
            candidates = base_to_full[base_id]
            if len(candidates) == 1:
                # Unique match - rewrite to the correct full id
                return f"@{candidates[0]}"
            else:
                # Multiple definitions - pick first (document order) and warn
                if issues_log is not None:
                    issues_log.append(
                        {
                            "type": "crossref_ambiguous",
                            "severity": "warning",
                            "message": (
                                f"Reference @{ref_id} matched multiple definitions for "
                                f"base id '{base_id}': {candidates}. Using first: {candidates[0]}"
                            ),
                            "ref_id": ref_id,
                            "candidates": candidates,
                            "resolved_to": candidates[0],
                        }
                    )
                return f"@{candidates[0]}"

        # Case 3: No definition found at all
        if issues_log is not None:
            issues_log.append(
                {
                    "type": "crossref_undefined",
                    "severity": "warning",
                    "message": f"Reference @{ref_id} has no matching definition",
                    "ref_id": ref_id,
                }
            )
        return m.group(0)

    return ref_re.sub(_resolve_ref, markdown)
