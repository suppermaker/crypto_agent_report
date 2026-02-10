
# from __future__ import annotations
# import asyncio
# import json
# import shlex
# import subprocess
# import tempfile
# from pathlib import Path
# from typing import ClassVar, Dict, List, Tuple
# import re
# from datetime import datetime
# from dataclasses import dataclass

# from langchain_core.callbacks.manager import adispatch_custom_event
# from crypto_agent_infra.llm.completion.qwen import qwen3_max
# from pydantic import BaseModel, Field
# from langchain_core.tools import BaseTool


# # 漏洞内容中英文翻译映射
# VULNERABILITY_TRANSLATION = {
#     "MWE-200: Insecure LP Token Value Calculation": "不安全的 LP 代币价值计算（MWE-200: Insecure LP Token Value Calculation）",
#     "Liquidity token value/price can be manipulated to cause flashloan attacks.": 
#         "流动性代币的价值/价格可能被操纵，导致闪电贷攻击。",
#     "Do not use AMM pool or custom liquidity calculation to caculate LP token value/price.": 
#         "不要使用 AMM 池或自定义流动性计算来计算 LP 代币的价值/价格。",
    
#     "MWE-201: Insecure Vote Calculation": "不安全的投票计算（MWE-201: Insecure Vote Calculation）",
#     "Calculating vote amount can be manipulated to cause flashloan attacks.": 
#         "投票数量计算可能被操纵，导致闪电贷攻击。",
#     "In vote calculation, add a check for tokens that may come from a flash loan.": 
#         "在投票计算中，添加对可能来自闪电贷的代币的检查。",
    
#     "MWE-202: Insecure Token Buying Behavior": "不安全的代币购买行为（MWE-202: Insecure Token Buying Behavior）",
#     "Buying tokens via swap or AMM can be manipulated to cause sandwich attacks.": 
#         "通过交换或 AMM 购买代币可能被操纵，导致夹心攻击。",
#     "Do not use swap or AMM to buy tokens.": 
#         "不要使用交换或 AMM 来购买代币。",
    
#     "MWE-203: Approval Not Revoked": "授权未撤销（MWE-203: Approval Not Revoked）",
#     "Approval is not revoked or reset after the code functionality finishes.": 
#         "代码功能完成后，授权未被撤销或重置。",
#     "Try to remove the approval after the code finishes its job.": 
#         "尝试在代码完成其工作后删除授权。",
    
#     "MWE-204: Unsafe First Deposit": "不安全的首次存款（MWE-204: Unsafe First Deposit）",
#     "First depositor can break minting of shares or drain the liquidity of all users.": 
#         "首个存款者可以破坏份额的铸造或耗尽所有用户的流动性。",
#     "When totalSupply() == 0, send the first min liquidity LP tokens to the zero address to enable share dilution.": 
#         "当 totalSupply() == 0 时，将首批最低流动性 LP 代币发送到零地址以启用份额稀释。",
    
#     "MWE-205: Front Running": "前置交易（MWE-205: Front Running）",
#     "Users are required to transfer assets in advance and minting token/liquidity/earning thus could be frontrun.": 
#         "用户需要提前转移资产，铸造代币/流动性/收益，因此可能被前置交易。",
#     "Put asset transfering and token minting in the same function to keep atomicity.": 
#         "将资产转移和代币铸造放在同一个函数中以保持原子性。",
    
#     "MWE-206: No Slippage Limit Check": "无滑点限制检查（MWE-206: No Slippage Limit Check）",
#     "No slippage limit check was performed to prevent sandwich attacks.": 
#         "未执行滑点限制检查来防止夹心攻击。",
#     "Add slippage limit check when do liquidity-related operations.": 
#         "在进行流动性相关操作时添加滑点限制检查。",
    
#     "MWE-207: Unauthorized Transfer": "未授权转账（MWE-207: Unauthorized Transfer）",
#     "The contract allows transferring tokens from an address different from the message sender without checking the approval of the address owner.": 
#         "合约允许从不同于消息发送者的地址转移代币，而无需检查地址所有者的授权。",
#     "Check the business logic about the transfer and add the approval check if necessary.": 
#         "检查关于转账的业务逻辑，如有必要添加授权检查。",
    
#     "MWE-208: Wrong Order for Checkpoint": "检查点顺序错误（MWE-208: Wrong Order for Checkpoint）",
#     "Invoking user checkpoint should be executed before calculating new balance, share, stake, loan or fee.": 
#         "调用用户检查点应该在计算新的余额、份额、质押、贷款或费用之前执行。",
#     "Check the business logic and move the statements about invoking user checkpoint forward.": 
#         "检查业务逻辑，将关于调用用户检查点的语句向前移动。",
    
#     "MWE-209: Wrong Order for Interest or ExchangeRate": "利息或汇率顺序错误（MWE-209: Wrong Order for Interest or ExchangeRate）",
#     "Update of interest or exchange rate should be executed before calculating new balance, share, stake, loan or fee.": 
#         "利息或汇率的更新应该在计算新的余额、份额、质押、贷款或费用之前执行。",
#     "Check the business logic and move the statements about updating exchange rate or interest forward.": 
#         "检查业务逻辑，将关于更新汇率或利息的语句向前移动。",
# }

# # 模糊测试漏洞类型中英文映射
# FUZZ_VULN_TYPE_MAP = {
#     "零地址检查缺失": "Zero Address Check Missing",
#     "不变量违反": "Invariant Violation",
#     "未授权操作": "Unauthorized Operation",
#     "整数溢出/下溢": "Integer Overflow/Underflow",
#     "重入攻击": "Reentrancy Attack",
#     "访问控制": "Access Control",
#     "滑点保护缺失": "Slippage Protection Missing",
# }

# # 预定义的漏洞说明
# FUZZ_VULN_DESCRIPTIONS = {
#     "零地址检查缺失": "用户可能使用零地址进行转账、授权或铸造操作，导致资金或权限的丢失。",
#     "不变量违反": "合约的不变量遭到破坏，例如ERC20合约中余额总和不等于总供应量。",
#     "未授权操作": "关键函数缺少访问控制，允许未授权的用户执行敏感操作，如铸造、销毁或转账。",
#     "整数溢出/下溢": "算术运算中发生整数溢出或下溢，导致数值计算错误。",
#     "重入攻击": "外部函数调用允许在合约执行完成前重新进入，可能导致资金盗取或状态损坏。",
#     "访问控制": "关键函数缺少适当的访问控制修饰符，允许任何地址调用受限函数。",
#     "滑点保护缺失": "交换操作缺少滑点保护或最小输出检查，允许前置运行攻击。",
# }


# def summarize_gptscan_process(log_text: str) -> Dict[str, list]:
#     steps = []
#     code_snippets: List[Tuple[str, str]] = []

#     if "Loaded" in log_text and "rules" in log_text:
#         steps.append("加载规则库（YAML 规则）并初始化规则引擎")

#     if "CryticCompile" in log_text or "solc" in log_text:
#         steps.append("静态分析阶段：使用 solc/cryitc-compile 编译源码并生成中间表示")

#     if "Multiple Choice" in log_text or "Single Choice" in log_text:
#         steps.append("规则驱动的语义检测：触发规则场景并进行语义判定")

#     if "Scan Results" in log_text or "Summary" in log_text:
#         steps.append("汇总检测结果与统计信息")

#     if not steps:
#         steps.append("执行扫描流程（未捕获到明确阶段信息）")

#     if "Code:" in log_text:
#         lines = log_text.splitlines()
#         current_title = "触发片段"
#         capture = False
#         buf: List[str] = []

#         def flush_block():
#             nonlocal buf, current_title
#             if buf:
#                 code_snippets.append((current_title, "\n".join(buf)))
#                 buf = []

#         for line in lines:
#             stripped = line.strip()
#             if "Choice Scenario" in stripped:
#                 flush_block()
#                 current_title = stripped.strip("╭╮─ ")
#                 continue
#             if stripped.startswith("│ Knowledge:"):
#                 continue
#             if stripped.startswith("│ Code:"):
#                 capture = True
#                 continue
#             if stripped.startswith("╰") or stripped.startswith("╭"):
#                 if capture:
#                     flush_block()
#                     capture = False
#                 continue
#             if capture:
#                 cleaned = stripped.strip("│ ")
#                 if cleaned:
#                     buf.append(cleaned)

#         flush_block()

#     return {"steps": steps, "code_snippets": code_snippets}


# def prepare_source(raw_text: str) -> Tuple[str, str]:
#     text = raw_text
#     # Extract from pragma or contract keyword if present
#     pragma_idx = text.find("pragma solidity")
#     contract_idx = text.find("contract ")
#     start_idx = -1
#     if pragma_idx != -1:
#         start_idx = pragma_idx
#     elif contract_idx != -1:
#         start_idx = contract_idx

#     code = text[start_idx:] if start_idx != -1 else text
#     code = code.strip()

#     note = ""
#     if "pragma solidity" not in code:
#         note = "输入为片段，已自动补充 pragma"
#         code = "// SPDX-License-Identifier: UNLICENSED\npragma solidity ^0.8.0;\n\n" + code

#     if "contract " not in code:
#         note = (note + "；" if note else "") + "已自动包装为临时合约"
#         code = "// SPDX-License-Identifier: UNLICENSED\npragma solidity ^0.8.0;\n\ncontract TempContract {\n" + code + "\n}\n"

#     return code, note


# def syntax_check_with_docker(source_code: str) -> Dict[str, str]:
#     tmp_dir = tempfile.TemporaryDirectory()
#     src = Path(tmp_dir.name)
#     sol_file = src / "Contract.sol"
#     sol_file.write_text(source_code, encoding="utf-8")

#     # Prefer Daytona sandbox (snapshot: bc-toolbox-v1-built) when available.
#     try:
#         from crypto_agent_domain.bc.daytona_toolbox import (
#             exec_in_sandbox,
#             get_or_create_toolbox_sandbox,
#             new_remote_job_dir,
#             upload_file,
#             use_daytona as _use_daytona,
#         )

#         if _use_daytona():
#             sandbox = get_or_create_toolbox_sandbox()
#             remote_job = new_remote_job_dir("solc")
#             remote_sol = f"{remote_job}/Contract.sol"
#             upload_file(sandbox, local_path=sol_file, remote_path=remote_sol)

#             # `--ast-compact-json` can be very large; discard stdout on success.
#             cmd = f"sh -lc {shlex.quote(f'solc {shlex.quote(remote_sol)} --ast-compact-json 1>/dev/null')}"
#             result = exec_in_sandbox(sandbox, cmd, timeout=60)
#             if result.exit_code != 0 or "Error:" in (result.output or ""):
#                 tmp_dir.cleanup()
#                 return {"ok": "false", "message": (result.output or "solc 返回错误")[:4000]}
#             tmp_dir.cleanup()
#             return {"ok": "true", "message": ""}
#     except Exception:
#         pass

#     cmd = [
#         "docker",
#         "run",
#         "--rm",
#         "--entrypoint",
#         "solc",
#         "-v",
#         f"{src}:/workspace/source:ro",
#         "gptscan-qwen",
#         "/workspace/source/Contract.sol",
#         "--ast-compact-json",
#     ]

#     result = subprocess.run(cmd, capture_output=True, text=True)
#     tmp_dir.cleanup()

#     stderr = result.stderr.strip()
#     if result.returncode != 0 or "Error:" in stderr:
#         return {"ok": "false", "message": stderr or "solc 返回错误"}
#     return {"ok": "true", "message": ""}


# class PreprocessSolidityInput(BaseModel):
#     raw_text: str = Field(..., description="用户输入的原始文本（可包含提示语 + Solidity 源码）")
#     source_filename: str | None = Field(
#         None, description="可选：用户传入的原始文件名（用于报告展示）"
#     )


# class PreprocessSolidityTool(BaseTool):
#     name: ClassVar[str] = "preprocess_solidity_source"
#     description: ClassVar[str] = (
#         "预处理用户输入，提取/补全 Solidity 源码，并返回合约元信息与推荐文件名"
#     )
#     args_schema: ClassVar[type[PreprocessSolidityInput]] = PreprocessSolidityInput

#     def _run(self, raw_text: str, source_filename: str | None = None) -> str:
#         prepared_source, prep_note = prepare_source(raw_text)

#         contract_match = re.search(r"\bcontract\s+(\w+)", prepared_source)
#         contract_name = contract_match.group(1) if contract_match else "Unknown"
#         pragma_match = re.search(r"pragma\s+solidity\s+([^;]+);", prepared_source)
#         pragma_version = pragma_match.group(1).strip() if pragma_match else "未知"
#         contract_count = len(re.findall(r"\bcontract\s+\w+", prepared_source))
#         recommended_filename = (
#             f"{contract_name}.sol" if contract_match else "Contract.sol"
#         )

#         payload = {
#             "prepared_source": prepared_source,
#             "prep_note": prep_note,
#             "contract_name": contract_name,
#             "pragma_version": pragma_version,
#             "contract_count": contract_count,
#             "source_length": len(prepared_source),
#             "line_count": prepared_source.count("\n") + 1,
#             "source_filename": source_filename or recommended_filename,
#             "recommended_filename": recommended_filename,
#         }
#         return json.dumps(payload, ensure_ascii=False)

