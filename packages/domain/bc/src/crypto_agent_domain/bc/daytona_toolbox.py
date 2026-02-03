from __future__ import annotations

import io
import os
import shlex
import tarfile
import threading
import uuid
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

DEFAULT_BC_TOOLBOX_SNAPSHOT = "bc-toolbox-v1-built"
DEFAULT_SANDBOX_PURPOSE = "toolbox"

_HTTP_ENV_LOCK = threading.Lock()


@dataclass(frozen=True)
class ExecResult:
    exit_code: int
    output: str


def _bool_env(name: str, default: bool) -> bool:
    val = os.getenv(name)
    if val is None:
        return default
    return val.strip().lower() in {"1", "true", "yes", "y", "on"}


def use_daytona() -> bool:
    # Keep consistent with pqc agent.
    if not _bool_env("USE_DAYTONA", True):
        return False
    # If there is no API key, we can't use Daytona anyway.
    return bool(os.getenv("DAYTONA_API_KEY"))


def get_snapshot_name() -> str:
    return (
        os.getenv("BC_SANDBOX_SNAPSHOT")
        or os.getenv("BC_TOOLBOX_SNAPSHOT")
        or os.getenv("BC_SECURITY_PROOF_SANDBOX_SNAPSHOT")
        or DEFAULT_BC_TOOLBOX_SNAPSHOT
    )


def get_sandbox_name(thread_id: str, *, purpose: str = DEFAULT_SANDBOX_PURPOSE) -> str:
    # One shared toolbox sandbox per thread by default.
    return f"{thread_id}-bc-{purpose}-sandbox"


def _legacy_sandbox_names(thread_id: str) -> list[str]:
    # Historical name used when only security_proof used the toolbox sandbox.
    return [f"{thread_id}-bc-security-proof-sandbox"]


def _get_thread_id() -> str:
    try:
        from langgraph.config import get_config

        cfg = get_config()
        configurable = cfg.get("configurable", {}) if isinstance(cfg, dict) else {}
        thread_id = configurable.get("thread_id")
        if thread_id:
            return str(thread_id)
    except Exception:
        pass
    return os.getenv("BC_THREAD_ID") or "default"


def _daytona_client():
    # Lazy import so this module doesn't hard-require the SDK at import time in local-only dev.
    from daytona import Daytona, DaytonaConfig

    return Daytona(DaytonaConfig(api_key=os.getenv("DAYTONA_API_KEY")))


def get_or_create_toolbox_sandbox(
    *, thread_id: Optional[str] = None, purpose: str = DEFAULT_SANDBOX_PURPOSE
):
    from daytona import CreateSandboxFromSnapshotParams, DaytonaNotFoundError

    thread_id = thread_id or _get_thread_id()
    sandbox_name = get_sandbox_name(thread_id, purpose=purpose)
    snapshot = get_snapshot_name()

    daytona = _daytona_client()
    try:
        sandbox = daytona.get(sandbox_name)
        if getattr(sandbox, "state", None) == "Stopped":
            daytona.start(sandbox)
            sandbox = daytona.get(sandbox_name)
        return sandbox
    except DaytonaNotFoundError:
        # If an old sandbox exists under a legacy name, reuse it instead of creating a new one.
        for legacy in _legacy_sandbox_names(thread_id):
            try:
                sandbox = daytona.get(legacy)
                if getattr(sandbox, "state", None) == "Stopped":
                    daytona.start(sandbox)
                    sandbox = daytona.get(legacy)
                return sandbox
            except DaytonaNotFoundError:
                continue
        return daytona.create(
            CreateSandboxFromSnapshotParams(name=sandbox_name, snapshot=snapshot)
        )


def exec_in_sandbox(sandbox: Any, command: str, *, timeout: int = 30 * 60) -> ExecResult:
    result = sandbox.process.exec(command, timeout=timeout)
    return ExecResult(exit_code=result.exit_code, output=result.result or "")


def _as_bytes(content: Any) -> bytes:
    if isinstance(content, (bytes, bytearray)):
        return bytes(content)
    if content is None:
        return b""
    return str(content).encode("utf-8")


