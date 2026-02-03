"""
deep_research/agents/verifier.py

Verifier Agent (Stateful)
---------------------------
职责：
- 基于研究假设、证据与反驳进行裁决
- 输出 PASS / FAIL / UNCERTAIN 与理由

不负责：
- 生成新假设
- 追加新证据
- 控制流程
"""

import re
import json
import sys
import time
from datetime import datetime
from typing import List, Any
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests

from crypto_agent_domain.bc.workflows.deepResearch.prompts import VERIFICATION_PROMPT
from crypto_agent_domain.bc.workflows.deepResearch.memory import EvidenceRecord, CritiqueRecord, VerificationRecord
from crypto_agent_domain.bc.workflows.deepResearch.evidence_compact import compact_evidence_list
from crypto_agent_domain.bc.workflows.deepResearch.state import ResearchState
from langchain_core.messages import HumanMessage
from crypto_agent_infra.llm.completion.qwen import qwen3_max
from dotenv import load_dotenv
load_dotenv(override=True)



client = qwen3_max

# 自动判定阈值（可调）：基于 evidence.score 的累加
# - total_score >= PASS_SCORE_THRESHOLD => 直接 PASS（不调用 LLM）
# 注意：FAIL 表示“被证伪/不成立”，不应由“证据不足/低质量”触发。
# 因此，这里不再使用分数阈值自动 FAIL；证据不足统一判为 UNCERTAIN。
PASS_SCORE_THRESHOLD = 6
# - FAIL < total_score < PASS => 默认自动 UNCERTAIN（减少大模型调用）
AUTO_UNCERTAIN_BETWEEN_THRESHOLDS = True


def _build_safe_prompt(prompt: str) -> str:
	return (
		"请以中立、客观、学术化的方式完成任务，避免涉及敏感或高风险表述。"
		"仅基于公开、非敏感的信息进行验证评估，不涉及个人或组织的指控性内容。\n\n"
		+ prompt
	)


def _sanitize_prompt(prompt: str) -> str:
	replacements = {
		"攻击": "风险事件",
		"恶意": "异常",
		"漏洞": "缺陷",
		"入侵": "异常访问",
		"双花": "重复支付",
		"分叉": "链分歧",
		"惩罚": "约束",
		"罚金": "约束成本",
	}
	cleaned = prompt
	for src, dst in replacements.items():
		cleaned = cleaned.replace(src, dst)
	return cleaned


def _check_url_reachable(url: str, timeout: float = 5.0, retries: int = 1) -> tuple[bool, int | None, bool]:
	"""Check URL reachability.

	Returns (reachable, status_code, timed_out)
	- reachable: True if status code in [200,399]
	- status_code: integer code if available
	- timed_out: True if we treated failure as timeout
	"""
	headers = {"User-Agent": "DeepResearchVerifier/1.0 (+https://example)"}
	for attempt in range(retries + 1):
		try:
			# use HEAD where possible
			resp = requests.head(url, allow_redirects=True, timeout=timeout, headers=headers)
			status = getattr(resp, "status_code", None)
			# some servers reject HEAD -- fall back to GET
			if status in (405, 501):
				resp = requests.get(url, allow_redirects=True, timeout=timeout, headers=headers, stream=True)
				status = getattr(resp, "status_code", None)
				# try to consume a small chunk to ensure connection established
				try:
					_ = next(resp.iter_content(chunk_size=64), b"")
				except Exception:
					pass
			ok = status is not None and 200 <= int(status) < 400
			return ok, int(status) if status is not None else None, False
		except requests.exceptions.Timeout:
			# timeout -- retry
			time.sleep(0.2)
			if attempt == retries:
				return False, None, True
			continue
		except requests.exceptions.RequestException:
			# other network failures; treat as non-reachable without timeout
			time.sleep(0.1)
			if attempt == retries:
				return False, None, False
			continue
	return False, None, False


def _stream_print(text: str = "", end: str = "\n") -> None:
	try:
		sys.stdout.write(f"{text}{end}")
		sys.stdout.flush()
	except Exception:
		pass