#     async def _arun(self, *args, **kwargs):
#         return await asyncio.to_thread(self._run, *args, **kwargs)


# class SyntaxCheckInput(BaseModel):
#     source_code: str = Field(..., description="Solidity 源码字符串（预处理后的完整源码）")


# class SyntaxCheckDockerTool(BaseTool):
#     name: ClassVar[str] = "syntax_check_docker"
#     description: ClassVar[str] = (
#         "使用 Docker 中的 solc 对 Solidity 源码进行语法检查，返回 {ok,message}"
#     )
#     args_schema: ClassVar[type[SyntaxCheckInput]] = SyntaxCheckInput

#     def _run(self, source_code: str) -> str:
#         return json.dumps(syntax_check_with_docker(source_code), ensure_ascii=False)

#     async def _arun(self, *args, **kwargs):
#         return await asyncio.to_thread(self._run, *args, **kwargs)


# class LLMBasicVulnCheckInput(BaseModel):
#     source_code: str = Field(..., description="Solidity 源码字符串（预处理后的完整源码）")


# class LLMBasicVulnCheckTool(BaseTool):
#     name: ClassVar[str] = "llm_basic_vuln_check"
#     description: ClassVar[str] = "调用 LLM 对 10 种基础漏洞类型做 Yes/No 判断，返回 JSON 字典"
#     args_schema: ClassVar[type[LLMBasicVulnCheckInput]] = LLMBasicVulnCheckInput

#     def _run(self, source_code: str) -> str:
#         return json.dumps(llm_basic_vuln_check(source_code), ensure_ascii=False)

#     async def _arun(self, *args, **kwargs):
#         return await asyncio.to_thread(self._run, *args, **kwargs)


# class BuildUnifiedReportInput(BaseModel):
#     syntax_ok: bool = Field(..., description="语法检查是否通过")
#     scan_result: Dict = Field(..., description="GPTScan 的 result 字段（字典）")
#     fuzz_result: Dict = Field(..., description="FuzzTest 的返回 payload（字典）")
#     llm_findings: Dict = Field(..., description="LLM 基础漏洞检查返回（字典）")
#     source_code: str = Field(..., description="预处理后的完整 Solidity 源码")
#     prep_note: str = Field("", description="预处理备注（可为空）")
#     source_file: str = Field("Contract.sol", description="源文件名（用于报告展示）")
#     gptscan_log: str | None = Field(
#         None, description="可选：GPTScan stdout 日志文本（用于生成执行摘要/触发片段）"
#     )


# class BuildUnifiedReportTool(BaseTool):
#     name: ClassVar[str] = "build_unified_report"
#     description: ClassVar[str] = "基于各阶段结果生成统一的综合检测报告（Markdown 文本）"
#     args_schema: ClassVar[type[BuildUnifiedReportInput]] = BuildUnifiedReportInput
#     # The unified report is the final user-facing artifact; returning directly avoids an extra
#     # LLM turn that can time out when the context is large.
#     return_direct: ClassVar[bool] = True

#     def _run(
#         self,
#         syntax_ok: bool,
#         scan_result: Dict,
#         fuzz_result: Dict,
#         llm_findings: Dict,
#         source_code: str,
#         prep_note: str = "",
#         source_file: str = "Contract.sol",
#         gptscan_log: str | None = None,
#     ) -> str:
#         def _normalize_scan_result(value: object) -> Dict:
#             """
#             Normalize GPTScan payload shape.

#             Depending on whether `return_logs` is enabled, GPTScan tool may return:
#               - {"version": "...", "success": true, "results": [...]}
#               - {"exit_code": 0, "log": "...", "stderr": "", "result": {...}}
#               - {"status": "error", "message": "...", "results": []}
#             The report builder expects vulnerabilities at top-level `results`.
#             """
#             if value is None:
#                 return {}
#             if isinstance(value, str):
#                 try:
#                     value = json.loads(value)
#                 except Exception:
#                     return {}
#             if not isinstance(value, dict):
#                 return {}
#             if isinstance(value.get("result"), dict):
#                 value = value["result"]
#             # Provide a `status` field for consistent stage-2 display.
#             if "status" not in value and "success" in value:
#                 try:
#                     ok = bool(value.get("success"))
#                     value = dict(value)
#                     value["status"] = "success" if ok else "failed"
#                 except Exception:
#                     pass
#             return value

#         def _normalize_fuzz_result(value: object) -> Dict:
#             """
#             Normalize fuzz payload shape.

#             In some traces the agent passes `test_results` directly instead of the full
#             fuzz payload, which makes the report think fuzz wasn't executed (because
#             `status` is missing). Accept both shapes:
#               - {"status": "...", "test_results": {...}}
#               - {"total_tests": ..., "failed": ..., "vulnerabilities_found": ...}
#             """

#             if value is None:
#                 return {"status": "unknown", "test_results": {}}

#             if isinstance(value, str):
#                 try:
#                     value = json.loads(value)
#                 except Exception:
#                     return {"status": "unknown", "test_results": {}}

#             if not isinstance(value, dict):
#                 return {"status": "unknown", "test_results": {}}

#             # If this looks like a raw `test_results` dict, wrap it.
#             looks_like_test_results = any(
#                 k in value
#                 for k in (
#                     "total_tests",
#                     "passed",
#                     "failed",
#                     "failed_tests",
#                     "vulnerabilities_found",
#                     "vulnerability_details",
#                 )
#             )
#             if "status" not in value and looks_like_test_results:
#                 return {"status": "success", "test_results": value}

#             # Ensure `test_results` is a dict.
#             test_results = value.get("test_results")
#             if isinstance(test_results, str):
#                 try:
#                     value["test_results"] = json.loads(test_results)
#                 except Exception:
#                     value["test_results"] = {}
#                 test_results = value.get("test_results")

#             # If the agent passed {"test_results": {...}} without status, treat it as executed.
#             if "status" not in value and isinstance(test_results, dict):
#                 if any(
#                     k in test_results
#                     for k in (
#                         "total_tests",
#                         "failed_tests",
#                         "vulnerabilities_found",
#                         "vulnerability_details",
#                     )
#                 ):
#                     return {"status": "success", "test_results": test_results}

#             # If status exists but test_results missing and the dict itself looks like
#             # test_results, wrap it to keep the reporting logic consistent.
#             if "status" in value and "test_results" not in value and looks_like_test_results:
#                 return {"status": value.get("status", "success"), "test_results": value}

#             return value
        
#         normalized_scan = _normalize_scan_result(scan_result)
#         gptscan_summary = summarize_gptscan_process(gptscan_log or "") if gptscan_log else None
#         return build_unified_report(
#             syntax_ok=syntax_ok,
#             scan_result=normalized_scan,
#             fuzz_result=_normalize_fuzz_result(fuzz_result),
#             llm_findings=llm_findings,
#             source=source_code,
#             prep_note=prep_note,
#             source_file=source_file,
#             gptscan_summary=gptscan_summary,
#         )

#     async def _arun(self, *args, **kwargs):
#         report = await asyncio.to_thread(self._run, *args, **kwargs)

#         # The frontend shows all content between <thinking> tags in the "think" panel.
#         # We want the final report to be visible to the user, so we:
#         # 1) close thinking explicitly
#         # 2) stream the report via a custom event that the backend forwards as normal content
#         dispatched = False
#         try:
#             @dataclass
#             class _CustomContentEventData:
#                 content: str

#             await adispatch_custom_event("thinking::ending", {})
#             await adispatch_custom_event(
#                 "content::custom", {"chunk": _CustomContentEventData(content=report)}
#             )
#             dispatched = True
#         except Exception:
#             dispatched = False

#         # If custom events fail (e.g. no callback context), fall back to the tool return.
#         return "" if dispatched else report


# def basic_static_checks(source: str) -> List[str]:
#     findings: List[str] = []
#     code = source

#     if re.search(r"\btx\.origin\b", code):
#         findings.append("检测到使用 tx.origin，可能导致权限绕过风险")

#     if re.search(r"\.call\{.*\}\s*\(", code) or re.search(r"\bcall\b", code):
#         findings.append("检测到低级 call 调用，请确认是否有重入保护或回退处理")

#     if re.search(r"\bdelegatecall\b", code):
#         findings.append("检测到 delegatecall，需确保目标可信并防止存储碰撞")

#     if re.search(r"\bselfdestruct\b", code):
#         findings.append("检测到 selfdestruct，注意销毁权限与资金回收路径")

#     if re.search(r"\bunchecked\b", code):
#         findings.append("检测到 unchecked 块，请确认溢出风险可控")

#     if re.search(r"\.call\{.*\}\s*\(", code) and re.search(
#         r"ReentrancyGuard|nonReentrant", code
#     ) is None:
#         findings.append("存在外部调用且未检测到重入防护标识，需人工复核重入风险")

#     return findings



# def analyze_vulnerability_locations(source: str, vuln_type: str) -> List[Tuple[int, int]]:
#     """
#     分析源代码中特定漏洞类型的位置。
#     返回 [(start_line, end_line), ...] 的列表。
#     """
#     lines = source.splitlines()
#     locations = []
    
#     if vuln_type == "Reentrancy Attack":
#         # 查找外部调用（transfer, call, send）与状态修改的相对位置
#         for i, line in enumerate(lines):
#             if re.search(r'\b(transfer|call|send)\s*\(', line) or 'payable(' in line:
#                 # 检查是否在状态修改之前
#                 context_start = max(0, i - 5)
#                 context_end = min(len(lines), i + 6)
#                 context = "\n".join(lines[context_start:context_end])
#                 if re.search(r'(transfer|call|send)', context):
#                     locations.append((i + 1, i + 1))
    
#     elif vuln_type == "Integer Overflow and Underflow":
#         # 查找数学运算
#         for i, line in enumerate(lines):
#             if re.search(r'[\+\-\*\/]\=?|\*|\/|%', line) and not line.strip().startswith('//'):
#                 # 排除注释行
#                 locations.append((i + 1, i + 1))
    
#     elif vuln_type == "Access Control Issues":
#         # 查找缺少 modifier 的 public/external 函数
#         for i, line in enumerate(lines):
#             if re.search(r'\b(public|external)\b.*\{', line):
#                 # 检查是否有访问控制 modifier
#                 if not re.search(r'(onlyOwner|onlyAdmin|onlyAuthorized|require.*msg\.sender)', line):
#                     locations.append((i + 1, i + 1))
    
#     elif vuln_type == "Time Dependency":
#         # 查找 block.timestamp 或 now
#         for i, line in enumerate(lines):
#             if 'block.timestamp' in line or ' now' in line:
#                 locations.append((i + 1, i + 1))
    
#     elif vuln_type == "Uninitialized Storage Pointer":
#         # 查找存储指针声明
#         for i, line in enumerate(lines):
#             if re.search(r'\b(bytes|string|array)\s+\w+\s*[;=]', line):
#                 if 'storage' not in line and '= new' not in line:
#                     locations.append((i + 1, i + 1))
    
#     elif vuln_type == "Unencrypted Private Data":
#         # 查找 private 变量
#         for i, line in enumerate(lines):
#             if re.search(r'\bprivate\b', line):
#                 locations.append((i + 1, i + 1))
    
#     elif vuln_type == "Improper Use of Selfdestruct":
#         # 查找 selfdestruct
#         for i, line in enumerate(lines):
#             if 'selfdestruct' in line:
#                 locations.append((i + 1, i + 1))
    
#     elif vuln_type == "Unprotected Call/Transfer Functions":
#         # 查找转账函数
#         for i, line in enumerate(lines):
#             if re.search(r'\b(transfer|call|send)\s*\(', line):
#                 locations.append((i + 1, i + 1))
    
#     elif vuln_type == "Unpredictable Randomness":
#         # 查找随机数生成
#         for i, line in enumerate(lines):
#             if 'block.timestamp' in line or 'block.number' in line or 'blockhash' in line or 'block.difficulty' in line:
#                 locations.append((i + 1, i + 1))
    
#     elif vuln_type == "Invalid Proxy Contract":
#         # 查找 delegatecall
#         for i, line in enumerate(lines):
#             if 'delegatecall' in line:
#                 locations.append((i + 1, i + 1))
    
#     # 去重并排序
#     return sorted(set(locations))


# def llm_basic_vuln_check(source: str) -> Dict[str, str]:

#     # 10 种基础漏洞的中英文映射
#     vuln_types = {
#         "Reentrancy Attack": "重入攻击（Reentrancy Attack）",
#         "Integer Overflow and Underflow": "整数溢出与下溢（Integer Overflow and Underflow）",
#         "Access Control Issues": "访问控制问题（Access Control Issues）",
#         "Time Dependency": "时间依赖性（Time Dependency）",
#         "Uninitialized Storage Pointer": "未初始化的存储指针（Uninitialized Storage Pointer）",
#         "Unencrypted Private Data": "未加密的私有数据（Unencrypted Private Data）",
#         "Improper Use of Selfdestruct": "不当使用 Selfdestruct（Improper Use of Selfdestruct）",
#         "Unprotected Call/Transfer Functions": "不受保护的调用和转账函数（Unprotected Call/Transfer Functions）",
#         "Unpredictable Randomness": "不可预测的随机数生成（Unpredictable Randomness）",
#         "Invalid Proxy Contract": "无效的代理合约（Invalid Proxy Contract）",
#     }
    
