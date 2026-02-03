"""
deep_research/agents/reflection.py

Reflection Agent (Stateful)
---------------------------
职责：
- 基于 verifier 结果与研究上下文判断是否继续研究
- 输出 decision 与 focus（HYPOTHESIS / EVIDENCE）
- 不生成新假设、不补充证据、不输出结论
"""

from __future__ import annotations

import json
import re
import sys
import time
from typing import Optional, List

from crypto_agent_domain.bc.workflows.deepResearch.prompts import REFLECTION_PROMPT
from crypto_agent_domain.bc.workflows.deepResearch.state import ResearchState
from langchain_core.messages import HumanMessage
from crypto_agent_infra.llm.completion.qwen import qwen3_max
from dotenv import load_dotenv

load_dotenv(override=True)




client = qwen3_max


def _build_safe_prompt(prompt: str) -> str:
    return (
        "请以中立、客观、学术化的方式完成任务，避免涉及敏感或高风险表述。"
        "仅基于公开、非敏感的信息进行反思决策，不涉及个人或组织的指控性内容。\n\n"
        + prompt
    )


def _safe_chat(prompt: str, stream_output: bool = True) -> str:
    def _is_transient_network_error(exc: Exception) -> bool:
        name = exc.__class__.__name__
        msg = str(exc).lower()
        if name in {"APIConnectionError", "RemoteProtocolError", "ReadError", "ConnectError"}:
            return True
        if "incomplete chunked read" in msg:
            return True
        if "peer closed connection" in msg:
            return True
        if "connection reset" in msg:
            return True
        return False

    def _non_streaming_client():
        try:
            if hasattr(client, "bind"):
                return client.bind(streaming=False)
        except Exception:
            pass
        return client

    def _request(text: str) -> str:
        msg = HumanMessage(content=text)
        if stream_output:
            chunks: List[str] = []
            for chunk in client._stream([msg]):
                try:
                    part = getattr(chunk.message, "content", "")
                except Exception:
                    part = ""
                if part:
                    sys.stdout.write(part)
                    sys.stdout.flush()
                    chunks.append(part)
            sys.stdout.write("\n")
            sys.stdout.flush()
            return "".join(chunks)
        resp = _non_streaming_client().invoke([msg])
        return getattr(resp, "content", str(resp))

    safe_prompt_used = False
    for attempt in range(3):
        try:
            return _request(prompt)
        except Exception as exc:
            message = str(exc)
            if "1301" in message and not safe_prompt_used:
                prompt = _build_safe_prompt(prompt)
                safe_prompt_used = True
                continue
            if _is_transient_network_error(exc) and attempt < 2:
                stream_output = False
                time.sleep(0.4 * (2**attempt))
                continue
            raise


def _parse_reflection_json(text: str) -> Optional[dict]:
    # 首先尝试 JSON 解析
    try:
        cleaned = text.strip()
        cleaned = re.sub(r"```\w*\n", "", cleaned)
        cleaned = re.sub(r"```", "", cleaned)
        cleaned = cleaned.strip()
        if not cleaned.startswith("{"):
            match = re.search(r"\{[\s\S]*\}", cleaned)
            if match:
                cleaned = match.group(0)
        data = json.loads(cleaned)
        if isinstance(data, dict):
            return data
    except Exception:
        pass

    # 回退解析：从自由文本中启发式提取 decision / focus / reason
    try:
        cleaned = text.strip()
        cleaned = re.sub(r"```\w*\n", "", cleaned)
        cleaned = re.sub(r"```", "", cleaned)
        cleaned = cleaned.strip()

        decision = None
        m = re.search(r"\b(STOP|CONTINUE)\b", cleaned, re.I)
        if m:
            decision = m.group(1).upper()
        else:
            if re.search(r"\b(停止|结束)\b", cleaned):
                decision = "STOP"
            elif re.search(r"\b(继续|继续研究)\b", cleaned):
                decision = "CONTINUE"

        focus = None
        mf = re.search(r"\b(HYPOTHESIS|EVIDENCE)\b", cleaned, re.I)
        if mf:
            focus = mf.group(1).upper()
        else:
            if re.search(r"假设", cleaned):
                focus = "HYPOTHESIS"
            elif re.search(r"证据|证据收集|扩展证据", cleaned):
                focus = "EVIDENCE"

        reasons: List[str] = []
        for m in re.finditer(r"^\s*(?:\d+\s*[\.、\)]|[-\*\u2022])\s*(.+)$", cleaned, re.M):
            reasons.append(m.group(1).strip())

        if not reasons:
            mr = re.search(r"(?:reason|reasons|原因|理由)[:：]?\s*([\s\S]{10,500})", cleaned, re.I)
            if mr:
                block = mr.group(1).strip()
                for line in block.splitlines():
                    line = line.strip()
                    if not line:
                        continue
                    reasons.append(line)

        if not reasons:
            sents = re.split(r"[\n。；;]+", cleaned)
            for s in sents:
                s = s.strip()
                if not s:
                    continue
                if re.search(r"\b(STOP|CONTINUE|停止|继续|结束)\b", s, re.I):
                    continue
                reasons.append(s)
                if len(reasons) >= 2:
                    break

        reason = "\n".join([r for r in reasons if r]) if reasons else None

        out = {}
        if decision:
            out["decision"] = decision
        if focus:
            out["focus"] = focus
        if reason:
            out["reason"] = reason
        return out if out else None
    except Exception:
        return None


