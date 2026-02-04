from __future__ import annotations

from datetime import datetime

from typing import Dict, List, cast

from langchain_core.messages import HumanMessage
from pydantic import BaseModel, Field, TypeAdapter
from ...core.config import DEFAULT_CONFIG
from ...core.models import default_model
from ...core.prompts import OUTLINE_PROMPT
from ...core.states import (
    DetailLevel,
    ImportantContextItem,
    OutlineNode,
    OutlineTree,
    ReportState,
    SourceItem,
)
from .outline import render_outline_markdown
from .requirements_parse import (
    parse_requirements_from_user_input,
)
from ...utils.markdown_sections import flatten_outline_ids
from ...utils.structured_output import invoke_structured

from ...utils.ui_events import emit_status
from ...utils.source_ids import make_source_id


def _extract_user_input_from_messages(state: ReportState) -> str:
    """Extract the last HumanMessage content from state.messages."""
    for msg in reversed(state.messages):
        if isinstance(msg, HumanMessage):
            return str(msg.content or "")
    return ""


def _extract_history_text_for_important_context(state: ReportState) -> str:
    """Best-effort: extract all historical message text for summarization.

    We keep this robust (no dependency on specific message subclasses beyond `.content`).
    """

    blocks: List[str] = []
    for i, msg in enumerate(list(state.messages or [])):
        try:
            role = type(msg).__name__
            content = str(getattr(msg, "content", "") or "").strip()
        except Exception:
            continue

        if not content:
            continue

        # Skip routine lifecycle/status messages to avoid polluting the memory.
        if (
            content.startswith("✍️")
            or content.startswith("🔎")
            or content.startswith("✅")
        ):
            continue

        # Avoid extremely short/noisy turns.
        if len(content) < 16:
            continue

        blocks.append(f"[{i}:{role}]\n{content}")

    return "\n\n---\n\n".join(blocks).strip()


class _ImportantContextOut(BaseModel):
    items: List[ImportantContextItem] = Field(default_factory=list)


def _summarize_important_context_from_messages(
    state: ReportState,
) -> List[ImportantContextItem]:
    """Use LLM to summarize historical messages into citeable important context."""

    history = _extract_history_text_for_important_context(state)
    if not history:
        return []

    # Safety: cap input size (keep most recent part, which usually contains the latest conclusions/data).
    cfg = {**DEFAULT_CONFIG.__dict__, **(state.config or {})}
    max_chars = int(cfg.get("important_context_max_chars", 80000))
    if max_chars > 0 and len(history) > max_chars:
        history = (
            "... (history truncated; keeping the most recent content)\n\n"
            + history[-max_chars:]
        )

    prompt = (
        "You are summarizing historical chat/messages for a report-writing system.\n"
        "Extract IMPORTANT conclusions and data points that must be reused in the new report.\n"
        "Focus especially on any tables/figures, quantitative results, parameter values, comparisons, and key claims.\n\n"
        "Output STRICT JSON only (RFC 8259). No markdown, no code fences.\n"
        "Schema:\n"
        "{\n"
        '  "items": [\n'
        "    {\n"
        '      "source_id": "mem_...",\n'
        '      "title": "short title",\n'
        '      "kind": "conclusion|table|figure|data|assumption|definition",\n'
        '      "bullets": ["..."],\n'
        '      "raw": "optional: short excerpt or a small markdown table"\n'
        "    }\n"
        "  ]\n"
        "}\n\n"
        "Rules:\n"
        "- Include the key numbers with units and conditions/assumptions.\n"
        "- For tables/figures: include what it represents, axes/columns meaning, and the most important values/trends.\n"
        "- Keep bullets concise and directly reusable in writing.\n"
        "- Create at most 24 items. Prefer quality over quantity.\n"
        "- source_id MUST start with 'mem_' and be unique per item.\n\n"
        "Historical messages:\n" + history
    )

    out = invoke_structured(default_model, schema=_ImportantContextOut, prompt=prompt)
    items: List[ImportantContextItem] = []
    seen: set[str] = set()
    for it in list(out.items or []):
        sid = str(getattr(it, "source_id", "") or "").strip()
        if not sid or not sid.startswith("mem_"):
            sid = make_source_id(prefix="mem_")
        if sid in seen:
            sid = make_source_id(prefix="mem_")
        seen.add(sid)
        it.source_id = sid
        items.append(it)
    return items