def _safe_chat(prompt: str, chat_client: Any | None = None, stream_output: bool = True) -> str:
	active_client = chat_client or client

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
			if hasattr(active_client, "bind"):
				return active_client.bind(streaming=False)
		except Exception:
			pass
		return active_client

	def _request(text: str) -> str:
		msg = HumanMessage(content=_sanitize_prompt(text))
		if stream_output:
			chunks: List[str] = []
			for chunk in active_client._stream([msg]):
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
				prompt = _build_safe_prompt(_sanitize_prompt(prompt))
				safe_prompt_used = True
				continue
			if _is_transient_network_error(exc) and attempt < 2:
				stream_output = False
				time.sleep(0.4 * (2**attempt))
				continue
			raise


def _extract_current_hypothesis(state: ResearchState) -> str:
	hid = state.current_hypothesis_id
	if not hid:
		raise RuntimeError("Verification called without current_hypothesis_id")
	for h in state.hypotheses:
		if h["id"] == hid:
			return h["content"]
	raise RuntimeError("current_hypothesis_id not found in hypotheses")


def _evidence_to_text(evidence: List[EvidenceRecord]) -> List[str]:
	lines: List[str] = []
	for ev in evidence:
		content = ev.get("content")
		source = ev.get("source")
		url = ev.get("url")
		year = ev.get("year")
		kind = ev.get("kind")
		if content:
			meta: List[str] = []
			if source:
				meta.append(f"source={source}")
			if url:
				meta.append(f"url={url}")
			if year:
				meta.append(f"year={year}")
			if kind:
				meta.append(f"kind={kind}")
			if meta:
				lines.append(f"{content} ({' | '.join(meta)})")
			else:
				lines.append(content)
	return lines


def _critiques_to_text(critiques: List[CritiqueRecord]) -> List[str]:
	lines: List[str] = []
	for c in critiques:
		content = c.get("content")
		attack_type = c.get("attack_type")
		if content:
			if attack_type:
				lines.append(f"{content} (type={attack_type})")
			else:
				lines.append(content)
	return lines


def _parse_verdict_json(text: str) -> tuple[str, List[str]]:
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
		verdict = str(data.get("verdict", "UNCERTAIN")).upper()
		reasons = data.get("reasons", [])
		if verdict not in {"PASS", "FAIL", "UNCERTAIN"}:
			verdict = "UNCERTAIN"
		if not isinstance(reasons, list):
			reasons = []
		reasons = [str(r).strip() for r in reasons if str(r).strip()]
		return verdict, reasons
	except Exception:
		# 回退解析：更健壮地从文本中抽取判定关键词与理由段落/编号列表
		cleaned = text.strip()
		cleaned = re.sub(r"```\w*\n", "", cleaned)
		cleaned = re.sub(r"```", "", cleaned)
		cleaned = cleaned.strip()

		# 判定关键词映射（包含中文表达）
		verdict = "UNCERTAIN"
		vm = re.search(r"\b(PASS|FAIL|UNCERTAIN)\b", cleaned, re.I)
		if vm:
			verdict = vm.group(1).upper()
		else:
			if re.search(r"倾向支持|支持", cleaned):
				verdict = "PASS"
			elif re.search(r"倾向不支持|不支持|反对", cleaned):
				verdict = "FAIL"
			elif re.search(r"不确定|无法判断|不清楚", cleaned):
				verdict = "UNCERTAIN"

		# 将“标题 + 随后的段落/编号”合并为单个理由条目
		lines = cleaned.splitlines()
		reasons: List[str] = []
		current_heading = None
		current_parts: List[str] = []

		heading_re = re.compile(r"^\s*(?:\*\*(?P<h>[^*].*?)\*\*|(?P<h2>来源可信度|内容相关性|证据充分性|一致性与冲突|时效性与适用性|不确定|理由|原因))\s*[:：]?\s*$", re.I)
		item_re = re.compile(r"^\s*(?:\d+\s*[\.、\)]|[-\*\u2022])\s*(.+)$")

		for line in lines:
			if not line or not line.strip():
				continue
			m_head = heading_re.match(line)
			m_item = item_re.match(line)
			if m_head:
				# 遇到新标题，先输出之前积累的块
				if current_heading or current_parts:
					content = " ".join(p.strip() for p in current_parts if p and p.strip())
					if current_heading:
						reasons.append(f"{current_heading}：{content}" if content else current_heading)
					elif content:
						reasons.append(content)
					current_parts = []
				# 新标题
				h = m_head.group('h') or m_head.group('h2') or ''
				current_heading = h.strip()
				continue
			if m_item:
				current_parts.append(m_item.group(1).strip())
				continue
			# 普通行：如果当前有标题或已收集内容，合并为当前块的一部分
			if current_heading or current_parts:
				current_parts.append(line.strip())

		# 循环结束，刷出最后一个块
		if current_heading or current_parts:
			content = " ".join(p.strip() for p in current_parts if p and p.strip())
			if current_heading:
				reasons.append(f"{current_heading}：{content}" if content else current_heading)
			elif content:
				reasons.append(content)

		# 若仍未提取到分条理由，回退到编号/段落提取
		if not reasons:
			for m in re.finditer(r"^\s*(?:\d+\s*[\.、\)]|[-\*\u2022])\s*(.+)$", cleaned, re.M):
				reasons.append(m.group(1).strip())

		# 最后回退：拆句取前3句作为简短理由
		if not reasons:
			sents = re.split(r"[\n。；;]+", cleaned)
			for s in sents:
				s = s.strip()
				if not s:
					continue
				if re.search(r"\b(PASS|FAIL|UNCERTAIN|倾向支持|倾向不支持|不确定)\b", s):
					continue
				reasons.append(s)
				if len(reasons) >= 3:
					break

		reasons = [r for r in (ri.strip() for ri in reasons) if r]
		return verdict, reasons


