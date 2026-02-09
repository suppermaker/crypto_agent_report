"""
deep_research/agents/adversary.py

Adversary Agent (Stateful)
---------------------------
职责：
- 对已有研究假设进行系统性批判
- 找出逻辑漏洞、隐含前提、反例、证据不足之处

不负责：
- 生成新假设
- 修正假设
- 判断真假
- 控制流程
"""

from __future__ import annotations

import json
import re
import sys
import time
from typing import TYPE_CHECKING, Any, Dict, List, Optional

from crypto_agent_domain.bc.workflows.deepResearch.prompts import ADVERSARIAL_PROMPT
from crypto_agent_domain.bc.workflows.deepResearch.evidence_compact import compact_evidence_list
from crypto_agent_domain.bc.workflows.deepResearch.state import ResearchState
from crypto_agent_domain.bc.workflows.deepResearch.llm_utils import safe_chat_text
from crypto_agent_infra.llm.completion.qwen import qwen3_max
from dotenv import load_dotenv
load_dotenv(override=True)

from crypto_agent_domain.bc.workflows.deepResearch.live_output import emit_line

if TYPE_CHECKING:
	from crypto_agent_domain.bc.workflows.deepResearch.memory import CritiqueRecord, EvidenceRecord
else:
	CritiqueRecord = Dict[str, Any]  # type: ignore[assignment]
	EvidenceRecord = Dict[str, Any]  # type: ignore[assignment]

ALLOWED_ATTACK_TYPES = {
	"logical",
	"empirical",
	"assumption",
	"edge_case",
	"incompleteness",
}


client = qwen3_max


def _build_safe_prompt(prompt: str) -> str:
	return (
		"请以中立、客观、学术化的方式完成任务，避免涉及敏感或高风险表述。"
		"仅基于公开、非敏感的信息进行批判性分析，不涉及个人或组织的指控性内容。\n\n"
		+ prompt
	)


def _stream_print(text: str = "", end: str = "\n") -> None:
	try:
		sys.stdout.write(f"{text}{end}")
		sys.stdout.flush()
	except Exception:
		pass
	try:
		emit_line(text if end == "\n" else f"{text}{end}")
	except Exception:
		pass


def _safe_chat(prompt: str, chat_client: Any | None = None, stream_output: bool = True) -> str:
	active_client = chat_client or client
	return safe_chat_text(
		client=active_client,
		prompt=prompt,
		stream_to_frontend=stream_output,
		stream_to_stdout=stream_output,
		build_safe_prompt=_build_safe_prompt,
		max_retries=3,
	)


def _extract_current_hypothesis(state: ResearchState) -> str:
	hid = state.current_hypothesis_id
	if not hid:
		raise RuntimeError("Adversarial called without current_hypothesis_id")
	for h in state.hypotheses:
		if h["id"] == hid:
			return h["content"]
	raise RuntimeError("current_hypothesis_id not found in hypotheses")


def _evidence_to_text(evidence: List[EvidenceRecord]) -> List[str]:
	lines = []
	for idx, ev in enumerate(evidence, start=1):
		content = ev.get("content")
		source = ev.get("source")
		url = ev.get("url")
		if content:
			label = f"E{idx}: "
			if source or url:
				lines.append(
					f"{label}{content} (source: {source or 'unknown'}, url: {url or 'none'})"
				)
			else:
				lines.append(f"{label}{content}")
	return lines


