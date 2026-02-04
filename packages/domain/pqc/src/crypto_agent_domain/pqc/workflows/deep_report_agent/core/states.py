from __future__ import annotations

from datetime import datetime
from typing import Annotated, Any, Dict, List, Literal, Optional

from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages
from pydantic import AliasChoices, BaseModel, Field, RootModel

DetailLevel = Literal["brief", "normal", "detailed", "exhaustive"]


class Requirements(BaseModel):
    title: str = ""
    audience: str = ""
    language: str = "zh"
    detail_level: DetailLevel = "normal"
    constraints: List[str] = Field(default_factory=list)
    user_input: str = ""


class OutlineNode(BaseModel):
    section_id: str
    title: str = Field(validation_alias=AliasChoices("title", "report_title"))
    summary: str = ""
    level: int = 1
    detail_level: DetailLevel = "normal"
    # Citeable summary from historical chat/messages (created in init_config).
    # Each id must correspond to an existing SourceItem.source_id in ReportState.sources.
    important_context_source_ids: List[str] = Field(default_factory=list)
    children: List[OutlineNode] = Field(default_factory=list)


class OutlineTree(RootModel[List[OutlineNode]]):
    pass


class SourceItem(BaseModel):
    source_id: str
    title: str
    url: str
    snippet: str = ""
    raw_content: Optional[str] = None
    retrieved_at: datetime = Field(default_factory=datetime.utcnow)
    published_at: Optional[datetime] = None
    score: float = 0.0


class ImportantContextItem(BaseModel):
    """Important conclusions/data extracted from historical messages.

    These items are made citeable by mirroring into `ReportState.sources` as `SourceItem`s.
    """

    source_id: str
    title: str = ""
    # e.g. "conclusion", "table", "figure", "data", "assumption", "definition"
    kind: str = "conclusion"
    bullets: List[str] = Field(default_factory=list)
    # Optional: raw excerpt (may include short markdown table / quoted text)
    raw: str = ""


class GeneratedAsset(BaseModel):
    """A globally-tracked Quarto crossref asset.

    Used to reduce duplicate generation of tables/figures/equations across sections
    and to resolve id collisions deterministically.
    """

    id: str
    type: Literal["table", "figure", "equation"]
    caption: str = ""
    section_id: str = ""


class Counters(BaseModel):
    outline_revision_rounds: int = 0
    copyedit_rounds: int = 0
    section_revision_rounds: Dict[str, int] = Field(default_factory=dict)
    total_tool_calls: int = 0

    research_queries_by_section: Dict[str, int] = Field(default_factory=dict)
    factcheck_queries_by_section: Dict[str, int] = Field(default_factory=dict)


class ReportState(BaseModel):
    # CompiledSubAgent 要求必须包含 messages 字段用于返回结果给主代理
    messages: Annotated[List[AnyMessage], add_messages] = Field(default_factory=list)

    config: Dict[str, Any] = Field(default_factory=dict)

    # Stable run identifier used for output directory naming.
    # Set in init_config; used by render + draft_outline messaging.
    run_id: str = ""

    # lifecycle / routing
    phase: Literal["align", "research", "write", "copyedit", "done"] = "align"
    # Deprecated (interactive alignment used to rely on these)
    user_confirmed_outline: bool = False
    outline_feedback: str = ""

    # runtime artifacts (serialized in state)
    copyedit_new_issues: int = 0

    # Observability flags to avoid duplicate lifecycle messages.
    copyedit_started: bool = False
    copyedit_finished: bool = False

    # deliverables for UI/user interaction
    outline_markdown: str = ""
    # Whole-report markdown (Pandoc-flavored) used as the primary representation.
    report_markdown: str = ""
    # Per-section markdown. Key is section_id.
    section_markdown: Dict[str, str] = Field(default_factory=dict)
    final_docx_path: str = ""

    requirements: Requirements = Field(default_factory=Requirements)
    outline_tree: List[OutlineNode] = Field(default_factory=list)

    # deterministic section order (flattened from outline)
    section_order: List[str] = Field(default_factory=list)

    sources: List[SourceItem] = Field(default_factory=list)
    citations_by_section: Dict[str, List[str]] = Field(default_factory=dict)

    terminology_table: Dict[str, str] = Field(default_factory=dict)
    claims_index: Dict[str, List[str]] = Field(default_factory=dict)

    issues_log: List[Dict[str, Any]] = Field(default_factory=list)

    # compact memory to control context growth
    global_summary: str = ""
    section_summaries: Dict[str, str] = Field(default_factory=dict)

    # Important context summarized from historical messages (citeable).
    important_context: List[ImportantContextItem] = Field(default_factory=list)

    # raw draft text (with citation markers) for each section
    section_drafts: Dict[str, str] = Field(default_factory=dict)

    # globally tracked tables/figures/equations to help the model avoid duplicates
    generated_assets: List[GeneratedAsset] = Field(default_factory=list)

    counters: Counters = Field(default_factory=Counters)


OutlineNode.model_rebuild()
OutlineTree.model_rebuild()
ImportantContextItem.model_rebuild()