def _sync_important_context_to_sources(state: ReportState) -> None:
    """Mirror important_context items into state.sources so they are citeable."""

    if not state.important_context:
        return

    existing_by_id: Dict[str, SourceItem] = {
        s.source_id: s for s in list(state.sources or [])
    }

    for it in list(state.important_context or []):
        sid = str(getattr(it, "source_id", "") or "").strip()
        if not sid:
            continue

        title = str(getattr(it, "title", "") or "").strip() or sid
        bullets = list(getattr(it, "bullets", []) or [])
        bullets_txt = "\n".join(
            f"- {str(b).strip()}" for b in bullets if str(b).strip()
        ).strip()
        raw = str(getattr(it, "raw", "") or "").strip()
        kind = str(getattr(it, "kind", "") or "").strip() or "conclusion"

        content_parts: List[str] = []
        content_parts.append(f"Kind: {kind}")
        if bullets_txt:
            content_parts.append("Key points:\n" + bullets_txt)
        if raw:
            content_parts.append("Raw excerpt:\n" + raw)
        raw_content = "\n\n".join(content_parts).strip()

        src = SourceItem(
            source_id=sid,
            title=title,
            url=f"memory://important_context/{sid}",
            snippet=bullets_txt,
            raw_content=raw_content,
            score=1.0,
        )
        existing_by_id[sid] = src

    # Preserve stable ordering: keep non-memory sources (if any) and then memory sources.
    memory_ids = {
        str(x.source_id)
        for x in existing_by_id.values()
        if str(x.url).startswith("memory://")
    }
    non_memory = [
        s
        for s in list(state.sources or [])
        if str(getattr(s, "url", "") or "").strip()
        and not str(getattr(s, "url", "")).startswith("memory://")
    ]
    memory = [existing_by_id[sid] for sid in sorted(memory_ids)]
    state.sources = non_memory + memory


def init_config(state: ReportState) -> ReportState:
    print("starting report......")
    # Avoid printing full historical messages in production runs.

    if not state.config:
        state.config = DEFAULT_CONFIG.__dict__.copy()

    if not str(getattr(state, "run_id", "") or "").strip():
        state.run_id = datetime.now().strftime("%Y%m%d_%H%M%S")

    # Priority: messages > user_input > title
    # If messages is provided, extract input from the last HumanMessage.
    # Otherwise, fall back to user_input or title.
    msg_input = _extract_user_input_from_messages(state)
    if msg_input:
        state.requirements.user_input = msg_input
    elif not state.requirements.user_input:
        state.requirements.user_input = (state.requirements.title or "").strip()

    # Best-effort parse. If parsing fails, we still proceed with defaults.
    state = parse_requirements_from_user_input(state)

    if not state.requirements.title.strip():
        # Fallback: treat raw input as the report title.
        state.requirements.title = (
            state.requirements.user_input or ""
        ).strip() or "Untitled Report"

    if not state.requirements.audience.strip():
        state.requirements.audience = "general"

    if not state.requirements.language.strip():
        state.requirements.language = "zh"

    if not str(getattr(state.requirements, "detail_level", "") or "").strip():
        state.requirements.detail_level = "normal"

    # Summarize historical messages into citeable important context.
    # This is used later in outline planning and injected into relevant sections during writing.
    try:
        state.important_context = _summarize_important_context_from_messages(state)
        _sync_important_context_to_sources(state)
    except Exception as e:
        state.issues_log.append(
            {
                "type": "important_context_summarize_failed",
                "error": str(e),
            }
        )

    return state