#     prompt = (
#         "你是智能合约安全审计助手。请基于给定代码，判断下列 10 类基础漏洞是否存在：\n"
#         "1. Reentrancy Attack（重入攻击）\n"
#         "2. Integer Overflow and Underflow（整数溢出与下溢）\n"
#         "3. Access Control Issues（访问控制问题）\n"
#         "4. Time Dependency（时间依赖性）\n"
#         "5. Uninitialized Storage Pointer（未初始化的存储指针）\n"
#         "6. Unencrypted Private Data（未加密的私有数据）\n"
#         "7. Improper Use of Selfdestruct（不当使用 Selfdestruct）\n"
#         "8. Unprotected Call/Transfer Functions（不受保护的调用和转账函数）\n"
#         "9. Unpredictable Randomness（不可预测的随机数生成）\n"
#         "10. Invalid Proxy Contract（无效的代理合约）\n\n"
#         "请严格返回 JSON，键为上述英文漏洞名，值为 Yes/No 之一。仅输出 JSON。\n"
#         "代码：\n" + source
#     )

#     try:
#         resp = qwen3_max.invoke(prompt)
#         content = resp.content if hasattr(resp, "content") else str(resp)
#         json_text = content[content.find("{"):content.rfind("}") + 1]
#         return json.loads(json_text)
#     except Exception:
#         return {}


# def detect_first_deposit_pattern(source: str) -> Tuple[int, int] | None:
#     lines = source.splitlines()
#     start_idx = None
#     brace_depth = 0
#     in_func = False

#     for i, line in enumerate(lines):
#         if "function deposit" in line:
#             start_idx = i
#             in_func = True
#             brace_depth = line.count("{") - line.count("}")
#             continue
#         if in_func:
#             brace_depth += line.count("{") - line.count("}")
#             if brace_depth <= 0:
#                 end_idx = i
#                 block = "\n".join(lines[start_idx : end_idx + 1])
#                 if (
#                     "totalSupply" in block
#                     and "msg.value" in block
#                     and re.search(r"if\s*\(.*totalSupply\s*==\s*0", block)
#                     and re.search(r"totalSupply\s*=\s*msg\.value", block)
#                     and re.search(r"totalSupply\s*=\s*.*\+\s*msg\.value", block)
#                 ):
#                     return (start_idx + 1, end_idx + 1)
#                 break

#     return None


# def augment_scan_result_with_heuristics(scan_result: Dict, source: str, file_name: str) -> Dict:
#     results = scan_result.get("results", []) if isinstance(scan_result, dict) else []

#     loc = detect_first_deposit_pattern(source)
#     if not loc:
#         return scan_result

#     start_line, end_line = loc
#     if not any(r.get("code") == "first-deposit" for r in results):
#         results.append(
#             {
#                 "code": "first-deposit",
#                 "severity": "HIGH",
#                 "title": "MWE-204: Unsafe First Deposit",
#                 "description": "First depositor can break minting of shares or drain the liquidity of all users.",
#                 "recommendation": "When totalSupply() == 0, send the first min liquidity LP tokens to the zero address to enable share dilution.",
#                 "affectedFiles": [
#                     {
#                         "filePath": file_name,
#                         "range": {"start": {"line": start_line}, "end": {"line": end_line}},
#                         "highlights": [],
#                     }
#                 ],
#             }
#         )
#         scan_result["results"] = results
#     return scan_result


# def build_unified_report(
#     syntax_ok: bool,
#     scan_result: Dict,
#     fuzz_result: Dict,
#     llm_findings: Dict,
#     source: str,
#     prep_note: str,
#     source_file: str = "Unknown.sol",
#     gptscan_summary: Dict | None = None,
# ) -> str:
#     """生成统一的综合检测报告"""
    
#     def translate_content(text: str) -> str:
#         """翻译漏洞内容为中文，保留 MWE 代码"""
#         return VULNERABILITY_TRANSLATION.get(text, text)
    
#     # 10 种基础漏洞的中英文映射
#     vuln_cn_map = {
#         "Reentrancy Attack": "重入攻击（Reentrancy Attack）",
#         "Integer Overflow and Underflow": "整数溢出与下溢（Integer Overflow and Underflow）",
#         "Access Control Issues": "访问控制问题（Access Control Issues）",
#         "Time Dependency": "时间依赖性（Time Dependency）",
#         "Uninitialized Storage Pointer": "未初始化的存储指针（Uninitialized Storage Pointer）",
#         "Unencrypted Private Data": "未加密的私有数据（Unencrypted Private Data）",
#         "Improper Use of Selfdestruct": "不当使用 Selfdestruct（Improper Use of Selfdestruct）",
#         "Unprotected Call/Transfer Functions": "不受保护的调用和转账函数（Unprotected Call/Transfer Functions）",
#         "Unpredictable Randomness": "不可预测的随机数生成（Unpredictable Randomness）",
#         "Invalid Proxy Contract": "无效的代理合约（Invalid Proxy Contract）",
#     }
    
#     # LLM 漏洞的详细描述和修复建议
#     LLM_VULN_DETAILS = {
#         "Reentrancy Attack": {
#             "description": "合约在外部调用后仍可以被重入攻击。在发送 ETH 或调用外部函数时，需要检查状态更新的顺序。",
#             "recommendation": "遵循 Checks-Effects-Interactions 模式，先更新状态再进行外部调用，或使用重入守卫（Reentrancy Guard）。",
#             "locations": ["transfer/call", "外部调用", "状态修改"]
#         },
#         "Integer Overflow and Underflow": {
#             "description": "数值运算可能导致溢出或下溢。虽然 Solidity 0.8.0+ 有内置保护，但需要检查特殊情况。",
#             "recommendation": "使用 SafeMath 库或检查数学运算的边界条件，确保所有计算都在预期范围内。",
#             "locations": ["算术运算", "乘法/除法", "加法/减法"]
#         },
#         "Access Control Issues": {
#             "description": "关键函数缺少访问控制检查。任何地址都可以调用本应受限的函数。",
#             "recommendation": "添加访问控制修饰符（如 onlyOwner、onlyAdmin 等），限制函数调用权限。",
#             "locations": ["public/external 函数", "状态修改函数", "资金转移函数"]
#         },
#         "Time Dependency": {
#             "description": "代码依赖于区块时间戳（block.timestamp），可能被矿工操纵。",
#             "recommendation": "避免直接使用 block.timestamp 作为关键逻辑的唯一依据，考虑使用多个数据源或时间锁定机制。",
#             "locations": ["block.timestamp", "时间相关逻辑", "延迟计算"]
#         },
#         "Uninitialized Storage Pointer": {
#             "description": "存储指针未正确初始化，可能指向错误的存储位置。",
#             "recommendation": "确保所有引用存储的指针都正确初始化，避免隐式使用默认存储位置。",
#             "locations": ["存储变量声明", "引用类型", "数据结构"]
#         },
#         "Unencrypted Private Data": {
#             "description": "标记为 private 的数据实际上是公开可读的，因为区块链上的所有数据都是透明的。",
#             "recommendation": "不要依赖 private 关键字来保护敏感信息。如需加密，使用链下存储或 zk-proof 等技术。",
#             "locations": ["private 变量", "敏感数据", "密钥信息"]
#         },
#         "Improper Use of Selfdestruct": {
#             "description": "不当使用 selfdestruct 可能导致合约被摧毁或资金丢失。",
#             "recommendation": "谨慎使用 selfdestruct，确保有适当的授权检查和多签确认。考虑使用暂停机制而不是销毁。",
#             "locations": ["selfdestruct 调用", "销毁逻辑", "合约生命周期"]
#         },
#         "Unprotected Call/Transfer Functions": {
#             "description": "转账或调用函数缺少适当的检查和保护机制，可能导致资金丢失。",
#             "recommendation": "添加充分的检查（如余额验证、权限检查），使用低级调用时检查返回值，考虑使用 SafeTransfer。",
#             "locations": ["transfer/transferFrom", "call/delegatecall", "资金转移"]
#         },
#         "Unpredictable Randomness": {
#             "description": "使用不安全的随机数生成方法（如 block.timestamp、block.number）。",
#             "recommendation": "使用链外随机数预言机（如 Chainlink VRF）或其他安全的随机数来源，避免使用链内数据。",
#             "locations": ["block.timestamp", "block.number", "blockhash"]
#         },
#         "Invalid Proxy Contract": {
#             "description": "代理合约实现存在缺陷，可能导致升级失败或状态混乱。",
#             "recommendation": "使用经过审计的代理模式（如 UUPS 或 Transparent Proxy），确保初始化逻辑正确，验证升级兼容性。",
#             "locations": ["delegatecall", "storage layout", "代理升级"]
#         }
#     }
    
#     # 收集所有漏洞
#     all_vulns = []
#     highest_severity = "LOW"
    
#     # 从 GPTScan 收集漏洞
#     for r in (scan_result or {}).get("results", []):
#         # 翻译漏洞标题为"中文（MWE-XXX: 英文）"格式
#         title = r.get("title", "未知漏洞")
#         # 检查是否已经翻译过
#         translated_title = VULNERABILITY_TRANSLATION.get(title, title)
        
#         vuln_info = {
#             "type": "rule",
#             "title": translated_title,
#             "description": r.get("description", ""),
#             "recommendation": r.get("recommendation", ""),
#             "severity": r.get("severity", "LOW"),
#             "affectedFiles": r.get("affectedFiles", []),
#         }
#         all_vulns.append(vuln_info)
#         if r.get("severity") == "HIGH":
#             highest_severity = "HIGH"
#         elif r.get("severity") == "MEDIUM" and highest_severity != "HIGH":
#             highest_severity = "MEDIUM"
    
#     # 从 LLM 收集漏洞
#     llm_hits = [k for k, v in llm_findings.items() if v.lower() == "yes"] if llm_findings else []
#     for hit in llm_hits:
#         # 获取该漏洞的详细信息
#         details = LLM_VULN_DETAILS.get(hit, {})
        
#         # 分析该漏洞在源代码中的位置
#         locations = analyze_vulnerability_locations(source, hit)
#         affected_files = []
#         if locations:
#             for start_line, end_line in locations[:3]:  # 只显示前3个位置
#                 affected_files.append({
#                     "filePath": source_file if source_file else "Unknown.sol",
#                     "range": {
#                         "start": {"line": start_line},
#                         "end": {"line": end_line}
#                     }
#                 })
        
#         vuln_info = {
#             "type": "llm",
#             "title": vuln_cn_map.get(hit, hit),
#             "description": details.get("description", f"检测到 {vuln_cn_map.get(hit, hit)} 风险"),
#             "recommendation": details.get("recommendation", "请结合代码逻辑进行人工审计确认"),
#             "severity": "MEDIUM",
#             "affectedFiles": affected_files,  # 使用检测到的位置
#             "llm_locations": details.get("locations", []),  # 保留潜在位置提示作为备用
#         }
#         all_vulns.append(vuln_info)
#         if highest_severity != "HIGH":
#             highest_severity = "MEDIUM"
    
#     # 生成报告
#     parts = ["### 漏洞检测综合报告"]
    
#     # 阶段一状态
#     parts.append("")
#     parts.append("[阶段一：语法检查]")
#     if syntax_ok:
#         parts.append("✅ 语法检查通过，无语法错误")
#     else:
#         parts.append("❌ 语法检查失败")
    
#     # 阶段二状态
#     parts.append("")
#     parts.append("[阶段二：规则检测]")
#     scan_status = (scan_result or {}).get("status")
#     scan_message = (scan_result or {}).get("message") or (scan_result or {}).get("error")
#     if scan_status in ("error", "failed", "timeout"):
#         msg = f"：{scan_message}" if scan_message else ""
#         parts.append(f"⚠️  规则检测异常{msg}")
#     else:
#         gptscan_count = len([r for r in (scan_result or {}).get("results", [])])
#         if gptscan_count > 0:
#             # 统计不同严重程度的漏洞
#             high_count = len([r for r in (scan_result or {}).get("results", []) if r.get("severity") == "HIGH"])
#             medium_count = len([r for r in (scan_result or {}).get("results", []) if r.get("severity") == "MEDIUM"])
#             low_count = len([r for r in (scan_result or {}).get("results", []) if r.get("severity") == "LOW"])
            
