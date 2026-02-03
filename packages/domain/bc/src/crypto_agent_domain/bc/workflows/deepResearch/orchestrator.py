from langgraph.graph import END

from crypto_agent_domain.bc.workflows.deepResearch.state import ResearchState


def orchestrator(state: ResearchState) -> ResearchState:
    """
    Orchestrator：集中处理路由逻辑。

    依据当前 state.phase / decision / reflection_focus
    决定下一阶段，并写入 state.route_target。
    """
    max_iterations = getattr(state, "max_iterations", None)
    if not isinstance(max_iterations, int) or max_iterations < 0:
        max_iterations = 2
    iteration = getattr(state, "iteration", 0)
    if not isinstance(iteration, int):
        iteration = 0

    if getattr(state, "is_converged", False) and getattr(state, "final_assessment_text", None):
        state.route_target = END
        return state

    if not getattr(state, "problem_definition", None):
        state.route_target = "problem_definition"
        return state

    if not getattr(state, "hypotheses", None):
        state.route_target = "hypothesis"
        return state

    if state.phase in (None, "problem_definition"):
        state.route_target = "hypothesis"
        return state

    if state.phase == "hypothesis":
        state.route_target = "exploration"
        return state

    if state.phase == "exploration":
        state.route_target = "adversary"
        return state

    if state.phase == "adversarial":
        state.route_target = "verifier"
        return state

    if state.phase == "verification":
        state.route_target = "reflection"
        return state

    if state.phase == "reflection":
        if iteration >= max_iterations:
            state.notes.append("[graph] max_iterations_reached")
            # 当达到最大迭代次数时，将决策设为 STOP 并标记为已收敛
            # 覆盖此前的 reflection_reason 与 reflection_focus，明确说明达到最大迭代
            state.decision = "STOP"
            state.is_converged = True
            state.reflection_reason = "已达到最大迭代次数"
            state.reflection_focus = None
            state.route_target = "finalizer"
            return state
        if state.decision == "STOP":
            state.route_target = "finalizer"
            return state
        if state.decision == "CONTINUE" and state.reflection_focus == "HYPOTHESIS":
            # If the last verdict is FAIL, we want to regenerate the hypothesis in-place,
            # reusing the same hypothesis id and slot (see researcher.run_hypothesis).
            if str(getattr(state, "verification_verdict", "")).upper() == "FAIL" and getattr(
                state, "current_hypothesis_id", None
            ):
                try:
                    hid = str(state.current_hypothesis_id)
                    idx = next(
                        (i for i, h in enumerate(state.hypotheses or []) if h.get("id") == hid),
                        None,
                    )
                    if isinstance(idx, int):
                        state.current_hypothesis_index = idx
                except Exception:
                    # fall back to default reset behavior below
                    state.current_hypothesis_index = 0
            else:
                state.current_hypothesis_id = None
                state.current_hypothesis_index = 0
            state.route_target = "hypothesis"
            return state
        if state.decision == "CONTINUE" and state.reflection_focus == "EVIDENCE":
            if state.hypotheses:
                idx = getattr(state, "current_hypothesis_index", 0) or 0
                idx = (idx + 1) % len(state.hypotheses)
                state.current_hypothesis_index = idx
                state.current_hypothesis_id = state.hypotheses[idx]["id"]
            state.route_target = "exploration"
            return state
        state.route_target = "finalizer"
        return state

    if state.phase == "synthesis":
        state.route_target = END
        return state

    state.route_target = "finalizer"
    return state


def orchestrator_router(state: ResearchState) -> str:
    return getattr(state, "route_target", "finalizer")