@contextmanager
def _no_proxy_for_daytona_toolbox():
    """
    Ensure httpx (used internally by daytona SDK for toolbox calls) does not route
    localhost/toolbox traffic through a corporate/system HTTP proxy.

    This is a common cause of `502 Bad Gateway` for URLs like:
    `http://proxy.localhost:4000/toolbox/.../files/bulk-upload`.
    """

    keys = (
        "HTTP_PROXY",
        "HTTPS_PROXY",
        "ALL_PROXY",
        "NO_PROXY",
        "http_proxy",
        "https_proxy",
        "all_proxy",
        "no_proxy",
    )
    with _HTTP_ENV_LOCK:
        saved = {k: os.environ.get(k) for k in keys}
        try:
            # Clear proxy settings and explicitly mark common local hosts as no-proxy.
            for k in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
                os.environ.pop(k, None)
            no_proxy = ",".join(
                [
                    "127.0.0.1",
                    "localhost",
                    "proxy.localhost",
                    "*.localhost",
                    "registry",
                    "api",
                    "proxy",
                ]
            )
            os.environ["NO_PROXY"] = no_proxy
            os.environ["no_proxy"] = no_proxy
            yield
        finally:
            for k, v in saved.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v


def upload_bytes(sandbox: Any, remote_path: str, content: bytes) -> None:
    from daytona import FileUpload

    with _no_proxy_for_daytona_toolbox():
        sandbox.fs.upload_files([FileUpload(source=content, destination=remote_path)])


def download_bytes(sandbox: Any, remote_path: str) -> bytes:
    from daytona import FileDownloadRequest

    with _no_proxy_for_daytona_toolbox():
        responses = sandbox.fs.download_files([FileDownloadRequest(source=remote_path)])
    if not responses:
        raise FileNotFoundError(remote_path)
    resp0 = responses[0]
    return _as_bytes(getattr(resp0, "result", None))


def new_remote_job_dir(prefix: str) -> str:
    return f"/tmp/bc_agent/{prefix}/{uuid.uuid4().hex}"


def tar_gz_dir_bytes(src_dir: Path) -> bytes:
    src_dir = src_dir.resolve()
    if not src_dir.is_dir():
        raise NotADirectoryError(str(src_dir))

    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tf:
        tf.add(src_dir, arcname=".")
    return buf.getvalue()


def upload_dir_as_tar(
    sandbox: Any,
    *,
    local_dir: Path,
    remote_dir: str,
    remote_tar_path: Optional[str] = None,
    timeout: int = 5 * 60,
) -> None:
    remote_tar_path = remote_tar_path or f"{remote_dir}/src.tgz"
    payload = tar_gz_dir_bytes(local_dir)

    exec_in_sandbox(sandbox, f"mkdir -p {shlex.quote(remote_dir)}", timeout=timeout)
    upload_bytes(sandbox, remote_tar_path, payload)
    extract_cmd = f"tar -xzf {shlex.quote(remote_tar_path)} -C {shlex.quote(remote_dir)}"
    res = exec_in_sandbox(sandbox, extract_cmd, timeout=timeout)
    if res.exit_code != 0:
        raise RuntimeError(f"Failed to extract source archive: {res.output}")


def upload_file(
    sandbox: Any,
    *,
    local_path: Path,
    remote_path: str,
    timeout: int = 60,
) -> None:
    local_path = local_path.resolve()
    if not local_path.is_file():
        raise FileNotFoundError(str(local_path))
    exec_in_sandbox(
        sandbox,
        f"mkdir -p {shlex.quote(str(Path(remote_path).parent))}",
        timeout=timeout,
    )
    upload_bytes(sandbox, remote_path, local_path.read_bytes())


def safe_env_prefix(env: dict[str, str]) -> str:
    parts: list[str] = ["env"]
    for k, v in env.items():
        if v is None:
            continue
        parts.append(f"{k}={v}")
    return " ".join(shlex.quote(p) for p in parts)