#             parts.append(f"⚠️  规则检测完成，发现 {gptscan_count} 个漏洞")
#             severity_str = []
#             if high_count > 0:
#                 severity_str.append(f"🔴 HIGH: {high_count}")
#             if medium_count > 0:
#                 severity_str.append(f"🟡 MEDIUM: {medium_count}")
#             if low_count > 0:
#                 severity_str.append(f"🟢 LOW: {low_count}")
#             if severity_str:
#                 parts.append(f"   等级分布：{' | '.join(severity_str)}")
#         else:
#             parts.append("✅ 规则检测完成，未发现漏洞")
#     # 综合报告阶段二保持简洁，不展示执行摘要与触发片段
    
#     # 阶段三状态（模糊测试）
#     parts.append("")
#     parts.append("[阶段三：模糊测试]")
#     if fuzz_result.get("status") == "success":
#         failed_cases = (
#             fuzz_result.get("失败用例")
#             or fuzz_result.get("failed_cases")
#             or []
#         )
#         # 兼容旧版 payload（test_results）
#         test_results = fuzz_result.get("test_results", {}) if isinstance(fuzz_result.get("test_results"), dict) else {}
#         if failed_cases:
#             vuln_types = []
#             for case in failed_cases:
#                 if isinstance(case, dict):
#                     vt = case.get("漏洞类型") or case.get("vuln_type")
#                     if vt and vt not in vuln_types:
#                         vuln_types.append(vt)
#             parts.append(f"⚠️  模糊测试完成，发现 {len(vuln_types)} 个潜在漏洞")
#             if vuln_types:
#                 parts.append("   漏洞类型：" + "、".join(vuln_types))
#         else:
#             # 旧版：基于 test_results 的 failed 统计
#             failed = int(test_results.get("failed", 0) or 0)
#             vulns_found = test_results.get("vulnerabilities_found", []) or []
#             if failed > 0:
#                 parts.append(f"⚠️  模糊测试完成，发现 {len(vulns_found)} 个潜在漏洞")
#                 if vulns_found:
#                     parts.append("   漏洞类型：" + "、".join(vulns_found))
#             else:
#                 parts.append("✅ 模糊测试完成，未发现漏洞")
#     else:
#         status = fuzz_result.get("status", "unknown")
#         if status == "timeout":
#             parts.append("⚠️  模糊测试超时")
#         elif status == "error":
#             parts.append("⚠️  模糊测试异常")
#         else:
#             parts.append("⚠️  模糊测试未执行")
    
#     # 阶段四状态（LLM检测）
#     parts.append("")
#     parts.append("[阶段四：基础漏洞检测]")
#     if llm_hits:
#         parts.append(f"⚠️  检测完成，发现 {len(llm_hits)} 个潜在风险")
#     else:
#         parts.append("✅ 检测完成，未发现风险")
    
#     # 综合结果
#     parts.append("")
#     parts.append("---")
#     parts.append("")
    
#     # 汇总统计
#     total_vulns = len(all_vulns)
#     high_vulns = len([v for v in all_vulns if v.get("severity") == "HIGH"])
#     medium_vulns = len([v for v in all_vulns if v.get("severity") == "MEDIUM"])
#     low_vulns = len([v for v in all_vulns if v.get("severity") == "LOW"])
    
#     # 添加模糊测试发现的漏洞
#     fuzz_vulns = []
#     if fuzz_result.get("status") == "success":
#         failed_cases = (
#             fuzz_result.get("失败用例")
#             or fuzz_result.get("failed_cases")
#             or []
#         )

#         if failed_cases:
#             # 新版：从失败用例聚合漏洞类型
#             by_type: Dict[str, Dict[str, object]] = {}
#             for case in failed_cases:
#                 if not isinstance(case, dict):
#                     continue
#                 vuln_type = case.get("漏洞类型") or case.get("vuln_type")
#                 if not vuln_type:
#                     continue
#                 entry = by_type.setdefault(
#                     vuln_type,
#                     {"test_names": [], "runs": 0, "description": ""},
#                 )
#                 test_name = case.get("用例名") or case.get("test_name")
#                 if test_name and test_name not in entry["test_names"]:
#                     entry["test_names"].append(test_name)
#                 runs = case.get("执行次数") or case.get("runs") or 0
#                 try:
#                     entry["runs"] = max(int(entry["runs"]), int(runs))
#                 except Exception:
#                     pass
#                 # 仅保留第一条反例信息用于内部参考（报告默认不展示）
#                 if not entry.get("description"):
#                     entry["description"] = case.get("原因") or case.get("reason") or ""

#             for vuln_name, details in by_type.items():
#                 en_name = FUZZ_VULN_TYPE_MAP.get(vuln_name, vuln_name)
#                 title = f"{vuln_name}（{en_name}）"
#                 fuzz_vuln_info = {
#                     "type": "fuzz",
#                     "title": title,
#                     "description": details.get("description", ""),
#                     "severity": "HIGH",
#                     "test_names": details.get("test_names", []),
#                     "runs": details.get("runs", 0),
#                 }
#                 fuzz_vulns.append(fuzz_vuln_info)
#         else:
#             # 兼容旧版 payload（test_results）
#             test_results = fuzz_result.get("test_results", {})
#             vulns_found = test_results.get("vulnerabilities_found", [])
#             vuln_details = test_results.get("vulnerability_details", {})

#             for vuln_name in vulns_found:
#                 details = vuln_details.get(vuln_name, {})
#                 fail_desc = details.get("description", "")
#                 test_names = details.get("test_names", [])
#                 runs = details.get("runs", 0)

#                 en_name = FUZZ_VULN_TYPE_MAP.get(vuln_name, vuln_name)
#                 title = f"{vuln_name}（{en_name}）"

#                 fuzz_vuln_info = {
#                     "type": "fuzz",
#                     "title": title,
#                     "description": fail_desc,
#                     "severity": "HIGH",
#                     "test_names": test_names,
#                     "runs": runs,
#                 }
#                 fuzz_vulns.append(fuzz_vuln_info)
    
#     all_vulns.extend(fuzz_vulns)
#     total_vulns = len(all_vulns)
#     high_vulns = len([v for v in all_vulns if v.get("severity") == "HIGH"])
#     medium_vulns = len([v for v in all_vulns if v.get("severity") == "MEDIUM"])
#     low_vulns = len([v for v in all_vulns if v.get("severity") == "LOW"])

#     # Recompute overall highest severity after fuzz vulnerabilities are included.
#     if high_vulns > 0:
#         highest_severity = "HIGH"
#     elif medium_vulns > 0:
#         highest_severity = "MEDIUM"
#     else:
#         highest_severity = "LOW"
    
#     parts.append(f"## 检测统计")
#     parts.append(f"- 发现漏洞总数：**{total_vulns}**")
#     if total_vulns > 0:
#         parts.append(f"- 风险分布：🔴 HIGH: {high_vulns} | 🟡 MEDIUM: {medium_vulns} | 🟢 LOW: {low_vulns}")
#         parts.append(f"- 总体风险等级：**{highest_severity}**")
    
#     if all_vulns:
#         parts.append("")
#         parts.append("### 详细漏洞信息")
#         parts.append("")
        
#         for idx, vuln in enumerate(all_vulns, 1):
#             severity_icon = {"HIGH": "🔴", "MEDIUM": "🟡", "LOW": "🟢"}.get(vuln.get("severity"), "⚪")
#             parts.append(f"{idx}. **{vuln['title']}** {severity_icon} [{vuln.get('severity', 'UNKNOWN')}]")
            
#             # 只对非模糊测试漏洞显示description
#             if vuln.get('description') and vuln.get('type') != 'fuzz':
#                 parts.append(f"   - 说明：{translate_content(vuln['description'])}")
            
#             # GPTScan 漏洞：显示精确位置
#             if vuln.get('affectedFiles'):
#                 locs = []
#                 for af in vuln['affectedFiles']:
#                     path = Path(af.get("filePath", ""))
#                     start = af.get("range", {}).get("start", {}).get("line")
#                     end = af.get("range", {}).get("end", {}).get("line")
#                     if start and end:
#                         locs.append(f"{path.name} 第 {start}–{end} 行")
#                 if locs:
#                     parts.append(f"   - 位置：{'; '.join(locs)}")
            
#             # LLM 漏洞：显示潜在位置提示
#             if vuln.get('llm_locations') and vuln.get('type') == 'llm':
#                 locations_hint = "、".join(vuln['llm_locations'])
#                 parts.append(f"   - 潜在位置：{locations_hint}")
            
#             # 模糊测试漏洞：只显示来源、漏洞说明、潜在位置、执行次数
#             if vuln.get('type') == 'fuzz':
#                 parts.append(f"   - 来源：Foundry 模糊测试")
                
#                 # 显示预定义的漏洞说明
#                 vuln_type = vuln.get('title', '').split("（")[0]  # 提取中文部分
#                 description = FUZZ_VULN_DESCRIPTIONS.get(vuln_type, "")
#                 if description:
#                     parts.append(f"   - 漏洞说明：{description}")
                
#                 # 显示潜在位置
#                 if "零地址" in vuln_type:
#                     parts.append(f"   - 潜在位置：转账函数、授权函数、铸造销毁函数")
#                 elif "未授权" in vuln_type:
#                     parts.append(f"   - 潜在位置：访问控制修饰符、权限检查")
#                 elif "不变量" in vuln_type:
#                     parts.append(f"   - 潜在位置：状态修改逻辑、余额计算")
#                 elif "溢出" in vuln_type:
#                     parts.append(f"   - 潜在位置：算术运算操作")
#                 elif "重入" in vuln_type:
#                     parts.append(f"   - 潜在位置：外部函数调用、状态修改")
#                 elif "滑点" in vuln_type:
#                     parts.append(f"   - 潜在位置：交换函数、输出检查")
#                 else:
#                     parts.append(f"   - 潜在位置：合约中的关键操作")
                
#                 # 显示执行次数
#                 runs = vuln.get('runs', 0)
#                 parts.append(f"   - 执行次数：{runs} 次")
            
#             if vuln.get("type") == "rule" and gptscan_summary:
#                 snippets = gptscan_summary.get("code_snippets", [])
#                 if snippets:
#                     _, snippet = snippets[0]
#                     if snippet:
#                         lines = [ln.strip() for ln in snippet.splitlines() if ln.strip()]
#                         snippet_preview = " / ".join(lines[:3])
#                         if snippet_preview:
#                             parts.append(f"   - 触发片段：{snippet_preview}")
#             elif vuln.get("type") == "rule" and vuln.get("affectedFiles"):
#                 # If we didn't keep GPTScan stdout (to reduce context), reconstruct a short
#                 # snippet from the source using the first affected range.
#                 try:
#                     af0 = (vuln.get("affectedFiles") or [])[0] or {}
#                     start = af0.get("range", {}).get("start", {}).get("line")
#                     end = af0.get("range", {}).get("end", {}).get("line")
#                     if start and end and isinstance(start, int) and isinstance(end, int):
#                         src_lines = source.splitlines()
#                         start_i = max(0, start - 1)
#                         end_i = min(len(src_lines), end)
#                         snippet_lines = [ln.strip() for ln in src_lines[start_i:end_i] if ln.strip()]
#                         snippet_preview = " / ".join(snippet_lines[:3])
#                         if snippet_preview:
#                             parts.append(f"   - 触发片段：{snippet_preview}")
#                 except Exception:
#                     pass
#             if vuln.get('recommendation'):
#                 parts.append(f"   - 建议：{translate_content(vuln['recommendation'])}")
#             parts.append("")
#     else:
#         parts.append("## 风险等级：无")
#         parts.append("")
#         parts.append("✅ 检测完成，未发现明确安全风险")
#         parts.append("")
#         parts.append("建议：")
#         parts.append("- 补充关键事件日志")
#         parts.append("- 完善访问控制与参数校验")
#         parts.append("- 在资金转移时加入重入防护")
    
#     # 添加脚注信息
#     parts.append("")
#     parts.append("---")
#     if prep_note:
#         parts.append(f"📝 **预处理说明**：{prep_note}")
#     parts.append(f"📊 **报告生成时间**：{datetime.now().strftime('%Y-%m-%d')}")
    
#     return "\n".join(parts)

from __future__ import annotations
import asyncio
import json
import shlex
import subprocess
import tempfile
from pathlib import Path
from typing import ClassVar, Dict, List, Tuple
import re
from datetime import datetime
from dataclasses import dataclass

from langchain_core.callbacks.manager import adispatch_custom_event
from crypto_agent_infra.llm.completion.qwen import qwen3_max
from pydantic import BaseModel, Field
from langchain_core.tools import BaseTool


