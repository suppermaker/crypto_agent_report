from __future__ import annotations

from langgraph.graph import END
from typing import Callable

from crypto_agent_domain.bc.workflows.deepResearch.agents.adversary import run_adversary
from crypto_agent_domain.bc.workflows.deepResearch.agents.finalizer import (
    render_hypotheses_and_conclusions,
    run_finalizer,
)
from crypto_agent_domain.bc.workflows.deepResearch.agents.reflection import run_reflection
from crypto_agent_domain.bc.workflows.deepResearch.agents.researcher import (
    run_exploration,
    run_hypothesis,
    run_problem_definition,
)
from crypto_agent_domain.bc.workflows.deepResearch.agents.verifier import run_verification
from crypto_agent_domain.bc.workflows.deepResearch.orchestrator import orchestrator
from crypto_agent_domain.bc.workflows.deepResearch.state import ResearchState


def _problem_definition_node(state: ResearchState) -> ResearchState:
    state = run_problem_definition(state)
    state.phase = "problem_definition"
    return state


def _hypothesis_node(state: ResearchState) -> ResearchState:
    state = run_hypothesis(state)
    if state.hypotheses and not state.current_hypothesis_id:
        state.current_hypothesis_index = 0
        state.current_hypothesis_id = state.hypotheses[0]["id"]
    return state


def _for_each_hypothesis(state: ResearchState, node_fn) -> ResearchState:
    if not state.hypotheses:
        return state

    last_processed_idx = None
    last_processed_id = None
    for idx, hypothesis in enumerate(state.hypotheses):
        hid = hypothesis.get("id")
        try:
            status = (
                state.hypothesis_status.get(hid)
                if getattr(state, "hypothesis_status", None)
                else None
            )
        except Exception:
            status = None
        if status == "verified":
            continue

        state.current_hypothesis_index = idx
        state.current_hypothesis_id = hid
        last_processed_idx = idx
        last_processed_id = hid
        state = node_fn(state)

    if last_processed_idx is not None:
        state.current_hypothesis_index = last_processed_idx
        state.current_hypothesis_id = last_processed_id
    else:
        if state.hypotheses:
            state.current_hypothesis_index = len(state.hypotheses) - 1
            state.current_hypothesis_id = state.hypotheses[-1].get("id")
    return state


def _exploration_node(state: ResearchState) -> ResearchState:
    if not state.current_hypothesis_id and state.hypotheses:
        idx = getattr(state, "current_hypothesis_index", 0) or 0
        idx = max(0, min(idx, len(state.hypotheses) - 1))
        state.current_hypothesis_index = idx
        state.current_hypothesis_id = state.hypotheses[idx]["id"]
    return _for_each_hypothesis(state, run_exploration)


def _adversary_node(state: ResearchState) -> ResearchState:
    return _for_each_hypothesis(state, run_adversary)


def _verifier_node(state: ResearchState) -> ResearchState:
    return _for_each_hypothesis(state, run_verification)


def _reflection_node(state: ResearchState) -> ResearchState:
    iteration = getattr(state, "iteration", 0)
    if not isinstance(iteration, int):
        iteration = 0
    state.iteration = iteration + 1
    state = run_reflection(state)
    return state


def _finalizer_node(state: ResearchState) -> ResearchState:
    state = run_finalizer(state)
    return state


def run_research_state(
    task: str,
    max_iterations: int = 2,
    *,
    before_finalizer: Callable[[], None] | None = None,
) -> ResearchState:
    state = ResearchState(task=task)
    state.max_iterations = max_iterations

    ended_thinking = False

    def _maybe_before_finalizer() -> None:
        nonlocal ended_thinking
        if ended_thinking:
            return
        ended_thinking = True
        try:
            if before_finalizer:
                before_finalizer()
        except Exception:
            pass

    while True:
        state = orchestrator(state)
        target = getattr(state, "route_target", "finalizer")

        if target == END:
            break

        if target == "problem_definition":
            state = _problem_definition_node(state)
            continue
        if target == "hypothesis":
            state = _hypothesis_node(state)
            continue
        if target == "exploration":
            state = _exploration_node(state)
            continue
        if target == "adversary":
            state = _adversary_node(state)
            continue
        if target == "verifier":
            state = _verifier_node(state)
            continue
        if target == "reflection":
            state = _reflection_node(state)
            continue

        # finalizer (default/fallback)
        _maybe_before_finalizer()
        state = _finalizer_node(state)
        break

    return state


def render_research_report(state: ResearchState) -> str:
    text = (state.final_assessment_text or "").strip()
    if not text:
        return "======== 研究结论 ========\n研究结论尚未生成。"
    # 若 finalizer 已经包含标题，则直接返回，避免重复标题
    if "======== 研究结论 ========" in text:
        return text
    return "======== 研究结论 ========\n" + text


def run_research(task: str, max_iterations: int = 2) -> ResearchState:
    state = run_research_state(task, max_iterations=max_iterations)

    if getattr(state, "decision", None) == "STOP" or getattr(state, "is_converged", False):
        print("\n======== 下一步 ========")
        if getattr(state, "decision", None):
            print(f"决策：{state.decision}")
        if getattr(state, "reflection_reason", None):
            print(f"原因：{state.reflection_reason}")
        print("")

    print(render_research_report(state))
    return state


def run_research_cli(max_iterations: int = 2) -> None:
    task = input("请输入研究问题: ").strip()
    if not task:
        print("研究问题为空，已退出。")
        return
    run_research(task, max_iterations=max_iterations)


if __name__ == "__main__":
    run_research_cli()
