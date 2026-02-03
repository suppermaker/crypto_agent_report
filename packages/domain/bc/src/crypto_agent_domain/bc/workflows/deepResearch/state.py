from dataclasses import dataclass, field
from typing import Dict, List, Optional

from .memory import (
    HypothesisRecord,
    EvidenceRecord,
    CritiqueRecord,
    VerificationRecord,
)


@dataclass
class ResearchState:
    """
    Deep Research 的核心运行态 State（Driver-Oriented）

    设计定位：
    - 面向流程驱动的“可判定状态”
    - 不承担 LangGraph 的 TypedDict State 职责
    - 不直接参与 prompt，只作为 agent 的 state-in / state-out
    """

    task: str

    # 当前研究阶段（由流程控制逻辑决定跳转）
    # hypothesis -> exploration -> adversarial -> verification -> synthesis -> end
    phase: str = "hypothesis"

    # 问题限定（Phase 0）
    problem_definition: Optional[str] = None
    problem_definition_frozen: bool = False


    # 全部假设（Artifact 列表）
    hypotheses: List[HypothesisRecord] = field(default_factory=list)

    # 当前被选中研究的假设（只存 id，避免对象不一致）
    current_hypothesis_id: Optional[str] = None

    # 当前假设索引（用于多假设轮询）
    current_hypothesis_index: int = 0

    # hypothesis_id -> status
    # proposed | exploring | challenged | verified | rejected
    hypothesis_status: Dict[str, str] = field(default_factory=dict)


    # hypothesis_id -> evidence list
    evidence: Dict[str, List[EvidenceRecord]] = field(default_factory=dict)

    # hypothesis_id -> 期望证据数量（用于“是否充分”的判定）
    expected_evidence: Dict[str, int] = field(default_factory=dict)

    # hypothesis_id -> 尚未覆盖的证据缺口（给 researcher / adversary 使用）
    evidence_gaps: Dict[str, List[str]] = field(default_factory=dict)


    # 所有反驳（显式绑定 hypothesis_id）
    critiques: List[CritiqueRecord] = field(default_factory=list)


    # 所有验证结果（允许多轮 / 多假设）
    verifications: List[VerificationRecord] = field(default_factory=list)

    # 当前假设的综合裁决（machine-readable）
    # PASS | FAIL | UNCERTAIN
    verification_verdict: Optional[str] = None

    # 尚未解决的关键问题（为空 ⇒ 可以终止）
    open_questions: List[str] = field(default_factory=list)

    # 流程控制逻辑可据此直接终止流程
    is_converged: bool = False

    # Reflection 决策
    decision: Optional[str] = None
    reflection_focus: Optional[str] = None
    reflection_reason: Optional[str] = None

    # 迭代计数（由 reflection/orchestrator 维护）
    iteration: int = 0
    # 最大迭代次数（由 orchestrator/外部配置设置，用于触发终止）
    max_iterations: Optional[int] = None

    # Orchestrator 路由目标（LangGraph 条件边读取）
    route_target: Optional[str] = None


    final_assessment: Optional[str] = None
    final_assessment_text: Optional[str] = None
    confidence: Optional[float] = None
    


    notes: List[str] = field(default_factory=list)