# 漏洞内容中英文翻译映射
VULNERABILITY_TRANSLATION = {
    "MWE-200: Insecure LP Token Value Calculation": "不安全的 LP 代币价值计算（MWE-200: Insecure LP Token Value Calculation）",
    "Liquidity token value/price can be manipulated to cause flashloan attacks.": 
        "流动性代币的价值/价格可能被操纵，导致闪电贷攻击。",
    "Do not use AMM pool or custom liquidity calculation to caculate LP token value/price.": 
        "不要使用 AMM 池或自定义流动性计算来计算 LP 代币的价值/价格。",
    
    "MWE-201: Insecure Vote Calculation": "不安全的投票计算（MWE-201: Insecure Vote Calculation）",
    "Calculating vote amount can be manipulated to cause flashloan attacks.": 
        "投票数量计算可能被操纵，导致闪电贷攻击。",
    "In vote calculation, add a check for tokens that may come from a flash loan.": 
        "在投票计算中，添加对可能来自闪电贷的代币的检查。",
    
    "MWE-202: Insecure Token Buying Behavior": "不安全的代币购买行为（MWE-202: Insecure Token Buying Behavior）",
    "Buying tokens via swap or AMM can be manipulated to cause sandwich attacks.": 
        "通过交换或 AMM 购买代币可能被操纵，导致夹心攻击。",
    "Do not use swap or AMM to buy tokens.": 
        "不要使用交换或 AMM 来购买代币。",
    
    "MWE-203: Approval Not Revoked": "授权未撤销（MWE-203: Approval Not Revoked）",
    "Approval is not revoked or reset after the code functionality finishes.": 
        "代码功能完成后，授权未被撤销或重置。",
    "Try to remove the approval after the code finishes its job.": 
        "尝试在代码完成其工作后删除授权。",
    
    "MWE-204: Unsafe First Deposit": "不安全的首次存款（MWE-204: Unsafe First Deposit）",
    "First depositor can break minting of shares or drain the liquidity of all users.": 
        "首个存款者可以破坏份额的铸造或耗尽所有用户的流动性。",
    "When totalSupply() == 0, send the first min liquidity LP tokens to the zero address to enable share dilution.": 
        "当 totalSupply() == 0 时，将首批最低流动性 LP 代币发送到零地址以启用份额稀释。",
    
    "MWE-205: Front Running": "前置交易（MWE-205: Front Running）",
    "Users are required to transfer assets in advance and minting token/liquidity/earning thus could be frontrun.": 
        "用户需要提前转移资产，铸造代币/流动性/收益，因此可能被前置交易。",
    "Put asset transfering and token minting in the same function to keep atomicity.": 
        "将资产转移和代币铸造放在同一个函数中以保持原子性。",
    
    "MWE-206: No Slippage Limit Check": "无滑点限制检查（MWE-206: No Slippage Limit Check）",
    "No slippage limit check was performed to prevent sandwich attacks.": 
        "未执行滑点限制检查来防止夹心攻击。",
    "Add slippage limit check when do liquidity-related operations.": 
        "在进行流动性相关操作时添加滑点限制检查。",
    
    "MWE-207: Unauthorized Transfer": "未授权转账（MWE-207: Unauthorized Transfer）",
    "The contract allows transferring tokens from an address different from the message sender without checking the approval of the address owner.": 
        "合约允许从不同于消息发送者的地址转移代币，而无需检查地址所有者的授权。",
    "Check the business logic about the transfer and add the approval check if necessary.": 
        "检查关于转账的业务逻辑，如有必要添加授权检查。",
    
    "MWE-208: Wrong Order for Checkpoint": "检查点顺序错误（MWE-208: Wrong Order for Checkpoint）",
    "Invoking user checkpoint should be executed before calculating new balance, share, stake, loan or fee.": 
        "调用用户检查点应该在计算新的余额、份额、质押、贷款或费用之前执行。",
    "Check the business logic and move the statements about invoking user checkpoint forward.": 
        "检查业务逻辑，将关于调用用户检查点的语句向前移动。",
    
    "MWE-209: Wrong Order for Interest or ExchangeRate": "利息或汇率顺序错误（MWE-209: Wrong Order for Interest or ExchangeRate）",
    "Update of interest or exchange rate should be executed before calculating new balance, share, stake, loan or fee.": 
        "利息或汇率的更新应该在计算新的余额、份额、质押、贷款或费用之前执行。",
    "Check the business logic and move the statements about updating exchange rate or interest forward.": 
        "检查业务逻辑，将关于更新汇率或利息的语句向前移动。",
}

# 模糊测试漏洞类型中英文映射
FUZZ_VULN_TYPE_MAP = {
    "零地址检查缺失": "Zero Address Check Missing",
    "不变量违反": "Invariant Violation",
    "未授权操作": "Unauthorized Operation",
    "整数溢出/下溢": "Integer Overflow/Underflow",
    "重入攻击": "Reentrancy Attack",
    "访问控制": "Access Control",
    "滑点保护缺失": "Slippage Protection Missing",
}

# 预定义的漏洞说明
FUZZ_VULN_DESCRIPTIONS = {
    "零地址检查缺失": "用户可能使用零地址进行转账、授权或铸造操作，导致资金或权限的丢失。",
    "不变量违反": "合约的不变量遭到破坏，例如ERC20合约中余额总和不等于总供应量。",
    "未授权操作": "关键函数缺少访问控制，允许未授权的用户执行敏感操作，如铸造、销毁或转账。",
    "整数溢出/下溢": "算术运算中发生整数溢出或下溢，导致数值计算错误。",
    "重入攻击": "外部函数调用允许在合约执行完成前重新进入，可能导致资金盗取或状态损坏。",
    "访问控制": "关键函数缺少适当的访问控制修饰符，允许任何地址调用受限函数。",
    "滑点保护缺失": "交换操作缺少滑点保护或最小输出检查，允许前置运行攻击。",
}


def summarize_gptscan_process(log_text: str) -> Dict[str, list]:
    steps = []
    code_snippets: List[Tuple[str, str]] = []

    if "Loaded" in log_text and "rules" in log_text:
        steps.append("加载规则库（YAML 规则）并初始化规则引擎")

    if "CryticCompile" in log_text or "solc" in log_text:
        steps.append("静态分析阶段：使用 solc/cryitc-compile 编译源码并生成中间表示")

    if "Multiple Choice" in log_text or "Single Choice" in log_text:
        steps.append("规则驱动的语义检测：触发规则场景并进行语义判定")

    if "Scan Results" in log_text or "Summary" in log_text:
        steps.append("汇总检测结果与统计信息")

    if not steps:
        steps.append("执行扫描流程（未捕获到明确阶段信息）")

    if "Code:" in log_text:
        lines = log_text.splitlines()
        current_title = "触发片段"
        capture = False
        buf: List[str] = []

        def flush_block():
            nonlocal buf, current_title
            if buf:
                code_snippets.append((current_title, "\n".join(buf)))
                buf = []

        for line in lines:
            stripped = line.strip()
            if "Choice Scenario" in stripped:
                flush_block()
                current_title = stripped.strip("╭╮─ ")
                continue
            if stripped.startswith("│ Knowledge:"):
                continue
            if stripped.startswith("│ Code:"):
                capture = True
                continue
            if stripped.startswith("╰") or stripped.startswith("╭"):
                if capture:
                    flush_block()
                    capture = False
                continue
            if capture:
                cleaned = stripped.strip("│ ")
                if cleaned:
                    buf.append(cleaned)

        flush_block()

    return {"steps": steps, "code_snippets": code_snippets}


def prepare_source(raw_text: str) -> Tuple[str, str]:
    text = raw_text
    # Extract from pragma or contract keyword if present
    pragma_idx = text.find("pragma solidity")
    contract_idx = text.find("contract ")
    start_idx = -1
    if pragma_idx != -1:
        start_idx = pragma_idx
    elif contract_idx != -1:
        start_idx = contract_idx

    code = text[start_idx:] if start_idx != -1 else text
    code = code.strip()

    note = ""
    if "pragma solidity" not in code:
        note = "输入为片段，已自动补充 pragma"
        code = "// SPDX-License-Identifier: UNLICENSED\npragma solidity ^0.8.0;\n\n" + code

    if "contract " not in code:
        note = (note + "；" if note else "") + "已自动包装为临时合约"
        code = "// SPDX-License-Identifier: UNLICENSED\npragma solidity ^0.8.0;\n\ncontract TempContract {\n" + code + "\n}\n"

    return code, note


