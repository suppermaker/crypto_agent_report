from __future__ import annotations

import json
import os
import shlex
import subprocess
import tempfile
import asyncio
import urllib.request
import hashlib
import base64
from pathlib import Path
from typing import ClassVar, Optional

from pydantic import BaseModel, Field
from langchain_core.tools import BaseTool
from dotenv import load_dotenv

load_dotenv()


class GPTScanInput(BaseModel):
    """Input schema for GPTScan docker tool."""

    source_code: Optional[str] = Field(
        None, description="Solidity 源码字符串（用户直接输入时使用）"
    )
    source_path: Optional[str] = Field(
        None, description="本地 Solidity 工程目录路径（单文件需传入其父目录）"
    )
    source_filename: Optional[str] = Field(
        "Contract.sol", description="当使用 source_code 时写入的文件名"
    )
    output_path: Optional[str] = Field(
        None, description="可选：输出 JSON 的本地路径；为空则使用临时文件"
    )
    openai_api_key: Optional[str] = Field(
        None, description="可选：覆盖环境变量 OPENAI_API_KEY"
    )
    openai_api_base: Optional[str] = Field(
        None, description="可选：覆盖环境变量 OPENAI_API_BASE"
    )
    qwen_model: Optional[str] = Field(
        None, description="可选：覆盖环境变量 QWEN_MODEL"
    )
    docker_image: Optional[str] = Field(
        None, description="可选：GPTScan Docker 镜像名（默认 GPTSCAN_IMAGE 或 gptscan-qwen）"
    )
    return_logs: Optional[bool] = Field(
        False, description="是否在返回结果中包含 GPTScan 运行日志"
    )


