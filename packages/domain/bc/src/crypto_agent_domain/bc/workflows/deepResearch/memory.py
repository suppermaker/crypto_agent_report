from typing import TypedDict, List, Literal, Optional, Dict

ResearchPhase = Literal[
    "hypothesis",
    "exploration",
    "adversarial",
    "verification",
    "synthesis",
    "reflection",
    "end",
]

VerificationVerdict = Literal[
    "PASS",
    "FAIL",
    "UNCERTAIN",
]


class HypothesisRecord(TypedDict):
    """
    单条研究假设
    """
    id: str
    content: str
    status: Literal["active", "rejected", "verified"]


class EvidenceRecord(TypedDict):
    """
    Exploration 阶段收集的信息 / 证据
    """
    content: str
    source: Optional[str]
    url: Optional[str]
    year: Optional[int]
    kind: Optional[Literal["paper", "report", "case", "benchmark", "spec", "other"]]
    verified: Optional[bool]


# Backwards-compat: some deployments may have an older `memory.py` without CritiqueRecord,
# but agents import it at module import time. Ensure it always exists.
if "CritiqueRecord" not in globals():
    class CritiqueRecord(TypedDict):
        """
        Adversarial 阶段对某一假设的反驳
        """

        hypothesis_id: str
        content: str
        attack_type: Literal[
            "logical",
            "empirical",
            "assumption",
            "edge_case",
            "incompleteness",
        ]


class CritiqueRecord(TypedDict):
    """
    Adversarial 阶段对某一假设的反驳
    """
    hypothesis_id: str
    content: str
    attack_type: Literal[
        "logical",
        "empirical",
        "assumption",
        "edge_case",
        "incompleteness",
    ]


class VerificationRecord(TypedDict):
    """
    Verification 阶段对某一假设的裁决
    """
    hypothesis_id: str
    verdict: VerificationVerdict
    reasons: List[str]
    raw_output: Optional[str]



class ResearchState(TypedDict):
    """
    Deep Research 在 LangGraph 中流转的全局状态
    """

    # ---------- Global ----------
    task: str
    phase: ResearchPhase
    iteration: int
    problem_definition: Optional[str]
    problem_definition_frozen: Optional[bool]

    # ---------- Hypothesis ----------
    hypotheses: List[HypothesisRecord]

    # ---------- Exploration ----------
    # mapping: hypothesis_id -> list of EvidenceRecord
    evidence: Dict[str, List[EvidenceRecord]]

    # ---------- Adversarial ----------
    critiques: List[CritiqueRecord]

    # ---------- Verification ----------
    verifications: List[VerificationRecord]

    # ---------- Synthesis ----------
    conclusion: Optional[str]
    final_assessment_text: Optional[str]

    # ---------- Confidence ----------
    # 表示“研究收口后的可托付程度”，不是结论为真的概率。
    # 综合考虑证据覆盖与独立性、假设间冲突、对抗性反例的约束程度、
    # 以及是否因迭代或资源限制而提前停止等因素。
    confidence: Optional[float]

    # ---------- Reflection ----------
    decision: Optional[Literal["CONTINUE", "STOP"]]
    reflection_focus: Optional[Literal["HYPOTHESIS", "EVIDENCE"]]
    reflection_reason: Optional[str]



def init_research_state(task: str) -> ResearchState:
    """
    创建 LangGraph / Deep Research 的初始状态
    """
    return ResearchState(
        task=task,
        phase="hypothesis",
        iteration=0,
        problem_definition=None,
        problem_definition_frozen=False,
        hypotheses=[],
        evidence={},
        critiques=[],
        verifications=[],
        conclusion=None,
        final_assessment_text=None,
        decision=None,
        reflection_focus=None,
        reflection_reason=None,
    )