def syntax_check_with_docker(source_code: str) -> Dict[str, str]:
    tmp_dir = tempfile.TemporaryDirectory()
    src = Path(tmp_dir.name)
    sol_file = src / "Contract.sol"
    sol_file.write_text(source_code, encoding="utf-8")

    # Prefer Daytona sandbox (snapshot: bc-toolbox-v1-built) when available.
    try:
        from crypto_agent_domain.bc.daytona_toolbox import (
            exec_in_sandbox,
            get_or_create_toolbox_sandbox,
            new_remote_job_dir,
            upload_file,
            use_daytona as _use_daytona,
        )

        if _use_daytona():
            sandbox = get_or_create_toolbox_sandbox()
            remote_job = new_remote_job_dir("solc")
            remote_sol = f"{remote_job}/Contract.sol"
            upload_file(sandbox, local_path=sol_file, remote_path=remote_sol)

            # `--ast-compact-json` can be very large; discard stdout on success.
            cmd = f"sh -lc {shlex.quote(f'solc {shlex.quote(remote_sol)} --ast-compact-json 1>/dev/null')}"
            result = exec_in_sandbox(sandbox, cmd, timeout=60)
            if result.exit_code != 0 or "Error:" in (result.output or ""):
                tmp_dir.cleanup()
                return {"ok": "false", "message": (result.output or "solc 返回错误")[:4000]}
            tmp_dir.cleanup()
            return {"ok": "true", "message": ""}
    except Exception:
        pass

    cmd = [
        "docker",
        "run",
        "--rm",
        "--entrypoint",
        "solc",
        "-v",
        f"{src}:/workspace/source:ro",
        "gptscan-qwen",
        "/workspace/source/Contract.sol",
        "--ast-compact-json",
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    tmp_dir.cleanup()

    stderr = result.stderr.strip()
    if result.returncode != 0 or "Error:" in stderr:
        return {"ok": "false", "message": stderr or "solc 返回错误"}
    return {"ok": "true", "message": ""}


class PreprocessSolidityInput(BaseModel):
    raw_text: str = Field(..., description="用户输入的原始文本（可包含提示语 + Solidity 源码）")
    source_filename: str | None = Field(
        None, description="可选：用户传入的原始文件名（用于报告展示）"
    )


class PreprocessSolidityTool(BaseTool):
    name: ClassVar[str] = "preprocess_solidity_source"
    description: ClassVar[str] = (
        "预处理用户输入，提取/补全 Solidity 源码，并返回合约元信息与推荐文件名"
    )
    args_schema: ClassVar[type[PreprocessSolidityInput]] = PreprocessSolidityInput

    def _run(self, raw_text: str, source_filename: str | None = None) -> str:
        prepared_source, prep_note = prepare_source(raw_text)

        contract_match = re.search(r"\bcontract\s+(\w+)", prepared_source)
        contract_name = contract_match.group(1) if contract_match else "Unknown"
        pragma_match = re.search(r"pragma\s+solidity\s+([^;]+);", prepared_source)
        pragma_version = pragma_match.group(1).strip() if pragma_match else "未知"
        contract_count = len(re.findall(r"\bcontract\s+\w+", prepared_source))
        recommended_filename = (
            f"{contract_name}.sol" if contract_match else "Contract.sol"
        )

        payload = {
            "prepared_source": prepared_source,
            "prep_note": prep_note,
            "contract_name": contract_name,
            "pragma_version": pragma_version,
            "contract_count": contract_count,
            "source_length": len(prepared_source),
            "line_count": prepared_source.count("\n") + 1,
            "source_filename": source_filename or recommended_filename,
            "recommended_filename": recommended_filename,
        }
        return json.dumps(payload, ensure_ascii=False)

    async def _arun(self, *args, **kwargs):
        return await asyncio.to_thread(self._run, *args, **kwargs)


class SyntaxCheckInput(BaseModel):
    source_code: str = Field(..., description="Solidity 源码字符串（预处理后的完整源码）")


class SyntaxCheckDockerTool(BaseTool):
    name: ClassVar[str] = "syntax_check_docker"
    description: ClassVar[str] = (
        "使用 Docker 中的 solc 对 Solidity 源码进行语法检查，返回 {ok,message}"
    )
    args_schema: ClassVar[type[SyntaxCheckInput]] = SyntaxCheckInput

    def _run(self, source_code: str) -> str:
        return json.dumps(syntax_check_with_docker(source_code), ensure_ascii=False)

    async def _arun(self, *args, **kwargs):
        source_code = kwargs.get("source_code")
        if not isinstance(source_code, str) and args:
            candidate = args[0]
            if isinstance(candidate, str):
                source_code = candidate
        if not isinstance(source_code, str):
            return await asyncio.to_thread(self._run, *args, **kwargs)

        raw = await asyncio.to_thread(self._run, *args, **kwargs)
        try:
            payload = json.loads(raw) if isinstance(raw, str) else {}
        except Exception:
            payload = {}

        ok_value = payload.get("ok")
        ok = False
        if isinstance(ok_value, bool):
            ok = ok_value
        elif isinstance(ok_value, str):
            ok = ok_value.strip().lower() in {"true", "1", "yes", "y"}

        if ok:
            return raw

        # Syntax check failed: close <thinking> and stream a user-facing error report so
        # the frontend chat area can display it (instead of only the think panel).
        message = payload.get("message")
        message_text = message if isinstance(message, str) else str(message or "")

        report = build_syntax_error_report_for_user(
            source_code=source_code,
            solc_message=message_text,
        )

        dispatched = False
        try:
            @dataclass
            class _CustomContentEventData:
                content: str

            await adispatch_custom_event("thinking::ending", {})
            await adispatch_custom_event(
                "content::custom", {"chunk": _CustomContentEventData(content=report)}
            )
            dispatched = True
        except Exception:
            dispatched = False

        # Keep returning the original JSON so the agent can still follow its
        # "stop on syntax failure" logic. The custom report is streamed separately.
        return raw


def build_syntax_error_report_for_user(*, source_code: str, solc_message: str) -> str:
    """
    Build a user-facing markdown report for Solidity syntax/compile errors.

    This is used when the toolchain fails early (syntax stage), so users can still
    see the actual error and actionable fix suggestions in the chat area.
    """
    err = (solc_message or "").strip()
    if len(err) > 3500:
        err = err[:3500] + "\n...(truncated)..."

    line_no = None
    col_no = None
    try:
        m = re.search(r"(?:^|\\s)(?:-->\\s*)?[^\\s:]*\\.sol:(\\d+):(\\d+)", err)
        if m:
            line_no = int(m.group(1))
            col_no = int(m.group(2))
    except Exception:
        line_no = None
        col_no = None

    lines = (source_code or "").splitlines()
    snippet = ""
    if line_no is not None and 1 <= line_no <= len(lines):
        start = max(1, line_no - 2)
        end = min(len(lines), line_no + 2)
        numbered: list[str] = []
        for i in range(start, end + 1):
            numbered.append(f"{i:>4} | {lines[i - 1]}")
            if i == line_no and col_no is not None and col_no > 0:
                caret_pos = 7 + min(len(lines[i - 1]), max(col_no - 1, 0))
                numbered.append(" " * caret_pos + "^")
        snippet = "\n".join(numbered).rstrip()

    suggestions: list[str] = []
    low = err.lower()

    if "parsererror" in low:
        suggestions.append("这通常是标点/括号/关键字拼写问题：优先检查报错行附近是否缺少 `;`、`,`、`)`、`}` 等。")
    if "expected ';'" in low or "expected ;" in low:
        suggestions.append("检查该行末尾是否缺少分号 `;`（例如变量声明、赋值语句、emit、return 等）。")
    if "expected '}'" in low or "expected }" in low:
        suggestions.append("检查花括号 `{}` 是否成对闭合（函数/合约/if/for/while 块）。")
    if "expected ')'" in low or "expected )" in low:
        suggestions.append("检查小括号 `()` 是否闭合（函数参数、条件表达式、类型转换等）。")
    if "undeclared identifier" in low or "identifier not found" in low:
        suggestions.append("检查标识符是否拼写错误/作用域不对；若依赖外部库，请确认已提供完整依赖或把依赖合并为单文件。")
    if "source file requires different compiler version" in low or "pragma" in low and "compiler" in low:
        suggestions.append("检查 `pragma solidity` 与实际 `solc` 版本是否匹配；必要时调整 pragma 或切换编译器版本。")
    if "source \"" in low and "not found" in low:
        suggestions.append("看起来存在 `import` 依赖缺失：请提供可编译的工程结构/依赖，或将依赖内联到同一文件后再检测。")

    if not suggestions:
        suggestions.append("请重点查看报错行上下 3~5 行，修正缺失的符号/括号/关键字后重新提交。")

    suggestions.append("如果你输入的是“片段代码”，系统可能已自动补充 `pragma` 或临时合约外壳；行号以预处理后的源码为准。")

    parts = [
        "### 语法检查失败（已终止后续漏洞检测）",
        "",
        "我在 `solc` 编译阶段发现语法/编译错误，因此后续规则检测与模糊测试未执行。",
        "",
        "**错误信息（solc 输出）**",
        "```text",
        err or "(no error output)",
        "```",
    ]

    if snippet:
        parts.extend(
            [
                "",
                "**定位片段（预处理后的源码）**",
                "```solidity",
                snippet,
                "```",
            ]
        )

    parts.extend(
        [
            "",
            "**修复建议**",
            "\n".join([f"- {s}" for s in suggestions]),
        ]
    )

    return "\n".join(parts).strip()


class LLMBasicVulnCheckInput(BaseModel):
    source_code: str = Field(..., description="Solidity 源码字符串（预处理后的完整源码）")


class LLMBasicVulnCheckTool(BaseTool):
    name: ClassVar[str] = "llm_basic_vuln_check"
    description: ClassVar[str] = "调用 LLM 对 10 种基础漏洞类型做 Yes/No 判断，返回 JSON 字典"
    args_schema: ClassVar[type[LLMBasicVulnCheckInput]] = LLMBasicVulnCheckInput

    def _run(self, source_code: str) -> str:
        return json.dumps(llm_basic_vuln_check(source_code), ensure_ascii=False)

    async def _arun(self, *args, **kwargs):
        return await asyncio.to_thread(self._run, *args, **kwargs)


class BuildUnifiedReportInput(BaseModel):
    syntax_ok: bool = Field(..., description="语法检查是否通过")
    scan_result: Dict = Field(..., description="GPTScan 的 result 字段（字典）")
    fuzz_result: Dict = Field(..., description="FuzzTest 的返回 payload（字典）")
    llm_findings: Dict = Field(..., description="LLM 基础漏洞检查返回（字典）")
    source_code: str = Field(..., description="预处理后的完整 Solidity 源码")
    prep_note: str = Field("", description="预处理备注（可为空）")
    source_file: str = Field("Contract.sol", description="源文件名（用于报告展示）")
    gptscan_log: str | None = Field(
        None, description="可选：GPTScan stdout 日志文本（用于生成执行摘要/触发片段）"
    )


class BuildUnifiedReportTool(BaseTool):
    name: ClassVar[str] = "build_unified_report"
    description: ClassVar[str] = "基于各阶段结果生成统一的综合检测报告（Markdown 文本）"
    args_schema: ClassVar[type[BuildUnifiedReportInput]] = BuildUnifiedReportInput
    # The unified report is the final user-facing artifact; returning directly avoids an extra
    # LLM turn that can time out when the context is large.
    return_direct: ClassVar[bool] = True

    def _run(
        self,
        syntax_ok: bool,
        scan_result: Dict,
        fuzz_result: Dict,
        llm_findings: Dict,
        source_code: str,
        prep_note: str = "",
        source_file: str = "Contract.sol",
        gptscan_log: str | None = None,
    ) -> str:
        def _normalize_scan_result(value: object) -> Dict:
            """
            Normalize GPTScan payload shape.

            Depending on whether `return_logs` is enabled, GPTScan tool may return:
              - {"version": "...", "success": true, "results": [...]}
              - {"exit_code": 0, "log": "...", "stderr": "", "result": {...}}
              - {"status": "error", "message": "...", "results": []}
            The report builder expects vulnerabilities at top-level `results`.
            """
            if value is None:
                return {}
            if isinstance(value, str):
                try:
                    value = json.loads(value)
                except Exception:
                    return {}
            if not isinstance(value, dict):
                return {}
            if isinstance(value.get("result"), dict):
                value = value["result"]
            # Provide a `status` field for consistent stage-2 display.
            if "status" not in value and "success" in value:
                try:
                    ok = bool(value.get("success"))
                    value = dict(value)
                    value["status"] = "success" if ok else "failed"
                except Exception:
                    pass
            return value

        def _normalize_fuzz_result(value: object) -> Dict:
            """
            Normalize fuzz payload shape.

            In some traces the agent passes `test_results` directly instead of the full
            fuzz payload, which makes the report think fuzz wasn't executed (because
            `status` is missing). Accept both shapes:
              - {"status": "...", "test_results": {...}}
              - {"total_tests": ..., "failed": ..., "vulnerabilities_found": ...}
            """

            if value is None:
                return {"status": "unknown", "test_results": {}}

            if isinstance(value, str):
                try:
                    value = json.loads(value)
                except Exception:
                    return {"status": "unknown", "test_results": {}}

            if not isinstance(value, dict):
                return {"status": "unknown", "test_results": {}}

            # If this looks like a raw `test_results` dict, wrap it.
            looks_like_test_results = any(
                k in value
                for k in (
                    "total_tests",
                    "passed",
                    "failed",
                    "failed_tests",
                    "vulnerabilities_found",
                    "vulnerability_details",
                )
            )
            if "status" not in value and looks_like_test_results:
                return {"status": "success", "test_results": value}

            # Ensure `test_results` is a dict.
            test_results = value.get("test_results")
            if isinstance(test_results, str):
                try:
                    value["test_results"] = json.loads(test_results)
                except Exception:
                    value["test_results"] = {}
                test_results = value.get("test_results")

            # If the agent passed {"test_results": {...}} without status, treat it as executed.
            if "status" not in value and isinstance(test_results, dict):
                if any(
                    k in test_results
                    for k in (
                        "total_tests",
                        "failed_tests",
                        "vulnerabilities_found",
                        "vulnerability_details",
                    )
                ):
                    return {"status": "success", "test_results": test_results}

            # If status exists but test_results missing and the dict itself looks like
            # test_results, wrap it to keep the reporting logic consistent.
            if "status" in value and "test_results" not in value and looks_like_test_results:
                return {"status": value.get("status", "success"), "test_results": value}

            return value
        
        normalized_scan = _normalize_scan_result(scan_result)
        gptscan_summary = summarize_gptscan_process(gptscan_log or "") if gptscan_log else None
        return build_unified_report(
            syntax_ok=syntax_ok,
            scan_result=normalized_scan,
            fuzz_result=_normalize_fuzz_result(fuzz_result),
            llm_findings=llm_findings,
            source=source_code,
            prep_note=prep_note,
            source_file=source_file,
            gptscan_summary=gptscan_summary,
        )

    async def _arun(self, *args, **kwargs):
        report = await asyncio.to_thread(self._run, *args, **kwargs)

        # The frontend shows all content between <thinking> tags in the "think" panel.
        # We want the final report to be visible to the user, so we:
        # 1) close thinking explicitly
        # 2) stream the report via a custom event that the backend forwards as normal content
        dispatched = False
        try:
            @dataclass
            class _CustomContentEventData:
                content: str

            await adispatch_custom_event("thinking::ending", {})
            await adispatch_custom_event(
                "content::custom", {"chunk": _CustomContentEventData(content=report)}
            )
            dispatched = True
        except Exception:
            dispatched = False

        # If custom events fail (e.g. no callback context), fall back to the tool return.
        return "" if dispatched else report


def basic_static_checks(source: str) -> List[str]:
    findings: List[str] = []
    code = source

    if re.search(r"\btx\.origin\b", code):
        findings.append("检测到使用 tx.origin，可能导致权限绕过风险")

    if re.search(r"\.call\{.*\}\s*\(", code) or re.search(r"\bcall\b", code):
        findings.append("检测到低级 call 调用，请确认是否有重入保护或回退处理")

    if re.search(r"\bdelegatecall\b", code):
        findings.append("检测到 delegatecall，需确保目标可信并防止存储碰撞")

    if re.search(r"\bselfdestruct\b", code):
        findings.append("检测到 selfdestruct，注意销毁权限与资金回收路径")

    if re.search(r"\bunchecked\b", code):
        findings.append("检测到 unchecked 块，请确认溢出风险可控")

    if re.search(r"\.call\{.*\}\s*\(", code) and re.search(
        r"ReentrancyGuard|nonReentrant", code
    ) is None:
        findings.append("存在外部调用且未检测到重入防护标识，需人工复核重入风险")

    return findings



def analyze_vulnerability_locations(source: str, vuln_type: str) -> List[Tuple[int, int]]:
    """
    分析源代码中特定漏洞类型的位置。
    返回 [(start_line, end_line), ...] 的列表。
    """
    lines = source.splitlines()
    locations = []
    
    if vuln_type == "Reentrancy Attack":
        # 查找外部调用（transfer, call, send）与状态修改的相对位置
        for i, line in enumerate(lines):
            if re.search(r'\b(transfer|call|send)\s*\(', line) or 'payable(' in line:
                # 检查是否在状态修改之前
                context_start = max(0, i - 5)
                context_end = min(len(lines), i + 6)
                context = "\n".join(lines[context_start:context_end])
                if re.search(r'(transfer|call|send)', context):
                    locations.append((i + 1, i + 1))
    
    elif vuln_type == "Integer Overflow and Underflow":
        # 查找数学运算
        for i, line in enumerate(lines):
            if re.search(r'[\+\-\*\/]\=?|\*|\/|%', line) and not line.strip().startswith('//'):
                # 排除注释行
                locations.append((i + 1, i + 1))
    
    elif vuln_type == "Access Control Issues":
        # 查找缺少 modifier 的 public/external 函数
        for i, line in enumerate(lines):
            if re.search(r'\b(public|external)\b.*\{', line):
                # 检查是否有访问控制 modifier
                if not re.search(r'(onlyOwner|onlyAdmin|onlyAuthorized|require.*msg\.sender)', line):
                    locations.append((i + 1, i + 1))
    
    elif vuln_type == "Time Dependency":
        # 查找 block.timestamp 或 now
        for i, line in enumerate(lines):
            if 'block.timestamp' in line or ' now' in line:
                locations.append((i + 1, i + 1))
    
    elif vuln_type == "Uninitialized Storage Pointer":
        # 查找存储指针声明
        for i, line in enumerate(lines):
            if re.search(r'\b(bytes|string|array)\s+\w+\s*[;=]', line):
                if 'storage' not in line and '= new' not in line:
                    locations.append((i + 1, i + 1))
    
    elif vuln_type == "Unencrypted Private Data":
        # 查找 private 变量
        for i, line in enumerate(lines):
            if re.search(r'\bprivate\b', line):
                locations.append((i + 1, i + 1))
    
    elif vuln_type == "Improper Use of Selfdestruct":
        # 查找 selfdestruct
        for i, line in enumerate(lines):
            if 'selfdestruct' in line:
                locations.append((i + 1, i + 1))
    
    elif vuln_type == "Unprotected Call/Transfer Functions":
        # 查找转账函数
        for i, line in enumerate(lines):
            if re.search(r'\b(transfer|call|send)\s*\(', line):
                locations.append((i + 1, i + 1))
    
    elif vuln_type == "Unpredictable Randomness":
        # 查找随机数生成
        for i, line in enumerate(lines):
            if 'block.timestamp' in line or 'block.number' in line or 'blockhash' in line or 'block.difficulty' in line:
                locations.append((i + 1, i + 1))
    
    elif vuln_type == "Invalid Proxy Contract":
        # 查找 delegatecall
        for i, line in enumerate(lines):
            if 'delegatecall' in line:
                locations.append((i + 1, i + 1))
    
    # 去重并排序
    return sorted(set(locations))


def llm_basic_vuln_check(source: str) -> Dict[str, str]:

    # 10 种基础漏洞的中英文映射
    vuln_types = {
        "Reentrancy Attack": "重入攻击（Reentrancy Attack）",
        "Integer Overflow and Underflow": "整数溢出与下溢（Integer Overflow and Underflow）",
        "Access Control Issues": "访问控制问题（Access Control Issues）",
        "Time Dependency": "时间依赖性（Time Dependency）",
        "Uninitialized Storage Pointer": "未初始化的存储指针（Uninitialized Storage Pointer）",
        "Unencrypted Private Data": "未加密的私有数据（Unencrypted Private Data）",
        "Improper Use of Selfdestruct": "不当使用 Selfdestruct（Improper Use of Selfdestruct）",
        "Unprotected Call/Transfer Functions": "不受保护的调用和转账函数（Unprotected Call/Transfer Functions）",
        "Unpredictable Randomness": "不可预测的随机数生成（Unpredictable Randomness）",
        "Invalid Proxy Contract": "无效的代理合约（Invalid Proxy Contract）",
    }
    
    prompt = (
        "你是智能合约安全审计助手。请基于给定代码，判断下列 10 类基础漏洞是否存在：\n"
        "1. Reentrancy Attack（重入攻击）\n"
        "2. Integer Overflow and Underflow（整数溢出与下溢）\n"
        "3. Access Control Issues（访问控制问题）\n"
        "4. Time Dependency（时间依赖性）\n"
        "5. Uninitialized Storage Pointer（未初始化的存储指针）\n"
        "6. Unencrypted Private Data（未加密的私有数据）\n"
        "7. Improper Use of Selfdestruct（不当使用 Selfdestruct）\n"
        "8. Unprotected Call/Transfer Functions（不受保护的调用和转账函数）\n"
        "9. Unpredictable Randomness（不可预测的随机数生成）\n"
        "10. Invalid Proxy Contract（无效的代理合约）\n\n"
        "请严格返回 JSON，键为上述英文漏洞名，值为 Yes/No 之一。仅输出 JSON。\n"
        "代码：\n" + source
    )

    try:
        resp = qwen3_max.invoke(prompt)
        content = resp.content if hasattr(resp, "content") else str(resp)
        json_text = content[content.find("{"):content.rfind("}") + 1]
        return json.loads(json_text)
    except Exception:
        return {}


def detect_first_deposit_pattern(source: str) -> Tuple[int, int] | None:
    lines = source.splitlines()
    start_idx = None
    brace_depth = 0
    in_func = False

    for i, line in enumerate(lines):
        if "function deposit" in line:
            start_idx = i
            in_func = True
            brace_depth = line.count("{") - line.count("}")
            continue
        if in_func:
            brace_depth += line.count("{") - line.count("}")
            if brace_depth <= 0:
                end_idx = i
                block = "\n".join(lines[start_idx : end_idx + 1])
                if (
                    "totalSupply" in block
                    and "msg.value" in block
                    and re.search(r"if\s*\(.*totalSupply\s*==\s*0", block)
                    and re.search(r"totalSupply\s*=\s*msg\.value", block)
                    and re.search(r"totalSupply\s*=\s*.*\+\s*msg\.value", block)
                ):
                    return (start_idx + 1, end_idx + 1)
                break

    return None


def augment_scan_result_with_heuristics(scan_result: Dict, source: str, file_name: str) -> Dict:
    results = scan_result.get("results", []) if isinstance(scan_result, dict) else []

    loc = detect_first_deposit_pattern(source)
    if not loc:
        return scan_result

    start_line, end_line = loc
    if not any(r.get("code") == "first-deposit" for r in results):
        results.append(
            {
                "code": "first-deposit",
                "severity": "HIGH",
                "title": "MWE-204: Unsafe First Deposit",
                "description": "First depositor can break minting of shares or drain the liquidity of all users.",
                "recommendation": "When totalSupply() == 0, send the first min liquidity LP tokens to the zero address to enable share dilution.",
                "affectedFiles": [
                    {
                        "filePath": file_name,
                        "range": {"start": {"line": start_line}, "end": {"line": end_line}},
                        "highlights": [],
                    }
                ],
            }
        )
        scan_result["results"] = results
    return scan_result


def build_unified_report(
    syntax_ok: bool,
    scan_result: Dict,
    fuzz_result: Dict,
    llm_findings: Dict,
    source: str,
    prep_note: str,
    source_file: str = "Unknown.sol",
    gptscan_summary: Dict | None = None,
) -> str:
    """生成统一的综合检测报告"""
    
    def translate_content(text: str) -> str:
        """翻译漏洞内容为中文，保留 MWE 代码"""
        return VULNERABILITY_TRANSLATION.get(text, text)
    
    # 10 种基础漏洞的中英文映射
    vuln_cn_map = {
        "Reentrancy Attack": "重入攻击（Reentrancy Attack）",
        "Integer Overflow and Underflow": "整数溢出与下溢（Integer Overflow and Underflow）",
        "Access Control Issues": "访问控制问题（Access Control Issues）",
        "Time Dependency": "时间依赖性（Time Dependency）",
        "Uninitialized Storage Pointer": "未初始化的存储指针（Uninitialized Storage Pointer）",
        "Unencrypted Private Data": "未加密的私有数据（Unencrypted Private Data）",
        "Improper Use of Selfdestruct": "不当使用 Selfdestruct（Improper Use of Selfdestruct）",
        "Unprotected Call/Transfer Functions": "不受保护的调用和转账函数（Unprotected Call/Transfer Functions）",
        "Unpredictable Randomness": "不可预测的随机数生成（Unpredictable Randomness）",
        "Invalid Proxy Contract": "无效的代理合约（Invalid Proxy Contract）",
    }
    
    # LLM 漏洞的详细描述和修复建议
    LLM_VULN_DETAILS = {
        "Reentrancy Attack": {
            "description": "合约在外部调用后仍可以被重入攻击。在发送 ETH 或调用外部函数时，需要检查状态更新的顺序。",
            "recommendation": "遵循 Checks-Effects-Interactions 模式，先更新状态再进行外部调用，或使用重入守卫（Reentrancy Guard）。",
            "locations": ["transfer/call", "外部调用", "状态修改"]
        },
        "Integer Overflow and Underflow": {
            "description": "数值运算可能导致溢出或下溢。虽然 Solidity 0.8.0+ 有内置保护，但需要检查特殊情况。",
            "recommendation": "使用 SafeMath 库或检查数学运算的边界条件，确保所有计算都在预期范围内。",
            "locations": ["算术运算", "乘法/除法", "加法/减法"]
        },
        "Access Control Issues": {
            "description": "关键函数缺少访问控制检查。任何地址都可以调用本应受限的函数。",
            "recommendation": "添加访问控制修饰符（如 onlyOwner、onlyAdmin 等），限制函数调用权限。",
            "locations": ["public/external 函数", "状态修改函数", "资金转移函数"]
        },
        "Time Dependency": {
            "description": "代码依赖于区块时间戳（block.timestamp），可能被矿工操纵。",
            "recommendation": "避免直接使用 block.timestamp 作为关键逻辑的唯一依据，考虑使用多个数据源或时间锁定机制。",
            "locations": ["block.timestamp", "时间相关逻辑", "延迟计算"]
        },
        "Uninitialized Storage Pointer": {
            "description": "存储指针未正确初始化，可能指向错误的存储位置。",
            "recommendation": "确保所有引用存储的指针都正确初始化，避免隐式使用默认存储位置。",
            "locations": ["存储变量声明", "引用类型", "数据结构"]
        },
        "Unencrypted Private Data": {
            "description": "标记为 private 的数据实际上是公开可读的，因为区块链上的所有数据都是透明的。",
            "recommendation": "不要依赖 private 关键字来保护敏感信息。如需加密，使用链下存储或 zk-proof 等技术。",
            "locations": ["private 变量", "敏感数据", "密钥信息"]
        },
        "Improper Use of Selfdestruct": {
            "description": "不当使用 selfdestruct 可能导致合约被摧毁或资金丢失。",
            "recommendation": "谨慎使用 selfdestruct，确保有适当的授权检查和多签确认。考虑使用暂停机制而不是销毁。",
            "locations": ["selfdestruct 调用", "销毁逻辑", "合约生命周期"]
        },
        "Unprotected Call/Transfer Functions": {
            "description": "转账或调用函数缺少适当的检查和保护机制，可能导致资金丢失。",
            "recommendation": "添加充分的检查（如余额验证、权限检查），使用低级调用时检查返回值，考虑使用 SafeTransfer。",
            "locations": ["transfer/transferFrom", "call/delegatecall", "资金转移"]
        },
        "Unpredictable Randomness": {
            "description": "使用不安全的随机数生成方法（如 block.timestamp、block.number）。",
            "recommendation": "使用链外随机数预言机（如 Chainlink VRF）或其他安全的随机数来源，避免使用链内数据。",
            "locations": ["block.timestamp", "block.number", "blockhash"]
        },
        "Invalid Proxy Contract": {
            "description": "代理合约实现存在缺陷，可能导致升级失败或状态混乱。",
            "recommendation": "使用经过审计的代理模式（如 UUPS 或 Transparent Proxy），确保初始化逻辑正确，验证升级兼容性。",
            "locations": ["delegatecall", "storage layout", "代理升级"]
        }
    }
    
    # 收集所有漏洞
    all_vulns = []
    highest_severity = "LOW"
    
    # 从 GPTScan 收集漏洞
    for r in (scan_result or {}).get("results", []):
        # 翻译漏洞标题为"中文（MWE-XXX: 英文）"格式
        title = r.get("title", "未知漏洞")
        # 检查是否已经翻译过
        translated_title = VULNERABILITY_TRANSLATION.get(title, title)
        
        vuln_info = {
            "type": "rule",
            "title": translated_title,
            "description": r.get("description", ""),
            "recommendation": r.get("recommendation", ""),
            "severity": r.get("severity", "LOW"),
            "affectedFiles": r.get("affectedFiles", []),
        }
        all_vulns.append(vuln_info)
        if r.get("severity") == "HIGH":
            highest_severity = "HIGH"
        elif r.get("severity") == "MEDIUM" and highest_severity != "HIGH":
            highest_severity = "MEDIUM"
    
    # 从 LLM 收集漏洞
    llm_hits = [k for k, v in llm_findings.items() if v.lower() == "yes"] if llm_findings else []
    for hit in llm_hits:
        # 获取该漏洞的详细信息
        details = LLM_VULN_DETAILS.get(hit, {})
        
        # 分析该漏洞在源代码中的位置
        locations = analyze_vulnerability_locations(source, hit)
        affected_files = []
        if locations:
            for start_line, end_line in locations[:3]:  # 只显示前3个位置
                affected_files.append({
                    "filePath": source_file if source_file else "Unknown.sol",
                    "range": {
                        "start": {"line": start_line},
                        "end": {"line": end_line}
                    }
                })
        
        vuln_info = {
            "type": "llm",
            "title": vuln_cn_map.get(hit, hit),
            "description": details.get("description", f"检测到 {vuln_cn_map.get(hit, hit)} 风险"),
            "recommendation": details.get("recommendation", "请结合代码逻辑进行人工审计确认"),
            "severity": "MEDIUM",
            "affectedFiles": affected_files,  # 使用检测到的位置
            "llm_locations": details.get("locations", []),  # 保留潜在位置提示作为备用
        }
        all_vulns.append(vuln_info)
        if highest_severity != "HIGH":
            highest_severity = "MEDIUM"
    
    # 生成报告
    parts = ["### 漏洞检测综合报告"]
    
    # 阶段一状态
    parts.append("")
    parts.append("[阶段一：语法检查]")
    if syntax_ok:
        parts.append("✅ 语法检查通过，无语法错误")
    else:
        parts.append("❌ 语法检查失败")
    
    # 阶段二状态
    parts.append("")
    parts.append("[阶段二：规则检测]")
    scan_status = (scan_result or {}).get("status")
    scan_message = (scan_result or {}).get("message") or (scan_result or {}).get("error")
    if scan_status in ("error", "failed", "timeout"):
        msg = f"：{scan_message}" if scan_message else ""
        parts.append(f"⚠️  规则检测异常{msg}")
    else:
        gptscan_count = len([r for r in (scan_result or {}).get("results", [])])
        if gptscan_count > 0:
            # 统计不同严重程度的漏洞
            high_count = len([r for r in (scan_result or {}).get("results", []) if r.get("severity") == "HIGH"])
            medium_count = len([r for r in (scan_result or {}).get("results", []) if r.get("severity") == "MEDIUM"])
            low_count = len([r for r in (scan_result or {}).get("results", []) if r.get("severity") == "LOW"])
            
            parts.append(f"⚠️  规则检测完成，发现 {gptscan_count} 个漏洞")
            severity_str = []
            if high_count > 0:
                severity_str.append(f"🔴 HIGH: {high_count}")
            if medium_count > 0:
                severity_str.append(f"🟡 MEDIUM: {medium_count}")
            if low_count > 0:
                severity_str.append(f"🟢 LOW: {low_count}")
            if severity_str:
                parts.append(f"   等级分布：{' | '.join(severity_str)}")
        else:
            parts.append("✅ 规则检测完成，未发现漏洞")
    # 综合报告阶段二保持简洁，不展示执行摘要与触发片段
    
    # 阶段三状态（模糊测试）
    parts.append("")
    parts.append("[阶段三：模糊测试]")
    if fuzz_result.get("status") == "success":
        failed_cases = (
            fuzz_result.get("失败用例")
            or fuzz_result.get("failed_cases")
            or []
        )
        # 兼容旧版 payload（test_results）
        test_results = fuzz_result.get("test_results", {}) if isinstance(fuzz_result.get("test_results"), dict) else {}
        if failed_cases:
            vuln_types = []
            for case in failed_cases:
                if isinstance(case, dict):
                    vt = case.get("漏洞类型") or case.get("vuln_type")
                    if vt and vt not in vuln_types:
                        vuln_types.append(vt)
            parts.append(f"⚠️  模糊测试完成，发现 {len(vuln_types)} 个潜在漏洞")
            if vuln_types:
                parts.append("   漏洞类型：" + "、".join(vuln_types))
        else:
            # 旧版：基于 test_results 的 failed 统计
            failed = int(test_results.get("failed", 0) or 0)
            vulns_found = test_results.get("vulnerabilities_found", []) or []
            if failed > 0:
                parts.append(f"⚠️  模糊测试完成，发现 {len(vulns_found)} 个潜在漏洞")
                if vulns_found:
                    parts.append("   漏洞类型：" + "、".join(vulns_found))
            else:
                parts.append("✅ 模糊测试完成，未发现漏洞")
    else:
        status = fuzz_result.get("status", "unknown")
        if status == "timeout":
            parts.append("⚠️  模糊测试超时")
        elif status == "error":
            parts.append("⚠️  模糊测试异常")
        else:
            parts.append("⚠️  模糊测试未执行")
    
    # 阶段四状态（LLM检测）
    parts.append("")
    parts.append("[阶段四：基础漏洞检测]")
    if llm_hits:
        parts.append(f"⚠️  检测完成，发现 {len(llm_hits)} 个潜在风险")
    else:
        parts.append("✅ 检测完成，未发现风险")
    
    # 综合结果
    parts.append("")
    parts.append("---")
    parts.append("")
    
    # 汇总统计
    total_vulns = len(all_vulns)
    high_vulns = len([v for v in all_vulns if v.get("severity") == "HIGH"])
    medium_vulns = len([v for v in all_vulns if v.get("severity") == "MEDIUM"])
    low_vulns = len([v for v in all_vulns if v.get("severity") == "LOW"])
    
    # 添加模糊测试发现的漏洞
    fuzz_vulns = []
    if fuzz_result.get("status") == "success":
        failed_cases = (
            fuzz_result.get("失败用例")
            or fuzz_result.get("failed_cases")
            or []
        )

        if failed_cases:
            # 新版：从失败用例聚合漏洞类型
            by_type: Dict[str, Dict[str, object]] = {}
            for case in failed_cases:
                if not isinstance(case, dict):
                    continue
                vuln_type = case.get("漏洞类型") or case.get("vuln_type")
                if not vuln_type:
                    continue
                entry = by_type.setdefault(
                    vuln_type,
                    {"test_names": [], "runs": 0, "description": ""},
                )
                test_name = case.get("用例名") or case.get("test_name")
                if test_name and test_name not in entry["test_names"]:
                    entry["test_names"].append(test_name)
                runs = case.get("执行次数") or case.get("runs") or 0
                try:
                    entry["runs"] = max(int(entry["runs"]), int(runs))
                except Exception:
                    pass
                # 仅保留第一条反例信息用于内部参考（报告默认不展示）
                if not entry.get("description"):
                    entry["description"] = case.get("原因") or case.get("reason") or ""

            for vuln_name, details in by_type.items():
                en_name = FUZZ_VULN_TYPE_MAP.get(vuln_name, vuln_name)
                title = f"{vuln_name}（{en_name}）"
                fuzz_vuln_info = {
                    "type": "fuzz",
                    "title": title,
                    "description": details.get("description", ""),
                    "severity": "HIGH",
                    "test_names": details.get("test_names", []),
                    "runs": details.get("runs", 0),
                }
                fuzz_vulns.append(fuzz_vuln_info)
        else:
            # 兼容旧版 payload（test_results）
            test_results = fuzz_result.get("test_results", {})
            vulns_found = test_results.get("vulnerabilities_found", [])
            vuln_details = test_results.get("vulnerability_details", {})

            for vuln_name in vulns_found:
                details = vuln_details.get(vuln_name, {})
                fail_desc = details.get("description", "")
                test_names = details.get("test_names", [])
                runs = details.get("runs", 0)

                en_name = FUZZ_VULN_TYPE_MAP.get(vuln_name, vuln_name)
                title = f"{vuln_name}（{en_name}）"

                fuzz_vuln_info = {
                    "type": "fuzz",
                    "title": title,
                    "description": fail_desc,
                    "severity": "HIGH",
                    "test_names": test_names,
                    "runs": runs,
                }
                fuzz_vulns.append(fuzz_vuln_info)
    
    all_vulns.extend(fuzz_vulns)
    total_vulns = len(all_vulns)
    high_vulns = len([v for v in all_vulns if v.get("severity") == "HIGH"])
    medium_vulns = len([v for v in all_vulns if v.get("severity") == "MEDIUM"])
    low_vulns = len([v for v in all_vulns if v.get("severity") == "LOW"])

    # Recompute overall highest severity after fuzz vulnerabilities are included.
    if high_vulns > 0:
        highest_severity = "HIGH"
    elif medium_vulns > 0:
        highest_severity = "MEDIUM"
    else:
        highest_severity = "LOW"
    
    parts.append(f"## 检测统计")
    parts.append(f"- 发现漏洞总数：**{total_vulns}**")
    if total_vulns > 0:
        parts.append(f"- 风险分布：🔴 HIGH: {high_vulns} | 🟡 MEDIUM: {medium_vulns} | 🟢 LOW: {low_vulns}")
        parts.append(f"- 总体风险等级：**{highest_severity}**")
    
    if all_vulns:
        parts.append("")
        parts.append("### 详细漏洞信息")
        parts.append("")
        
        for idx, vuln in enumerate(all_vulns, 1):
            severity_icon = {"HIGH": "🔴", "MEDIUM": "🟡", "LOW": "🟢"}.get(vuln.get("severity"), "⚪")
            parts.append(f"{idx}. **{vuln['title']}** {severity_icon} [{vuln.get('severity', 'UNKNOWN')}]")
            
            # 只对非模糊测试漏洞显示description
            if vuln.get('description') and vuln.get('type') != 'fuzz':
                parts.append(f"   - 说明：{translate_content(vuln['description'])}")
            
            # GPTScan 漏洞：显示精确位置
            if vuln.get('affectedFiles'):
                locs = []
                for af in vuln['affectedFiles']:
                    path = Path(af.get("filePath", ""))
                    start = af.get("range", {}).get("start", {}).get("line")
                    end = af.get("range", {}).get("end", {}).get("line")
                    if start and end:
                        locs.append(f"{path.name} 第 {start}–{end} 行")
                if locs:
                    parts.append(f"   - 位置：{'; '.join(locs)}")
            
            # LLM 漏洞：显示潜在位置提示
            if vuln.get('llm_locations') and vuln.get('type') == 'llm':
                locations_hint = "、".join(vuln['llm_locations'])
                parts.append(f"   - 潜在位置：{locations_hint}")
            
            # 模糊测试漏洞：只显示来源、漏洞说明、潜在位置、执行次数
            if vuln.get('type') == 'fuzz':
                parts.append(f"   - 来源：Foundry 模糊测试")
                
                # 显示预定义的漏洞说明
                vuln_type = vuln.get('title', '').split("（")[0]  # 提取中文部分
                description = FUZZ_VULN_DESCRIPTIONS.get(vuln_type, "")
                if description:
                    parts.append(f"   - 漏洞说明：{description}")
                
                # 显示潜在位置
                if "零地址" in vuln_type:
                    parts.append(f"   - 潜在位置：转账函数、授权函数、铸造销毁函数")
                elif "未授权" in vuln_type:
                    parts.append(f"   - 潜在位置：访问控制修饰符、权限检查")
                elif "不变量" in vuln_type:
                    parts.append(f"   - 潜在位置：状态修改逻辑、余额计算")
                elif "溢出" in vuln_type:
                    parts.append(f"   - 潜在位置：算术运算操作")
                elif "重入" in vuln_type:
                    parts.append(f"   - 潜在位置：外部函数调用、状态修改")
                elif "滑点" in vuln_type:
                    parts.append(f"   - 潜在位置：交换函数、输出检查")
                else:
                    parts.append(f"   - 潜在位置：合约中的关键操作")
                
                # 显示执行次数
                runs = vuln.get('runs', 0)
                parts.append(f"   - 执行次数：{runs} 次")
            
            if vuln.get("type") == "rule" and gptscan_summary:
                snippets = gptscan_summary.get("code_snippets", [])
                if snippets:
                    _, snippet = snippets[0]
                    if snippet:
                        lines = [ln.strip() for ln in snippet.splitlines() if ln.strip()]
                        snippet_preview = " / ".join(lines[:3])
                        if snippet_preview:
                            parts.append(f"   - 触发片段：{snippet_preview}")
            elif vuln.get("type") == "rule" and vuln.get("affectedFiles"):
                # If we didn't keep GPTScan stdout (to reduce context), reconstruct a short
                # snippet from the source using the first affected range.
                try:
                    af0 = (vuln.get("affectedFiles") or [])[0] or {}
                    start = af0.get("range", {}).get("start", {}).get("line")
                    end = af0.get("range", {}).get("end", {}).get("line")
                    if start and end and isinstance(start, int) and isinstance(end, int):
                        src_lines = source.splitlines()
                        start_i = max(0, start - 1)
                        end_i = min(len(src_lines), end)
                        snippet_lines = [ln.strip() for ln in src_lines[start_i:end_i] if ln.strip()]
                        snippet_preview = " / ".join(snippet_lines[:3])
                        if snippet_preview:
                            parts.append(f"   - 触发片段：{snippet_preview}")
                except Exception:
                    pass
            if vuln.get('recommendation'):
                parts.append(f"   - 建议：{translate_content(vuln['recommendation'])}")
            parts.append("")
    else:
        parts.append("## 风险等级：无")
        parts.append("")
        parts.append("✅ 检测完成，未发现明确安全风险")
        parts.append("")
        parts.append("建议：")
        parts.append("- 补充关键事件日志")
        parts.append("- 完善访问控制与参数校验")
        parts.append("- 在资金转移时加入重入防护")
    
    # 添加脚注信息
    parts.append("")
    parts.append("---")
    if prep_note:
        parts.append(f"📝 **预处理说明**：{prep_note}")
    parts.append(f"📊 **报告生成时间**：{datetime.now().strftime('%Y-%m-%d')}")
    
    return "\n".join(parts)