class GPTScanDockerTool(BaseTool):
    name: ClassVar[str] = "gptscan_docker_scan"
    description: ClassVar[str] = "使用 GPTScan Docker 镜像对 Solidity 工程进行漏洞检测，并返回 JSON 结果"
    args_schema: ClassVar[type[GPTScanInput]] = GPTScanInput

    def _error_payload(
        self,
        *,
        message: str,
        log: str = "",
        stderr: str = "",
        return_logs: bool = True,
    ) -> str:
        # Keep logs bounded so tool output doesn't explode the frontend context.
        log = (log or "").strip()
        stderr = (stderr or "").strip()
        if len(log) > 4000:
            log = log[-4000:] + "\n...(truncated)..."
        if len(stderr) > 4000:
            stderr = stderr[-4000:] + "\n...(truncated)..."

        result = {"status": "error", "message": message, "results": []}
        if return_logs:
            return json.dumps(
                {"status": "error", "message": message, "log": log, "stderr": stderr, "result": result},
                ensure_ascii=False,
            )
        return json.dumps(result, ensure_ascii=False)

    def _clip_text(self, text: str, limit: int = 2500) -> str:
        s = (text or "").strip()
        if not s:
            return ""
        if len(s) <= limit:
            return s
        return s[-limit:] + "\n...(truncated)..."

    def _parse_json_or_error(self, *, content: str, context: str) -> dict:
        text = (content or "").strip()
        if not text:
            raise ValueError(f"{context}: 输出文件为空")
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            # Best-effort salvage: try to extract a JSON object/array embedded in text.
            for left, right in (("{", "}"), ("[", "]")):
                start = text.find(left)
                end = text.rfind(right)
                if start != -1 and end != -1 and end > start:
                    snippet = text[start : end + 1]
                    try:
                        return json.loads(snippet)
                    except Exception:
                        continue
            raise ValueError(f"{context}: 输出不是有效 JSON（前 200 字符: {text[:200]!r}）")

    def _extract_last_exception_line(self, log: str) -> str:
        lines = (log or "").splitlines()
        patterns = (
            "MaxRetryError",
            "NameResolutionError",
            "NewConnectionError",
            "ConnectionError",
            "ReadTimeout",
            "ConnectTimeout",
            "SSLError",
            "ProxyError",
            "RemoteDisconnected",
        )
        for line in reversed(lines):
            s = line.strip()
            if not s:
                continue
            if any(p in s for p in patterns):
                return s
        for line in reversed(lines):
            s = line.strip()
            if s:
                return s
        return ""

    def _ensure_tiktoken_cache_dir(self) -> Path:
        """
        Ensure cl100k_base.tiktoken exists on the host so scanners don't try to fetch
        it from `openaipublic.blob.core.windows.net` at runtime (often blocked in sandboxes).
        """
        def looks_like_tiktoken_bpe(contents: bytes) -> bool:
            if not contents or len(contents) < 1024:
                return False
            head = contents[:4096]
            if b"\n" not in head:
                return False
            checked = 0
            for line in head.splitlines():
                if not line:
                    continue
                parts = line.split()
                if len(parts) != 2:
                    return False
                token, rank = parts
                if not rank.isdigit():
                    return False
                try:
                    base64.b64decode(token, validate=True)
                except Exception:
                    return False
                checked += 1
                if checked >= 3:
                    return True
            return False

        cache_dir = Path("/tmp/cryptoagent-tiktoken-cache")
        cache_dir.mkdir(parents=True, exist_ok=True)
        url = "https://openaipublic.blob.core.windows.net/encodings/cl100k_base.tiktoken"
        # Newer tiktoken versions validate this hash; older versions may not.
        expected_sha256 = "223921b76ee99bde995b7ff738513eef100fb51d18c93597a113bcffe865b2a7"
        cache_key = hashlib.sha1(url.encode()).hexdigest()
        target = cache_dir / cache_key
        if target.exists() and target.stat().st_size > 1024:
            try:
                data = target.read_bytes()
                if hashlib.sha256(data).hexdigest() == expected_sha256 or looks_like_tiktoken_bpe(data):
                    return cache_dir
                target.unlink(missing_ok=True)
            except Exception:
                # If we can't read/validate, fall through to re-create.
                pass

        # Try to source the file from local, pre-bundled copies first (no network needed).
        candidate_paths: list[Path] = []
        env_candidate = os.getenv("TIKTOKEN_CL100K_BASE_PATH", "").strip()
        if env_candidate:
            candidate_paths.append(Path(env_candidate).expanduser())
        home = Path.home()
        candidate_paths.extend(
            [
                # Common on remote dev environments.
                *home.glob(".vscode-server/extensions/github.copilot-chat-*/dist/cl100k_base.tiktoken"),
                *home.glob(".vscode/extensions/github.copilot-chat-*/dist/cl100k_base.tiktoken"),
            ]
        )
        for candidate in candidate_paths:
            try:
                if candidate.exists() and candidate.is_file() and candidate.stat().st_size > 1024:
                    data = candidate.read_bytes()
                    if hashlib.sha256(data).hexdigest() == expected_sha256 or looks_like_tiktoken_bpe(data):
                        target.write_bytes(data)
                        # Also keep a human-readable filename for debugging.
                        (cache_dir / "cl100k_base.tiktoken").write_bytes(data)
                        return cache_dir
            except Exception:
                continue

        # Fall back to download (best-effort).
        try:
            with urllib.request.urlopen(url, timeout=30) as resp:
                data = resp.read()
            if data and (hashlib.sha256(data).hexdigest() == expected_sha256 or looks_like_tiktoken_bpe(data)):
                target.write_bytes(data)
                (cache_dir / "cl100k_base.tiktoken").write_bytes(data)
        except Exception:
            # Best-effort: if download fails, the run may still succeed if cache already exists
            # in the container or the scanner doesn't use tiktoken.
            pass
        return cache_dir

    def _run_local_docker_scan(
        self,
        *,
        src: Path,
        out_path: Path,
        image: str,
        api_key: str,
        api_base: str,
        model: str,
        return_logs: bool,
    ) -> str:
        tiktoken_dir = self._ensure_tiktoken_cache_dir()
        container_src = "/workspace/source"
        container_out = f"/workspace/out/{out_path.name}"
        container_tiktoken_cache = "/tmp/tiktoken_cache"

        cmd = [
            "docker",
            "run",
            "--rm",
            "-e",
            f"OPENAI_API_KEY={api_key}",
            "-e",
            f"OPENAI_API_BASE={api_base}",
            "-e",
            f"QWEN_MODEL={model}",
            "-e",
            f"TIKTOKEN_CACHE_DIR={container_tiktoken_cache}",
            "-v",
            f"{src}:{container_src}:ro",
            "-v",
            f"{out_path.parent}:/workspace/out",
            "-v",
            f"{tiktoken_dir}:{container_tiktoken_cache}:ro",
            image,
            container_src,
            container_out,
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)
        if not out_path.exists():
            last_exc = self._extract_last_exception_line(result.stdout + "\n" + result.stderr)
            return self._error_payload(
                message=(
                    "GPTScan 未生成输出文件。"
                    f"exit_code={result.returncode}"
                    + (f"；{last_exc}" if last_exc else "")
                ),
                log=result.stdout,
                stderr=result.stderr,
                return_logs=bool(return_logs),
            )

        content = out_path.read_text(encoding="utf-8", errors="ignore")
        try:
            parsed = self._parse_json_or_error(content=content, context="GPTScan docker 输出")
        except Exception as e:
            last_exc = self._extract_last_exception_line(result.stdout + "\n" + result.stderr)
            return self._error_payload(
                message=str(e) + (f"；{last_exc}" if last_exc else ""),
                log=result.stdout,
                stderr=result.stderr,
                return_logs=bool(return_logs),
            )

        if return_logs:
            payload = {
                "exit_code": result.returncode,
                # Keep stdout/stderr small to avoid bloating downstream agent context
                "log": self._clip_text(result.stdout or ""),
                "stderr": self._clip_text(result.stderr or ""),
                "result": parsed,
            }
            return json.dumps(payload, ensure_ascii=False)
        # Keep a stable schema: include both top-level fields and a nested `result`
        # so downstream callers can use either `scan_result` or `scan_result["result"]`.
        compact = dict(parsed) if isinstance(parsed, dict) else {"results": parsed}
        compact["result"] = parsed
        return json.dumps(compact, ensure_ascii=False)
        
    def _run(
        self,
        source_code: Optional[str] = None,
        source_path: Optional[str] = None,
        source_filename: Optional[str] = None,
        output_path: Optional[str] = None,
        openai_api_key: Optional[str] = None,
        openai_api_base: Optional[str] = None,
        qwen_model: Optional[str] = None,
        docker_image: Optional[str] = None,
        return_logs: Optional[bool] = True,
    ) -> str:
        tmp_src_dir: Optional[tempfile.TemporaryDirectory] = None
        tmp_dir: Optional[tempfile.TemporaryDirectory] = None
        try:
            if source_code:
                tmp_src_dir = tempfile.TemporaryDirectory()
                src = Path(tmp_src_dir.name)
                filename = source_filename or "Contract.sol"
                if not filename.endswith(".sol"):
                    filename = f"{filename}.sol"
                (src / filename).write_text(source_code, encoding="utf-8")
            else:
                if not source_path:
                    raise ValueError("必须提供 source_code 或 source_path")
                src = Path(source_path).expanduser().resolve()
                if not src.exists():
                    raise FileNotFoundError(f"source_path 不存在: {src}")
                if src.is_file():
                    src = src.parent

            # We use Qwen (DashScope compatible) in this project:
            # - Prefer QWEN_API_KEY to avoid accidentally picking up a stale OPENAI_API_KEY.
            # - Still allow explicit override via `openai_api_key` for testing/compat.
            api_key = (
                openai_api_key
                or os.getenv("QWEN_API_KEY")
                or os.getenv("DASHSCOPE_API_KEY")
                or os.getenv("OPENAI_API_KEY")
            )
            if not api_key:
                raise ValueError("缺少 QWEN_API_KEY（或 DASHSCOPE_API_KEY / OPENAI_API_KEY）")

            image = docker_image or os.getenv("GPTSCAN_IMAGE") or "gptscan-qwen"
            api_base = (
                openai_api_base
                or os.getenv("OPENAI_API_BASE")
                or os.getenv("OPENAI_BASE_URL")
                or os.getenv("QWEN_BASE_URL")
                or os.getenv("DASHSCOPE_BASE_URL")
                or ""
            )
            # If using DashScope/Qwen keys but base URL is missing, fall back to the
            # commonly used OpenAI-compatible endpoint to avoid connection errors.
            if not api_base and (os.getenv("QWEN_API_KEY") or os.getenv("DASHSCOPE_API_KEY")):
                api_base = "https://dashscope.aliyuncs.com/compatible-mode/v1"

            model = qwen_model or os.getenv("QWEN_MODEL") or "qwen-plus"

            out_path: Path
            if output_path:
                out_path = Path(output_path).expanduser().resolve()
                out_path.parent.mkdir(parents=True, exist_ok=True)
            else:
                tmp_dir = tempfile.TemporaryDirectory()
                out_path = Path(tmp_dir.name) / "out.json"

            # Prefer Daytona sandbox (snapshot: bc-toolbox-v1-built) when available.
            use_daytona = False
            try:
                from crypto_agent_domain.bc.daytona_toolbox import (
                    download_bytes,
                    exec_in_sandbox,
                    get_or_create_toolbox_sandbox,
                    new_remote_job_dir,
                    safe_env_prefix,
                    upload_dir_as_tar,
                    use_daytona as _use_daytona,
                )

                use_daytona = _use_daytona()
            except Exception:
                use_daytona = False

            if use_daytona:
                sandbox = get_or_create_toolbox_sandbox()
                remote_job = new_remote_job_dir("gptscan")
                remote_src = f"{remote_job}/source"
                remote_out = f"{remote_job}/out.json"
                remote_tiktoken_dir = f"{remote_job}/tiktoken_cache"
                tiktoken_url = "https://openaipublic.blob.core.windows.net/encodings/cl100k_base.tiktoken"
                tiktoken_cache_key = hashlib.sha1(tiktoken_url.encode()).hexdigest()
                remote_tiktoken_file = f"{remote_tiktoken_dir}/{tiktoken_cache_key}"
                remote_tiktoken_debug_file = f"{remote_tiktoken_dir}/cl100k_base.tiktoken"

                exec_in_sandbox(sandbox, f"mkdir -p {shlex.quote(remote_src)}")
                upload_dir_as_tar(sandbox, local_dir=src, remote_dir=remote_src)

                # Preload tiktoken encoding file into the sandbox to avoid outbound fetches.
                try:
                    from crypto_agent_domain.bc.daytona_toolbox import upload_bytes

                    exec_in_sandbox(sandbox, f"mkdir -p {shlex.quote(remote_tiktoken_dir)}")
                    local_cache_dir = self._ensure_tiktoken_cache_dir()
                    local_file = local_cache_dir / tiktoken_cache_key
                    if local_file.exists() and local_file.stat().st_size > 1024:
                        upload_bytes(sandbox, remote_tiktoken_file, local_file.read_bytes())
                        # Best-effort: keep a debug-named copy too.
                        upload_bytes(sandbox, remote_tiktoken_debug_file, local_file.read_bytes())
                except Exception:
                    pass

                env_prefix = safe_env_prefix(
                    {
                        "OPENAI_API_KEY": api_key,
                        "OPENAI_API_BASE": api_base,
                        "QWEN_MODEL": model,
                        "TIKTOKEN_CACHE_DIR": remote_tiktoken_dir,
                    }
                )
                cmd = (
                    f"sh -lc {shlex.quote(f'{env_prefix} bc-toolbox gptscan {shlex.quote(remote_src)} {shlex.quote(remote_out)}')}"
                )
                result = exec_in_sandbox(sandbox, cmd, timeout=30 * 60)

                try:
                    content_bytes = download_bytes(sandbox, remote_out)
                except Exception:
                    last_exc = self._extract_last_exception_line(result.output or "")
                    # If sandbox cannot reach the model API, fall back to local docker by default.
                    if os.getenv("GPTSCAN_FALLBACK_TO_LOCAL_DOCKER", "1").strip().lower() in {"1", "true", "yes", "y"}:
                        return self._run_local_docker_scan(
                            src=src,
                            out_path=out_path,
                            image=image,
                            api_key=api_key,
                            api_base=api_base,
                            model=model,
                            return_logs=bool(return_logs),
                        )
                    return self._error_payload(
                        message=(
                            "GPTScan 未生成输出文件（Daytona）。"
                            f"exit_code={result.exit_code}"
                            + (f"；{last_exc}" if last_exc else "")
                        ),
                        log=result.output or "",
                        stderr="",
                        return_logs=bool(return_logs),
                    )

                if not content_bytes or not content_bytes.strip():
                    last_exc = self._extract_last_exception_line(result.output or "")
                    if os.getenv("GPTSCAN_FALLBACK_TO_LOCAL_DOCKER", "1").strip().lower() in {"1", "true", "yes", "y"}:
                        return self._run_local_docker_scan(
                            src=src,
                            out_path=out_path,
                            image=image,
                            api_key=api_key,
                            api_base=api_base,
                            model=model,
                            return_logs=bool(return_logs),
                        )
                    return self._error_payload(
                        message=(
                            "GPTScan 输出文件为空（Daytona）。"
                            f"exit_code={result.exit_code}"
                            + (f"；{last_exc}" if last_exc else "")
                        ),
                        log=result.output or "",
                        stderr="",
                        return_logs=bool(return_logs),
                    )
                out_path.write_bytes(content_bytes)

                content = out_path.read_text(encoding="utf-8", errors="ignore")
                try:
                    parsed = self._parse_json_or_error(
                        content=content, context="GPTScan Daytona 输出"
                    )
                except Exception as e:
                    last_exc = self._extract_last_exception_line(result.output or "")
                    if os.getenv("GPTSCAN_FALLBACK_TO_LOCAL_DOCKER", "1").strip().lower() in {"1", "true", "yes", "y"}:
                        return self._run_local_docker_scan(
                            src=src,
                            out_path=out_path,
                            image=image,
                            api_key=api_key,
                            api_base=api_base,
                            model=model,
                            return_logs=bool(return_logs),
                        )
                    return self._error_payload(
                        message=str(e) + (f"；{last_exc}" if last_exc else ""),
                        log=result.output or "",
                        stderr="",
                        return_logs=bool(return_logs),
                    )

                if return_logs:
                    payload = {
                        "exit_code": result.exit_code,
                        # Keep sandbox output small to avoid bloating downstream agent context
                        "log": self._clip_text(result.output or ""),
                        "stderr": "",
                        "result": parsed,
                    }
                    return json.dumps(payload, ensure_ascii=False)
                compact = dict(parsed) if isinstance(parsed, dict) else {"results": parsed}
                compact["result"] = parsed
                return json.dumps(compact, ensure_ascii=False)

            container_src = "/workspace/source"
            container_out = f"/workspace/out/{out_path.name}"

            cmd = [
                "docker",
                "run",
                "--rm",
                "-e",
                f"OPENAI_API_KEY={api_key}",
                "-e",
                f"OPENAI_API_BASE={api_base}",
                "-e",
                f"QWEN_MODEL={model}",
                "-v",
                f"{src}:{container_src}:ro",
                "-v",
                f"{out_path.parent}:/workspace/out",
                image,
                container_src,
                container_out,
            ]

            return self._run_local_docker_scan(
                src=src,
                out_path=out_path,
                image=image,
                api_key=api_key,
                api_base=api_base,
                model=model,
                return_logs=bool(return_logs),
            )
        except Exception as e:
            return self._error_payload(
                message=str(e),
                log="",
                stderr="",
                return_logs=bool(return_logs),
            )
        finally:
            if tmp_dir is not None:
                tmp_dir.cleanup()
            if tmp_src_dir is not None:
                tmp_src_dir.cleanup()

    async def _arun(self, *args, **kwargs):
        # LangChain/LangGraph 异步链路会调用 _arun；这里用线程池包装同步实现，避免阻塞事件循环。
        return await asyncio.to_thread(self._run, *args, **kwargs)
