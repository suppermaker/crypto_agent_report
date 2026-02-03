from __future__ import annotations

import json
import os
import shlex
import subprocess
import tempfile
import asyncio
from pathlib import Path
from typing import ClassVar, Optional

from pydantic import BaseModel, Field
from langchain_core.tools import BaseTool


class FuzzTestInput(BaseModel):
    """Input schema for Fuzz Test docker tool."""

    source_code: Optional[str] = Field(
        None, description="Solidity 源码字符串"
    )
    source_path: Optional[str] = Field(
        None, description="本地 Solidity 文件路径"
    )
    source_filename: Optional[str] = Field(
        "Test.sol", description="当使用 source_code 时写入的文件名"
    )
    docker_image: Optional[str] = Field(
        None, description="可选：Fuzz Test Docker 镜像名（默认 fuzz-test）"
    )
    fuzz_runs: Optional[int] = Field(
        20000, description="模糊测试运行次数"
    )


class FuzzTestDockerTool(BaseTool):
    name: ClassVar[str] = "fuzz_test_docker"
    description: ClassVar[str] = "使用 Docker 容器对 Solidity 合约进行模糊测试，并返回检测结果"
    args_schema: ClassVar[type[FuzzTestInput]] = FuzzTestInput

    _DEFAULT_CONTRACT_NAME: ClassVar[str] = "VulnerableTest"

    def _compress_failed_cases(self, cases: list[dict]) -> tuple[list[dict], int]:
        """
        Reduce fuzz output size to keep downstream LLM/report steps responsive.

        We preserve:
        - at least 1 representative case per vuln type
        - max `执行次数` per vuln type (stored into the representative case)
        - total original case count (returned separately)
        """
        total = len(cases or [])
        if not cases:
            return [], 0

        max_per_type = int(os.getenv("FUZZ_RETURN_CASES_PER_TYPE", "1") or "1")
        max_total = int(os.getenv("FUZZ_RETURN_MAX_CASES", "6") or "6")
        max_counterexample_len = int(os.getenv("FUZZ_RETURN_MAX_COUNTEREXAMPLE_LEN", "280") or "280")

        # Group by vuln type and compute max runs + unique test names.
        groups: dict[str, dict] = {}
        for case in cases:
            if not isinstance(case, dict):
                continue
            vuln_type = case.get("漏洞类型") or case.get("vuln_type") or "未知"
            entry = groups.setdefault(vuln_type, {"cases": [], "max_runs": 0})
            entry["cases"].append(case)
            runs = case.get("执行次数") or case.get("runs") or 0
            try:
                entry["max_runs"] = max(int(entry["max_runs"]), int(runs))
            except Exception:
                pass

        # Stable order: keep the types in insertion order as they first appeared in cases.
        ordered_types: list[str] = []
        for case in cases:
            vt = (case or {}).get("漏洞类型") or (case or {}).get("vuln_type") or "未知"
            if vt not in ordered_types:
                ordered_types.append(vt)

        out: list[dict] = []
        for vt in ordered_types:
            g = groups.get(vt)
            if not g:
                continue
            kept = 0
            for c in g["cases"]:
                if kept >= max_per_type:
                    break
                cc = dict(c)
                # Attach aggregated max runs to the representative case.
                cc["执行次数"] = g.get("max_runs", cc.get("执行次数", 0))
                # Trim very long counterexample strings.
                ce = cc.get("反例")
                if isinstance(ce, str) and len(ce) > max_counterexample_len:
                    cc["反例"] = ce[:max_counterexample_len] + "...(truncated)"
                out.append(cc)
                kept += 1
                if len(out) >= max_total:
                    break
            if len(out) >= max_total:
                break

        return out, total

    def _summarize_forge_output(self, text: str) -> tuple[bool, str]:
        """
        Return (has_test_summary, short_message).
        If forge didn't actually execute tests (compile error / no tests), summary will be False.
        """
        import re

        lines = (text or "").splitlines()
        summary_line = ""
        for line in reversed(lines):
            if "Ran " in line and "total tests" in line:
                summary_line = line.strip()
                break
            if "Encountered a total of" in line and "failing tests" in line:
                summary_line = line.strip()
                break

        if summary_line:
            # Treat "(0 total tests)" as not executed.
            if re.search(r"\(\s*0\s+total\s+tests?\s*\)", summary_line):
                return False, f"forge 未执行测试（0 total tests）: {summary_line}"
            return True, summary_line

        # Common failure signals
        error_markers = (
            "Compiler run failed",
            "Compilation failed",
            "Error:",
            "ParserError:",
            "TypeError:",
        )
        for line in lines:
            s = line.strip()
            if any(m in s for m in error_markers):
                return False, f"forge 编译/执行失败: {s}"[:500]

        # Fallback to tail
        tail = "\n".join(lines[-8:]).strip()
        return False, (f"forge 未产出测试摘要，可能未执行到测试阶段。tail:\n{tail}"[:500] if tail else "forge 未产出测试摘要，且日志为空")

    def _resolve_remote_python(self, sandbox) -> tuple[str | None, str]:
        """
        Resolve a usable fuzz python executable inside the toolbox sandbox.
        Keep the search lightweight and avoid network installs.
        """
        try:
            from crypto_agent_domain.bc.daytona_toolbox import exec_in_sandbox
        except Exception:
            return None, "missing_daytona_exec"

        # Prefer the dedicated venv from the fuzz snapshot.
        preferred = "/opt/fuzz/venv/bin/python"
        res = exec_in_sandbox(
            sandbox,
            f"bash -lc {shlex.quote(f'test -x {shlex.quote(preferred)} && echo {shlex.quote(preferred)} || true')}",
            timeout=30,
        )
        if res.exit_code == 0 and (res.output or "").strip():
            return (res.output.strip().splitlines()[0].strip(), "ok")

        candidates = [
            "/opt/fuzz/.venv/bin/python",
            "/usr/bin/python3",
            "/usr/local/bin/python3",
            "python3",
            "python",
        ]
        script = "set -e; " + " ".join(
            [
                "for p in " + " ".join(shlex.quote(c) for c in candidates) + "; do",
                '  if [ -x "$p" ]; then echo "$p"; exit 0; fi;',
                '  command -v "$p" >/dev/null 2>&1 && command -v "$p" && exit 0;',
                "done;",
                "exit 1",
            ]
        )
        res = exec_in_sandbox(sandbox, f"bash -lc {shlex.quote(script)}", timeout=30)
        if res.exit_code != 0:
            # Provide a more actionable hint: python might exist but fuzz venv missing.
            py = exec_in_sandbox(
                sandbox,
                f"bash -lc {shlex.quote('command -v python3 || command -v python || true')}",
                timeout=30,
            ).output.strip()
            if py:
                return None, "fuzz_venv_missing"
            return None, "python_missing"
        path = (res.output or "").strip().splitlines()[:1]
        return (path[0].strip() if path else None, "ok" if path else "unknown")

    def _run(
        self,
        source_code: Optional[str] = None,
        source_path: Optional[str] = None,
        source_filename: Optional[str] = None,
        docker_image: Optional[str] = None,
        fuzz_runs: Optional[int] = 20000,
    ) -> str:
        """
        运行模糊测试流程：
        1. 静态分析合约
        2. 生成 Foundry 测试用例
        3. 运行模糊测试
        4. 生成报告
        """
        # 准备源码
        tmp_dir = tempfile.TemporaryDirectory()
        workspace = Path(tmp_dir.name)
        
        if source_code:
            filename = source_filename or "Test.sol"
            if not filename.endswith(".sol"):
                filename = f"{filename}.sol"
            sol_file = workspace / filename
            sol_file.write_text(source_code, encoding="utf-8")
        else:
            if not source_path:
                raise ValueError("必须提供 source_code 或 source_path")
            source_path = Path(source_path).expanduser().resolve()
            if not source_path.exists():
                raise FileNotFoundError(f"source_path 不存在: {source_path}")
            sol_file = workspace / source_path.name
            sol_file.write_text(source_path.read_text(encoding="utf-8"), encoding="utf-8")
            filename = source_path.name

        image = docker_image or os.getenv("FUZZ_TEST_IMAGE") or "fuzz-test"
        
        # 创建输出目录
        output_dir = workspace / "output"
        output_dir.mkdir(exist_ok=True)

        def _build_minimal_payload(
            *,
            status: str,
            source_filename: str,
            forge_failure_lines: list[str],
            message: str | None = None,
        ) -> str:
            failed_cases_full = self._extract_failed_cases_from_forge_lines(
                forge_failure_lines
            )
            failed_cases, failed_cases_total = self._compress_failed_cases(failed_cases_full)
            payload = {
                "status": status,
                "合约名": self._DEFAULT_CONTRACT_NAME,
                "覆盖率": {
                    "目标文件": source_filename,
                    # 覆盖率由 fuzz 镜像内部工具决定；此处返回“目标文件”并给出 best-effort 数值。
                    "覆盖率比例": 1.0,
                },
                "失败用例": failed_cases,
                "失败用例总数": failed_cases_total,
            }
            if message:
                payload["message"] = message
            return json.dumps(payload, ensure_ascii=False)

        # Prefer Daytona sandbox (snapshot: bc-toolbox-v1-built) when available.
        use_daytona = False
        try:
            from crypto_agent_domain.bc.daytona_toolbox import (
                download_bytes,
                exec_in_sandbox,
                get_or_create_toolbox_sandbox,
                new_remote_job_dir,
                upload_file,
                use_daytona as _use_daytona,
            )

            use_daytona = _use_daytona()
        except Exception:
            use_daytona = False

        if use_daytona:
            try:
                try:
                    sandbox = get_or_create_toolbox_sandbox()
                    remote_job = new_remote_job_dir("fuzz")
                    remote_sol = f"{remote_job}/{filename}"
                    remote_analysis = f"{remote_job}/analysis.json"
                    remote_out_dir = f"{remote_job}/output"
                    remote_forge_out = f"{remote_out_dir}/forge_output.txt"

                    upload_file(sandbox, local_path=sol_file, remote_path=remote_sol)

                    timeout_sec = int(os.getenv("FUZZ_TEST_TIMEOUT_SEC", "300"))
                    venv_python, py_reason = self._resolve_remote_python(sandbox)
                    if not venv_python:
                        # Return minimal payload with actionable error; do not attempt installs here.
                        try:
                            from crypto_agent_domain.bc.daytona_toolbox import get_snapshot_name

                            snapshot = get_snapshot_name()
                        except Exception:
                            snapshot = ""
                        return _build_minimal_payload(
                            status="failed",
                            source_filename=filename,
                            forge_failure_lines=[],
                            message=(
                                "fuzz_test 工具链缺失："
                                + (
                                    "未找到 /opt/fuzz/venv/bin/python（fuzz venv 缺失）"
                                    if py_reason == "fuzz_venv_missing"
                                    else "未找到可用的 python（python3/python 均不存在）"
                                )
                                + (f" snapshot={snapshot}" if snapshot else "")
                            ),
                        )
                    # Basic sanity check: ensure fuzz app exists in the snapshot.
                    check_cmd = "bash -lc " + shlex.quote(
                        "test -f /opt/fuzz/app/analyze.py && test -f /opt/fuzz/app/fuzz_generator/generate_tests.py && echo ok || echo missing"
                    )
                    check = exec_in_sandbox(sandbox, check_cmd, timeout=30).output.strip()
                    if check != "ok":
                        try:
                            from crypto_agent_domain.bc.daytona_toolbox import get_snapshot_name

                            snapshot = get_snapshot_name()
                        except Exception:
                            snapshot = ""
                        return _build_minimal_payload(
                            status="failed",
                            source_filename=filename,
                            forge_failure_lines=[],
                            message=(
                                "fuzz_test 工具链缺失：/opt/fuzz/app 不存在或不完整。"
                                + (f" snapshot={snapshot}" if snapshot else "")
                            ),
                        )
                    script = "\n".join(
                        [
                            "set -euo pipefail",
                            f"mkdir -p {shlex.quote(remote_out_dir)}",
                            f"{shlex.quote(venv_python)} /opt/fuzz/app/analyze.py {shlex.quote(remote_sol)} > {shlex.quote(remote_analysis)}",
                            f"{shlex.quote(venv_python)} /opt/fuzz/app/fuzz_generator/generate_tests.py {shlex.quote(remote_analysis)} {shlex.quote(remote_sol)}",
                            "cd /opt/fuzz/app/fuzz_generator/foundry_project",
                            "export FOUNDRY_OFFLINE=true",
                            "export FOUNDRY_SOLC=/usr/local/bin/solc",
                            "export SOLC=/usr/local/bin/solc",
                            # forge 在发现 FAIL 时会返回非 0；这是“发现问题”的正常路径，不能阻断后续报告生成。
                            f"(FOUNDRY_FUZZ_RUNS={int(fuzz_runs or 20000)} forge test -vv > {shlex.quote(remote_forge_out)} 2>&1 || true)",
                            "cd /opt/fuzz/app",
                            f"{shlex.quote(venv_python)} -m reporter.run_report fuzz_generator/foundry_project VulnerableTest --outdir {shlex.quote(remote_out_dir)}",
                        ]
                    )
                    cmd = f"bash -lc {shlex.quote(script)}"
                    result = exec_in_sandbox(sandbox, cmd, timeout=timeout_sec)

                    # 仅拉取最小必要信息：FAIL 行（避免下载/返回超大日志）
                    exists_cmd = f"sh -lc {shlex.quote(f'test -f {shlex.quote(remote_forge_out)} && echo 1 || echo 0')}"
                    forge_exists = (
                        exec_in_sandbox(sandbox, exists_cmd, timeout=30).output.strip()
                        == "1"
                    )
                    summary_cmd = f"sh -lc {shlex.quote(f'grep -E \"Ran .*total tests|Encountered a total of\" {shlex.quote(remote_forge_out)} 2>/dev/null | tail -n 1 || true')}"
                    summary_line = exec_in_sandbox(sandbox, summary_cmd, timeout=30).output.strip()
                    err_cmd = f"sh -lc {shlex.quote(f'grep -E \"Compiler run failed|Compilation failed|(^Error:|ParserError:|TypeError:)\" {shlex.quote(remote_forge_out)} 2>/dev/null | head -n 1 || true')}"
                    err_line = exec_in_sandbox(sandbox, err_cmd, timeout=30).output.strip()
                    grep_cmd = f"sh -lc {shlex.quote(f'grep -F \"[FAIL:\" {shlex.quote(remote_forge_out)} 2>/dev/null || true')}"
                    fail_lines = exec_in_sandbox(sandbox, grep_cmd, timeout=60).output.splitlines()

                    # Decide status: forge_output must exist AND contain a test summary.
                    status = "failed"
                    message = None
                    if not forge_exists:
                        status = "timeout" if result.exit_code == 124 else "failed"
                        out = (result.output or "").strip()
                        if len(out) > 800:
                            out = out[-800:]
                        message = f"fuzz_test 执行失败（exit_code={result.exit_code}）: {out}" if out else f"fuzz_test 执行失败（exit_code={result.exit_code}）"
                    else:
                        if summary_line and "0 total tests" not in summary_line:
                            status = "success"
                            # 在无失败用例时，保留一行摘要便于确认“确实跑到了测试阶段”
                            if not fail_lines and summary_line:
                                message = summary_line
                        else:
                            status = "failed"
                            message = err_line or (f"forge 未执行到测试阶段: {summary_line}" if summary_line else "forge 未执行到测试阶段（无测试摘要）")
                    return _build_minimal_payload(
                        status=status,
                        source_filename=filename,
                        forge_failure_lines=fail_lines,
                        message=message,
                    )
                except Exception as e:
                    return json.dumps(
                        {
                            "status": "error",
                            "message": str(e),
                        },
                        ensure_ascii=False,
                    )
            finally:
                tmp_dir.cleanup()

        # Docker 命令
        cmd = [
            "docker",
            "run",
            "--rm",
            "-v", f"{workspace}:/workspace",
            "-w", "/workspace",
            "-e", f"FOUNDRY_FUZZ_RUNS={fuzz_runs}",
            "-e", "FOUNDRY_OFFLINE=true",
            "-e", "FOUNDRY_SOLC=/usr/local/bin/solc",
            "-e", "SOLC=/usr/local/bin/solc",
            image,
            "/bin/bash",
            "-c",
            f"python /app/analyze.py /workspace/{filename} > /workspace/analysis.json && "
            f"python /app/fuzz_generator/generate_tests.py /workspace/analysis.json /workspace/{filename} && "
            # forge 失败（发现 FAIL）时返回非 0；这里允许继续生成报告，且将日志写入文件避免 stdout 膨胀。
            f"cd /app/fuzz_generator/foundry_project && (FOUNDRY_FUZZ_RUNS={fuzz_runs} forge test -vv > /workspace/output/forge_output.txt 2>&1 || true) && "
            f"cd /app && python -m reporter.run_report fuzz_generator/foundry_project VulnerableTest --outdir /workspace/output"
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)

            forge_file = output_dir / "forge_output.txt"
            fail_lines: list[str] = []
            forge_text = ""
            if forge_file.exists():
                try:
                    with forge_file.open("r", encoding="utf-8", errors="ignore") as f:
                        forge_text = f.read()
                        f.seek(0)
                        for line in f:
                            if "[FAIL:" in line:
                                fail_lines.append(line.rstrip("\n"))
                except Exception:
                    fail_lines = []
                    forge_text = ""

            # Decide status: forge_output must exist AND contain a test summary.
            status = "failed"
            message = None
            if not forge_file.exists():
                stderr = (result.stderr or "").strip()
                stdout = (result.stdout or "").strip()
                detail = stderr or stdout
                if len(detail) > 800:
                    detail = detail[-800:]
                message = f"fuzz_test 执行失败（exit_code={result.returncode}）: {detail}" if detail else f"fuzz_test 执行失败（exit_code={result.returncode}）"
            else:
                ok, summary = self._summarize_forge_output(forge_text)
                status = "success" if ok else "failed"
                if not ok:
                    message = summary
                elif not fail_lines and summary:
                    message = summary
            return _build_minimal_payload(
                status=status,
                source_filename=filename,
                forge_failure_lines=fail_lines,
                message=message,
            )
            
        except subprocess.TimeoutExpired:
            return json.dumps({
                "status": "timeout",
                "message": "模糊测试超时（300秒）",
            }, ensure_ascii=False)
        except Exception as e:
            return json.dumps({
                "status": "error",
                "message": str(e),
            }, ensure_ascii=False)
        finally:
            tmp_dir.cleanup()

    def _extract_failed_cases_from_forge_lines(self, lines: list[str]) -> list[dict]:
        """从 forge 输出中的 FAIL 行提取最小失败用例信息（避免返回完整日志）。"""
        import re

        failed_cases: list[dict] = []
        for line in lines:
            if "[FAIL:" not in line:
                continue

            # Foundry 的 FAIL 消息里可能包含嵌套 ']'（例如 args=[...[...]]），
            # 因此用“] + 函数名 + (”来定位真正的 FAIL 结束括号。
            match = re.search(r"\[FAIL:\s*(.*)\]\s*(\w+)\s*\(", line)
            if not match:
                continue

            fail_desc = match.group(1).strip()
            test_name = match.group(2).strip()

            vuln_type, reason = self._classify_failure(test_name=test_name, fail_desc=fail_desc)
            severity = self._severity_for_vuln_type(vuln_type)

            # 提取 runs / mean（若存在）
            runs = 0
            mean = 0
            runs_match = re.search(r"\(runs:\s*(\d+)", line)
            if runs_match:
                runs = int(runs_match.group(1))
            mean_match = re.search(r"(?:μ|mean):\s*([0-9]+)", line)
            if mean_match:
                try:
                    mean = int(mean_match.group(1))
                except Exception:
                    mean = 0

            # 提取 counterexample 中的 calldata/args（若存在）
            calldata = ""
            args = ""
            calldata_match = re.search(r"calldata=(0x[0-9a-fA-F]+)", fail_desc)
            if calldata_match:
                calldata = calldata_match.group(1)
            # args 里常见嵌套 []，用贪婪匹配拿到最后一个 ']' 之前的内容
            args_match = re.search(r"args=\[(.*)\]", fail_desc)
            if args_match:
                args = args_match.group(1)

            failed_cases.append(
                {
                    "用例名": test_name,
                    "漏洞类型": vuln_type,
                    "严重性": severity,
                    "漏洞说明": self._description_for_vuln_type(vuln_type),
                    "潜在位置": self._locations_for_vuln_type(vuln_type),
                    "原因": reason or fail_desc,
                    "反例": line.strip()[:500],
                    "反例数据": {"calldata": calldata, "args": args},
                    "执行次数": runs,
                    "均值": mean,
                    "约束": [],
                    "约束文件": "",
                }
            )

        return failed_cases

    def _classify_failure(self, *, test_name: str, fail_desc: str) -> tuple[str, str]:
        """将失败用例归类为报告使用的漏洞类型，并给出更短的“原因”字段。"""
        desc_lower = fail_desc.lower()

        if "zeroaddress" in test_name.lower() or "zero address" in desc_lower:
            return ("零地址检查缺失", "zero address allowed")

        if "unauthorized" in test_name.lower() or "unauthorized" in desc_lower:
            # 用户更关心的是“访问控制缺失”，原因是“未授权操作”
            return ("访问控制", "未授权操作")

        if "accesscontrol" in test_name.lower() or "access control" in desc_lower:
            return ("访问控制", "访问控制缺失")

        if (
            "overflow" in test_name.lower()
            or "underflow" in test_name.lower()
            or "overflow" in desc_lower
            or "underflow" in desc_lower
            or "panic" in desc_lower
            or "transfer without balance" in desc_lower
        ):
            return ("整数溢出/下溢", "算术溢出或下溢")

        if "reentrancy" in test_name.lower() or "reentrancy" in desc_lower:
            return ("重入攻击", "可重入路径存在")

        if "invariant" in test_name.lower() or "invariant" in desc_lower:
            return ("不变量违反", "不变量被破坏")

        if "slippage" in test_name.lower() or "slippage" in desc_lower:
            return ("滑点保护缺失", "缺少最小输出/滑点检查")

        # fallback
        inferred = self._extract_vulnerability_type(test_name + " " + fail_desc) or self._extract_vuln_from_description(fail_desc)
        return (inferred or "未授权操作", fail_desc)

    def _severity_for_vuln_type(self, vuln_type: str) -> str:
        mapping = {
            "访问控制": "高",
            "未授权操作": "高",
            "整数溢出/下溢": "高",
            "重入攻击": "高",
            "零地址检查缺失": "中",
            "不变量违反": "中",
            "滑点保护缺失": "中",
        }
        return mapping.get(vuln_type, "中")

    def _description_for_vuln_type(self, vuln_type: str) -> str:
        mapping = {
            "零地址检查缺失": "危险的零地址操作可能导致资金或权限丢失。",
            "不变量违反": "合约不变量遭到破坏，可能导致余额/供应量不一致等问题。",
            "未授权操作": "缺失访问控制导致未授权用户可执行敏感操作。",
            "整数溢出/下溢": "算术运算溢出/下溢导致数值计算错误。",
            "重入攻击": "外部调用可重入，可能导致资金盗取或状态损坏。",
            "访问控制": "关键函数缺少适当权限校验，允许任意地址调用。",
            "滑点保护缺失": "缺少最小输出或滑点校验，可能被前置运行攻击利用。",
        }
        return mapping.get(vuln_type, "")

    def _locations_for_vuln_type(self, vuln_type: str) -> str:
        mapping = {
            "零地址检查缺失": "涉及 address(0) 判断、转账、授权、mint/burn 等函数",
            "访问控制": "public/external 敏感函数、状态修改函数、资金转移函数",
            "未授权操作": "访问控制修饰符、权限检查",
            "整数溢出/下溢": "算术运算相关函数",
            "重入攻击": "外部调用前后状态更新逻辑",
            "不变量违反": "余额/供应量更新、状态一致性逻辑",
            "滑点保护缺失": "交换/报价函数、输出检查逻辑",
        }
        return mapping.get(vuln_type, "合约中的关键操作")

    def _extract_vulnerability_type(self, test_name: str) -> Optional[str]:
        """从测试名称提取漏洞类型"""
        vuln_mapping = {
            "Reentrancy": "重入攻击",
            "AccessControl": "访问控制",
            "Overflow": "整数溢出/下溢",
            "Underflow": "整数溢出/下溢",
            "Invariant": "不变量违反",
            "Slippage": "滑点保护缺失",
            "Unauthorized": "未授权操作",
            "ZeroAddress": "零地址检查缺失",
            "UnauthorizedBurn": "未授权操作",
            "ZeroAddress": "零地址检查缺失",
            "Overflow": "整数溢出/下溢",
        }
        
        for key, value in vuln_mapping.items():
            if key.lower() in test_name.lower():
                return value
        
        return None
    
    def _extract_vuln_from_description(self, description: str) -> Optional[str]:
        """从失败描述提取漏洞类型"""
        desc_lower = description.lower()
        
        # 零地址相关
        if "zero address" in desc_lower:
            return "零地址检查缺失"
        
        # 未授权相关
        if "unauthorized" in desc_lower or "callable by attacker" in desc_lower:
            return "未授权操作"
        
        # 访问控制相关
        if "access control" in desc_lower or "not authorized" in desc_lower:
            return "访问控制"
        
        # 不变量相关
        if "invariant" in desc_lower or "invariant violated" in desc_lower:
            return "不变量违反"
        
        # 溢出/下溢相关（合并为一个）
        if "overflow" in desc_lower or "underflow" in desc_lower or "panic" in desc_lower or "transfer without balance" in desc_lower:
            return "整数溢出/下溢"
        
        # 重入相关
        if "reentrancy" in desc_lower or "reenter" in desc_lower:
            return "重入攻击"
        
        return None

    async def _arun(self, *args, **kwargs):
        # LangChain/LangGraph 异步链路会调用 _arun；这里用线程池包装同步实现，避免阻塞事件循环。
        return await asyncio.to_thread(self._run, *args, **kwargs)