def draft_outline(state: ReportState) -> ReportState:
    req = state.requirements
    important_ctx_block = ""
    if state.important_context:
        # Keep prompt compact.
        lines: List[str] = []
        for it in list(state.important_context)[:24]:
            sid = str(getattr(it, "source_id", "") or "").strip()
            title = str(getattr(it, "title", "") or "").strip()
            kind = str(getattr(it, "kind", "") or "").strip()
            bullets = [
                str(b).strip()
                for b in list(getattr(it, "bullets", []) or [])
                if str(b).strip()
            ]
            bullet_preview = "; ".join(bullets[:3])
            if len(bullet_preview) > 240:
                bullet_preview = bullet_preview[:240].rstrip() + "..."
            meta = " / ".join([x for x in [kind, title] if x])
            lines.append(
                f"- {sid}: {meta}{(': ' + bullet_preview) if bullet_preview else ''}"
            )
        if lines:
            important_ctx_block = (
                "Important context (citeable; use ids in important_context_source_ids):\n"
                + "\n".join(lines)
                + "\n"
            )

    prompt = (
        OUTLINE_PROMPT
        + "\n\n"
        + f"User Original Input: {req.user_input}\n"
        + f"Title: {req.title}\n"
        + f"Audience: {req.audience}\n"
        + f"Language: {req.language}\n"
        + f"Default detail level (report): {req.detail_level}\n"
        + (important_ctx_block + "\n" if important_ctx_block else "")
        + (
            "Constraints:\n- " + "\n- ".join(req.constraints) + "\n"
            if req.constraints
            else ""
        )
    )

    out = invoke_structured(default_model, schema=OutlineTree, prompt=prompt)
    adapter = TypeAdapter(List[OutlineNode])
    tree = adapter.validate_python(out.root)

    max_depth = 2

    def _collect_descendants(nodes: List[OutlineNode]) -> List[OutlineNode]:
        out: List[OutlineNode] = []
        queue: List[OutlineNode] = list(nodes or [])
        while queue:
            n = queue.pop(0)
            out.append(n)
            if n.children:
                queue.extend(list(n.children))
        return out

    # Enforce max outline depth (<= 2) and normalize outline `level` by tree depth.
    # Downstream stages should rely on this rather than trusting LLM-provided `level`.
    def _enforce_depth(nodes: List[OutlineNode], *, depth: int) -> None:
        for n in nodes:
            orig = int(getattr(n, "level", 1) or 1)
            n.level = max(1, min(max_depth, int(depth)))

            if orig != n.level:
                state.issues_log.append(
                    {
                        "type": "outline_level_normalized",
                        "section_id": n.section_id,
                        "title": n.title,
                        "depth": depth,
                        "from_level": orig,
                        "to_level": n.level,
                    }
                )

            if depth >= max_depth:
                if n.children:
                    removed = _collect_descendants(list(n.children))
                    n.children = []

                    if removed:
                        state.issues_log.append(
                            {
                                "type": "outline_depth_pruned",
                                "section_id": n.section_id,
                                "title": n.title,
                                "depth": depth,
                                "max_depth": max_depth,
                                "removed_count": len(removed),
                                "removed_titles": [
                                    str(getattr(x, "title", "") or "").strip()
                                    for x in removed
                                    if str(getattr(x, "title", "") or "").strip()
                                ][:16],
                            }
                        )

                        label = (
                            "涵盖子主题"
                            if str(req.language or "").strip().lower().startswith("zh")
                            else "Subtopics"
                        )
                        topics = [
                            str(getattr(x, "title", "") or "").strip()
                            for x in removed
                            if str(getattr(x, "title", "") or "").strip()
                        ]
                        topics = topics[:8]
                        if topics:
                            suffix = f"{label}: " + "; ".join(topics)
                            if n.summary.strip():
                                n.summary = (n.summary.strip() + " " + suffix).strip()
                            else:
                                n.summary = suffix.strip()
                continue

            if n.children:
                _enforce_depth(n.children, depth=depth + 1)

    _enforce_depth(tree, depth=1)

    # Best-effort normalization: ensure each node has a valid per-section detail_level.
    allowed_levels = {"brief", "normal", "detailed", "exhaustive"}

    def _normalize_detail_levels(
        nodes: List[OutlineNode], *, parent_level: DetailLevel
    ) -> None:
        for n in nodes:
            raw = str(getattr(n, "detail_level", "") or "").strip().lower()
            lvl: DetailLevel
            if raw in allowed_levels:
                lvl = cast(DetailLevel, raw)
            else:
                # Prefer inheriting from parent; for root use requirements default.
                lvl = parent_level

            n.detail_level = lvl

            # Simple heuristics: keep "abstract/summary/conclusion" from being overly deep.
            t = str(getattr(n, "title", "") or "").strip().lower()
            if any(k in t for k in ["abstract", "summary", "conclusion", "executive"]):
                if n.detail_level in ("detailed", "exhaustive"):
                    n.detail_level = cast(DetailLevel, "normal")

            if n.children:
                _normalize_detail_levels(n.children, parent_level=n.detail_level)

    root_default: DetailLevel = cast(
        DetailLevel, str(req.detail_level or "normal").strip().lower() or "normal"
    )
    if root_default not in allowed_levels:
        root_default = cast(DetailLevel, "normal")
    _normalize_detail_levels(tree, parent_level=root_default)

    state.outline_tree = tree
    state.section_order = flatten_outline_ids(state.outline_tree)
    state.outline_markdown = render_outline_markdown(state.outline_tree)
    state.phase = "align"

    # Make the outline milestone visible to the UI in real-time.
    outline_preview = str(state.outline_markdown or "").strip()
    if outline_preview:
        # Keep UI output compact; avoid dumping the whole outline when it's large.
        max_lines = 60
        lines = outline_preview.splitlines()
        if len(lines) > max_lines:
            outline_preview = (
                "\n".join(lines[:max_lines]).rstrip() + "\n…（大纲较长，已截断）"
            )
        max_chars = 3000
        if len(outline_preview) > max_chars:
            outline_preview = outline_preview[:max_chars].rstrip() + "\n…（已截断）"
        emit_status(
            "🧭 [大纲] 已生成（预览）\n"
            + outline_preview
            + "\n\n接下来将进入检索与写作阶段…"
        )
    else:
        emit_status("🧭 [大纲] 已生成\n接下来将进入检索与写作阶段…")
    return state