def run_reflection(state: ResearchState) -> ResearchState:
    """
    Reflection 阶段（state-in / state-out）

    行为：
    - 汇总 verifier 结果与上下文
    - 生成继续/停止决策
    - 写入 decision / reflection_focus / reflection_reason / is_converged
    """

    verifications = state.verifications[-3:]
    evidence_counts = {k: len(v) for k, v in state.evidence.items()}
    context_summary = {
        "hypotheses_count": len(state.hypotheses),
        "evidence_counts": evidence_counts,
        "verifications": verifications,
        "notes": state.notes[-5:],
    }
    resource_constraints = {
        "iteration": None,
        "max_iterations": None,
    }

    # 注：最大迭代次数的强制终止由 orchestrator 统一负责，
    # reflection 仅产出 CONTINUE/STOP 建议与聚焦方向，避免重复/冲突的终止逻辑。

    # 规则：如果本轮 verifier 给出 FAIL，则认为当前假设存在关键漏洞，直接进入假设重构/再生成。
    # 说明：verifier 会将本次 verdict 写入 state.verification_verdict，并同步更新 hypothesis_status。
    try:
        if str(getattr(state, "verification_verdict", "")).upper() == "FAIL":
            hid = getattr(state, "current_hypothesis_id", None)
            state.decision = "CONTINUE"
            state.reflection_focus = "HYPOTHESIS"
            if hid:
                state.reflection_reason = f"本轮验证结果为 FAIL（hypothesis_id={hid}），判定该假设存在漏洞，需要重新生成新假设"
            else:
                state.reflection_reason = "本轮验证结果为 FAIL，判定当前假设存在漏洞，需要重新生成新假设"
            state.is_converged = False
            state.phase = "reflection"
            state.notes.append("[reflection] forced CONTINUE (verdict=FAIL)")
            try:
                sys.stdout.write("\n[Reflection] 强制决策：CONTINUE（本轮为 FAIL，触发新假设生成）\n")
                sys.stdout.write(f"聚焦：{state.reflection_focus}\n")
                sys.stdout.write(f"原因：{state.reflection_reason}\n\n")
                sys.stdout.flush()
            except Exception:
                pass
            return state
    except Exception:
        pass

    # 规则：如果最近三次验证均为 PASS，并且尚未达到最大迭代次数，强制继续研究
    try:
        last_verifs = state.verifications[-3:]
        if len(last_verifs) == 3 and all((v.get("verdict") == "PASS") for v in last_verifs):
            max_it = getattr(state, "max_iterations", None)
            cur_it = getattr(state, "iteration", 0) or 0
            if not (isinstance(max_it, int) and max_it >= 0 and cur_it >= max_it):
                state.decision = "CONTINUE"
                state.reflection_focus = "HYPOTHESIS"
                state.reflection_reason = "最近三次验证均为 PASS，要求继续研究以进一步扩展/验证结论"
                state.is_converged = False
                state.phase = "reflection"
                state.notes.append("[reflection] forced CONTINUE (three PASSes)")
                try:
                    sys.stdout.write("\n[Reflection] 强制决策：CONTINUE（最近三次均为 PASS）\n")
                    sys.stdout.write(f"聚焦：{state.reflection_focus}\n")
                    sys.stdout.write(f"原因：{state.reflection_reason}\n\n")
                    sys.stdout.flush()
                except Exception:
                    pass
                return state
    except Exception:
        pass

    prompt = (
        REFLECTION_PROMPT
        + "\n\nverifier 结果（最近若干条）：\n"
        + json.dumps(verifications, ensure_ascii=False)
        + "\n\n当前研究上下文摘要：\n"
        + json.dumps(context_summary, ensure_ascii=False)
        + "\n\n研究资源约束：\n"
        + json.dumps(resource_constraints, ensure_ascii=False)
    )

    # Use non-streaming call to avoid printing raw streaming chunks
    raw_output = _safe_chat(prompt, stream_output=False).strip()
    parsed = _parse_reflection_json(raw_output) or {}

    decision = str(parsed.get("decision", "CONTINUE")).upper()
    if decision not in {"STOP", "CONTINUE"}:
        decision = "CONTINUE"

    focus = parsed.get("focus")
    if isinstance(focus, str):
        focus = focus.upper()
        if focus not in {"HYPOTHESIS", "EVIDENCE"}:
            focus = None
    else:
        focus = None

    reason = parsed.get("reason")
    if not isinstance(reason, str):
        reason = None

    state.decision = decision
    state.reflection_focus = focus
    state.reflection_reason = reason
    state.is_converged = decision == "STOP"
    state.phase = "reflection"
    state.notes.append(f"[reflection] decision={decision}")
    # 运行时打印 reflection 结果以便在 _APPLY_SUMMARIES 被禁用时仍能看到输出
    try:
        sys.stdout.write("\n[Reflection]\n")
        sys.stdout.write(f"决策：{state.decision}\n")
        if state.reflection_focus:
            sys.stdout.write(f"聚焦：{state.reflection_focus}\n")
        if state.reflection_reason:
            sys.stdout.write(f"原因：{state.reflection_reason}\n")
        sys.stdout.write("\n")
        sys.stdout.flush()
    except Exception:
        pass

    return state