def run_verification(state: ResearchState) -> ResearchState:
	"""
	Verification 阶段（state-in / state-out）

	前置条件：
	- state.current_hypothesis_id 不为空

	行为：
	- 使用假设 + 证据 + 反驳进行裁决
	- 写入 state.verifications
	- 更新 hypothesis_status / verification_verdict
	"""

	hypothesis = _extract_current_hypothesis(state)
	hid = state.current_hypothesis_id

	# 检查 URL 可达性并根据结果删除或降低证据权重
	state.url_reach_cache = getattr(state, "url_reach_cache", {})

	# 收集需要检查的 URL
	existing_urls = []
	for ev in state.evidence.get(hid, []) or []:
		u = ev.get("url")
		if u and u not in state.url_reach_cache:
			existing_urls.append(u)

	# 批量并发检查
	if existing_urls:
		with ThreadPoolExecutor(max_workers=min(8, len(existing_urls))) as ex:
			futs = {ex.submit(_check_url_reachable, u, 5.0, 1): u for u in existing_urls}
			for fut in as_completed(futs):
				u = futs[fut]
				try:
					reachable, status, timed_out = fut.result()
				except Exception:
					reachable, status, timed_out = False, None, False
				exc_time = datetime.utcnow().isoformat()
				existing = state.url_reach_cache.get(u, {})
				existing.update({
					"reachable": bool(reachable),
					"status": int(status) if status is not None else None,
					"timed_out": bool(timed_out),
					"checked_at": exc_time,
				})
				state.url_reach_cache[u] = existing

	# 根据检查结果处理证据：删除 404/410 的条目；对超时降低分值（若存在 score 字段）
	new_evidence = []
	for ev in state.evidence.get(hid, []) or []:
		u = ev.get("url")
		if u:
			cache = state.url_reach_cache.get(u, {})
			reachable = cache.get("reachable")
			status = cache.get("status")
			timed_out = cache.get("timed_out")
			# 页面不存在 -> 删除证据
			if reachable is False and status in (404, 410):
				continue
			# 超时 -> 降低权重/分值
			if timed_out:
				# 标记并降低 score
				ev["url_reachable"] = False
				ev["url_status_code"] = status
				ev["url_checked_at"] = cache.get("checked_at")
				try:
					orig = int(ev.get("score", 0) or 0)
					ev["score"] = max(0, int(orig * 0.5))
				except Exception:
					ev["score"] = 0
				new_evidence.append(ev)
				continue
			# 可达或未检查的情况，保留并标注
			if reachable is True:
				ev["url_reachable"] = True
				ev["url_status_code"] = status
				ev["url_checked_at"] = cache.get("checked_at")
			new_evidence.append(ev)
		else:
			# 无 url 的证据保留不变
			new_evidence.append(ev)

	# 写回过滤后的证据列表
	state.evidence[hid] = new_evidence

	# 收集本次假设中超时的 URL 列表，用于提示用户
	timed_out_urls = []
	try:
		for ev in new_evidence:
			u = ev.get("url")
			if not u:
				continue
			cache = state.url_reach_cache.get(u, {})
			if cache.get("timed_out"):
				timed_out_urls.append(u)
	except Exception:
		timed_out_urls = []

	if timed_out_urls:
		state.notes.append(f"[verifier] timed_out_urls={len(timed_out_urls)}")
		try:
			_stream_print("\n[Verifier] 以下链接在检测时出现超时（已降权处理）：")
			for u in timed_out_urls:
				_stream_print(f"  - {u}")
			_stream_print("")
		except Exception:
			pass

	# 继续构建用于 LLM 的证据文本（为速度压缩，不影响 state.evidence 与打分）
	evidence_list_full = state.evidence.get(hid, []) or []
	evidence_list_for_prompt = compact_evidence_list(evidence_list_full, max_items=6, max_content_chars=320)
	evidence_text = _evidence_to_text(evidence_list_for_prompt)
	critiques_text = _critiques_to_text(
		[c for c in state.critiques if c.get("hypothesis_id") == hid]
	)

	input_text = (
		"研究假设：\n"
		+ hypothesis
		+ "\n\n证据：\n"
		+ "\n".join(evidence_text)
		+ "\n\n反驳：\n"
		+ "\n".join(critiques_text)
	)

	# 先基于证据质量分尝试自动判定，减少对 LLM 的依赖
	evidence_objs = state.evidence.get(hid, []) or []
	total_score = 0
	for ev in evidence_objs:
		try:
			total_score += int(ev.get("score", 0) or 0)
		except Exception:
			total_score += 0

	# 若满足自动判定阈值则直接返回结果（减少大模型调用）
	if total_score >= PASS_SCORE_THRESHOLD:
		verdict = "PASS"
		reasons = [f"自动判定：证据质量总分 {total_score} >= {PASS_SCORE_THRESHOLD}"]
		raw_output = ""
	elif total_score <= 0:
		# 证据不足/低质量不等于证伪：统一返回 UNCERTAIN，避免误判为 FAIL。
		verdict = "UNCERTAIN"
		reasons = [f"证据不足：证据质量总分 {total_score}，无法支持或证伪该假设"]
		raw_output = ""
	elif AUTO_UNCERTAIN_BETWEEN_THRESHOLDS:
		verdict = "UNCERTAIN"
		reasons = [
			f"证据不足以自动支持：证据质量总分 {total_score} < {PASS_SCORE_THRESHOLD}，判为 UNCERTAIN 以减少大模型调用"
		]
		raw_output = ""
	else:
		raw_output = _safe_chat(
			VERIFICATION_PROMPT + "\n\n" + input_text,
			chat_client=client,
			stream_output=False,
		).strip()
		verdict, reasons = _parse_verdict_json(raw_output)

	record: VerificationRecord = {
		"hypothesis_id": hid,
		"verdict": verdict,
		"reasons": reasons,
		"raw_output": raw_output,
		"evidence_score": total_score,
	}
	state.verifications = [
		v for v in state.verifications if v.get("hypothesis_id") != hid
	]
	state.verifications.append(record)
	state.verification_verdict = verdict

	if verdict == "PASS":
		state.hypothesis_status[hid] = "verified"
	elif verdict == "FAIL":
		state.hypothesis_status[hid] = "rejected"
	else:
		state.hypothesis_status[hid] = "challenged"

	state.phase = "verification"
	state.notes.append(f"[verifier] verdict={verdict} for hypothesis {hid}.")

	# 输出本次验证摘要
	try:
		_stream_print(f"\n[Verifier] 假设 {hid} 的验证结果：{verdict}")
		if reasons:
			for idx, r in enumerate(reasons, start=1):
				_stream_print(f"  {idx}. {r}")
	except Exception:
		pass

	return state