def _parse_critiques_json(text: str) -> List[Dict[str, str]]:
	# 尝试解析为 JSON 格式（优先）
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
		critiques = data.get("critiques", [])
		if isinstance(critiques, list):
			return critiques
	except Exception:
		pass

	# 回退解析：将编号或换行分隔的条目解析为 critique 列表
	items: List[Dict[str, str]] = []
	try:
		# 先规范化分隔符：数字编号（1. 、1）或中文序号
		# 将文本按换行分割并合并属于同一条目的连续行
		lines = [l.rstrip() for l in text.splitlines()]
		buf = []
		blocks: List[str] = []
		for line in lines:
			if re.match(r"^\s*\d+\s*[\.。]", line) or re.match(r"^\s*第\s*\d+\s*[条项]", line):
				if buf:
					blocks.append("\n".join(buf).strip())
					buf = []
				buf.append(re.sub(r"^\s*\d+\s*[\.。]\s*", "", line))
			else:
				# 如果行以序号标题（例如带粗体）开始，也算新块
				if re.match(r"^\s*\*\*?\s*\S+\s*\*\*?\s*[:：]", line):
					if buf:
						blocks.append("\n".join(buf).strip())
						buf = []
					buf.append(line)
				else:
					if line.strip() == "" and buf:
						blocks.append("\n".join(buf).strip())
						buf = []
					else:
						buf.append(line)
		if buf:
			blocks.append("\n".join(buf).strip())

		# 标题到类型的简单映射（中文关键词 -> 内部 attack_type）
			type_map = {
				"逻辑": "logical",
				"逻辑漏洞": "logical",
				"经验": "empirical",
				"经验性": "empirical",
				"假设": "assumption",
				"假设不成立": "assumption",
				"前提": "assumption",
				"前提不成立": "assumption",
				"边界": "edge_case",
				"边界条件": "edge_case",
				"遗漏": "incompleteness",
				"忽略": "incompleteness",
			}

		for blk in blocks:
			# 去除前导编号或标点
			b = re.sub(r"^\s*\d+\s*[\.。]\s*", "", blk).strip()
			# 若形如 "1. **逻辑漏洞**：内容"，尝试提取标题与内容
			m = re.match(r"^\**\s*([^\*\:\：\n]+)\**\s*[:：]\s*(.*)$", b, re.S)
			attack = None
			content = b
			if m:
				title = m.group(1).strip()
				rest = m.group(2).strip()
				content = rest or b
				# 根据 title 中的关键词匹配类型
				for k, v in type_map.items():
					if k in title:
						attack = v
						break
			else:
				# 找到首句中的关键词
				for k, v in type_map.items():
					if k in b:
						attack = v
						break

			if not attack:
				attack = "incompleteness"

			items.append({"content": re.sub(r"^[\d\s\.：\*]+", "", content).strip(), "attack_type": attack})
	except Exception:
		return []

	return items


def _call_adversary(hypothesis: str, evidence_text: List[str], extra_hint: Optional[str] = None) -> str:
	prompt = (
		ADVERSARIAL_PROMPT
		+ "\n\n待验证初步结论：\n"
		+ hypothesis
		+ "\n\n证据：\n"
		+ "\n".join(evidence_text)
	)
	if extra_hint:
		prompt = prompt + "\n\n" + extra_hint

	# Stream in log-friendly text (no JSON).
	return _safe_chat(prompt, chat_client=client, stream_output=True).strip()


def _normalize_attack_type(value: Optional[str]) -> str:
	if value in ALLOWED_ATTACK_TYPES:
		return value
	return "incompleteness"


def run_adversary(state: ResearchState) -> ResearchState:
	"""
	Adversarial 阶段（state-in / state-out）

	前置条件：
	- state.current_hypothesis_id 不为空

	行为：
	- 围绕当前 hypothesis 生成批判性反驳
	- 写入 state.critiques
	- 更新 hypothesis_status
	"""

	hypothesis = _extract_current_hypothesis(state)
	hid = state.current_hypothesis_id

	evidence_list_full = state.evidence.get(hid, []) or []
	# Keep prompts fast: compact evidence payload without mutating state.
	evidence_list = compact_evidence_list(evidence_list_full, max_items=5, max_content_chars=320)
	evidence_text = _evidence_to_text(evidence_list)

	# Stream adversary output in the exact terminal-log format.
	try:
		_stream_print(f"\n[Adversary] 初步结论 {hid} 的反驳（共5 条）：")
	except Exception:
		pass
	raw_output = _call_adversary(
		hypothesis,
		evidence_text,
		extra_hint=(
			"【输出格式（强制）】\n"
			"不要输出任何解释、不要输出 JSON、不要输出代码块。\n"
			"必须只输出 5 条反驳，格式如下（每行一条）：\n"
			"  1. [logical] ...\n"
			"  2. [empirical] ...\n"
			"  3. [assumption] ...\n"
			"  4. [edge_case] ...\n"
			"  5. [incompleteness] ...\n"
		),
	)
	critiques_items = _parse_critiques_json(raw_output)
	# 覆盖旧的同假设反驳：删除已有的，然后写入新的
	state.critiques = [c for c in state.critiques if c.get("hypothesis_id") != hid]
	for item in critiques_items:
		content = str(item.get("content", "")).strip()
		if not content:
			continue
		attack_type = _normalize_attack_type(item.get("attack_type"))
		record: CritiqueRecord = {
			"hypothesis_id": hid,
			"content": content,
			"attack_type": attack_type,
		}
		state.critiques.append(record)

	# Output already streamed directly from the model; avoid printing duplicates here.

	state.phase = "adversarial"
	state.hypothesis_status[hid] = "challenged"
	state.notes.append(
		f"[adversary] Added {len(critiques_items)} critiques for hypothesis {hid}."
	)

	return state
