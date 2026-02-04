from __future__ import annotations

import os
import shlex
import string
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Callable, Generator, List, Tuple

from daytona import (
    CreateSandboxFromSnapshotParams,
    Daytona,
    DaytonaConfig,
    DaytonaError,
    Sandbox,
)
from daytona_api_client_async import SandboxState
from deepagents.backends.protocol import (
    ExecuteResponse,
    FileDownloadResponse,
    FileUploadResponse,
    SandboxBackendProtocol,
)
from deepagents.backends.sandbox import BaseSandbox
from langgraph.config import get_config
from langgraph.prebuilt import ToolRuntime

from crypto_agent_core.runtime.context import ThreadStateContext


class DaytonaBackend(BaseSandbox):
    """Daytona backend implementation conforming to SandboxBackendProtocol.

    This implementation inherits all file operation methods from BaseSandbox
    and only implements the execute() method using Daytona's API.
    """

    def __init__(self, sandbox: Sandbox) -> None:
        """Initialize the DaytonaBackend with a Daytona sandbox client.

        Args:
            sandbox: Daytona sandbox instance
        """
        self._sandbox = sandbox
        self._timeout: int = 30 * 60  # 30 mins
        self.base_workdir = "/home/daytona/skills"

    @property
    def id(self) -> str:
        """Unique identifier for the sandbox backend."""
        return self._sandbox.id

    def execute(
        self,
        command: str,
    ) -> ExecuteResponse:
        """Execute a command in the sandbox and return ExecuteResponse.

        Args:
            command: Full shell command string to execute.

        Returns:
            ExecuteResponse with combined output, exit code, optional signal, and truncation flag.
        """
        result = self._sandbox.process.exec(command, timeout=self._timeout)

        return ExecuteResponse(
            output=result.result,  # Daytona combines stdout/stderr
            exit_code=result.exit_code,
            truncated=False,
        )

    def download_files(self, paths: list[str]) -> list[FileDownloadResponse]:
        """Download multiple files from the Daytona sandbox.

        Leverages Daytona's native batch download API for efficiency.
        Supports partial success - individual downloads may fail without
        affecting others.

        Args:
            paths: List of file paths to download.

        Returns:
            List of FileDownloadResponse objects, one per input path.
            Response order matches input order.

        TODO: Map Daytona API error strings to standardized FileOperationError codes.
        Currently only implements happy path.
        """

        # Create batch download request using Daytona's native batch API
        from daytona import FileDownloadRequest

        fixed_paths = []
        for p in paths:
            # 如果是相对路径，自动拼接上 base_workdir
            if not p.startswith("/"):
                fixed_path = f"{self.base_workdir}/{p}"
            else:
                fixed_path = p
            fixed_paths.append(fixed_path)

        # print(f"DEBUG: Fixed Daytona paths: {fixed_paths}")  # 再次确认

        download_requests = [FileDownloadRequest(source=path) for path in fixed_paths]
        daytona_responses = self._sandbox.fs.download_files(download_requests)

        return [
            FileDownloadResponse(
                path=resp.source,
                content=resp.result,
                error=None,
            )
            for resp in daytona_responses
        ]

    def upload_files(self, files: list[tuple[str, bytes]]) -> list[FileUploadResponse]:
        """Upload multiple files to the Daytona sandbox.

        Leverages Daytona's native batch upload API for efficiency.
        Supports partial success - individual uploads may fail without
        affecting others.

        Args:
            files: List of (path, content) tuples to upload.

        Returns:
            List of FileUploadResponse objects, one per input file.
            Response order matches input order.

        TODO: Map Daytona API error strings to standardized FileOperationError codes.
        Currently only implements happy path.
        """
        from daytona import FileUpload

        # Create batch upload request using Daytona's native batch API
        upload_requests = [
            FileUpload(source=content, destination=path) for path, content in files
        ]
        self._sandbox.fs.upload_files(upload_requests)

        # TODO: Check if Daytona returns error info and map to FileOperationError codes
        return [FileUploadResponse(path=path, error=None) for path, _ in files]


def _run_sandbox_setup(backend: SandboxBackendProtocol, setup_script_path: str) -> None:
    """Run users setup script in sandbox with env var expansion.

    Args:
        backend: Sandbox backend instance
        setup_script_path: Path to setup script file
    """
    script_path = Path(setup_script_path)
    if not script_path.exists():
        msg = f"Setup script not found: {setup_script_path}"
        raise FileNotFoundError(msg)

    print(f"[dim]Running setup script: {setup_script_path}...[/dim]")

    # Read script content
    script_content = script_path.read_text()

    # Expand ${VAR} syntax using local environment
    template = string.Template(script_content)
    expanded_script = template.safe_substitute(os.environ)

    # Execute in sandbox with 5-minute timeout
    result = backend.execute(f"bash -c {shlex.quote(expanded_script)}")

    if result.exit_code != 0:
        print(f"[red]❌ Setup script failed (exit {result.exit_code}):[/red]")
        print(f"[dim]{result.output}[/dim]")
        msg = "Setup failed - aborting"
        raise RuntimeError(msg)

    print("[green]✓ Setup complete[/green]")


@contextmanager
def create_daytona_sandbox(
    *, sandbox_id: str | None = None, setup_script_path: str | None = None
) -> Generator[SandboxBackendProtocol, None, None]:
    """Create Daytona sandbox.

    Args:
        sandbox_id: Optional existing sandbox ID to reuse
        setup_script_path: Optional path to setup script to run after sandbox starts

    Yields:
        (DaytonaBackend, sandbox_id)

    Note:
        Connecting to existing Daytona sandbox by ID may not be supported yet.
        If sandbox_id is provided, this will raise NotImplementedError.
    """
    from daytona import Daytona, DaytonaConfig

    sandbox = None

    api_key = os.environ.get("DAYTONA_API_KEY")
    if not api_key:
        msg = "DAYTONA_API_KEY environment variable not set"
        raise ValueError(msg)

    print("[yellow]Starting Daytona sandbox...[/yellow]")
    daytona = Daytona(DaytonaConfig(api_key=api_key))
    if sandbox_id:
        try:
            sandbox = daytona.get(sandbox_id)
        except DaytonaError as e:
            print(f"连接失败: {e}")
    else:
        sandbox = daytona.create()
        sandbox_id = sandbox.id

    # Poll until running (Daytona requires this)
    for _ in range(90):  # 180s timeout (90 * 2s)
        # Check if sandbox is ready by attempting a simple command
        try:
            result = sandbox.process.exec("echo ready", timeout=5)
            if result.exit_code == 0:
                break
        except Exception:
            pass
        time.sleep(2)
    else:
        try:
            # Clean up if possible
            sandbox.delete()
        finally:
            msg = "Daytona sandbox failed to start within 180 seconds"
            raise RuntimeError(msg)

    backend = DaytonaBackend(sandbox)
    print(f"[green]✓ Daytona sandbox ready: {backend.id}[/green]")

    # Run setup script if provided
    if setup_script_path:
        _run_sandbox_setup(backend, setup_script_path)
    try:
        yield backend
    finally:
        print(f"[dim]Deleting Daytona sandbox {sandbox_id}...[/dim]")
        try:
            sandbox.delete()
            print(f"[dim]✓ Daytona sandbox {sandbox_id} terminated[/dim]")
        except Exception as e:
            print(f"[yellow]⚠ Cleanup failed: {e}[/yellow]")


def upload_agent_skills(
    backend, local_skills_root: str, remote_skills_root: str = "/home/daytona/skills"
):
    """
    递归扫描本地 skills 目录并批量上传到 Daytona 沙箱。

    :param backend: DaytonaBackend 实例
    :param local_skills_root: 本地 skills 文件夹路径 (例如 "packages/core/src/crypto_agent_core/skills")
    :param remote_skills_root: 目标沙箱中的根路径
    """
    files_to_upload: List[Tuple[str, bytes]] = []

    # 1. 递归遍历本地目录
    for root, dirs, files in os.walk(local_skills_root):
        for file in files:
            # 获取本地全路径
            local_path = os.path.join(root, file)

            # 计算相对路径，以便在远程保持相同的目录结构
            relative_path = os.path.relpath(local_path, local_skills_root)
            remote_path = os.path.join(remote_skills_root, relative_path)

            # 读取文件内容
            try:
                with open(local_path, "rb") as f:
                    content = f.read()
                    files_to_upload.append((remote_path, content))
            except Exception as e:
                print(f"读取文件 {local_path} 失败: {e}")

    # 2. 批量上传 (利用你之前定义的批量接口)
    if files_to_upload:
        print(f"正在上传 {len(files_to_upload)} 个技能文件到 {remote_skills_root}...")
        backend.upload_files(files_to_upload)
        print("技能同步完成。")
    else:
        print("未发现可上传的技能文件。")


def init_sandbox() -> Sandbox:
    daytona = Daytona(DaytonaConfig(api_key=os.environ.get("DAYTONA_API_KEY")))
    thread_id = get_config()["configurable"]["thread_id"]
    sandbox_name = thread_id
    snapshot = ThreadStateContext().get("sandbox_snapshot")
    if snapshot:
        sandbox_name += f"-{snapshot}"
    print(f"初始化 Daytona 沙箱: {sandbox_name} (快照: {snapshot})")
    try:
        sandbox = daytona.get(sandbox_name)
        if sandbox.state == SandboxState.STOPPED:
            print(f"检测到沙箱 {sandbox.name} 处于关停状态，正在唤醒...")
            daytona.start(sandbox)
            sandbox = daytona.get(sandbox_name)
    except Exception as e:
        print(e)
        sandbox = daytona.create(
            CreateSandboxFromSnapshotParams(name=sandbox_name, snapshot=snapshot)
        )  # 默认15分钟关机 7天归档
        print(f"沙箱 {sandbox.name} 初始化完成")
    return sandbox


def init_sandbox_backend(runtime: ToolRuntime = None) -> DaytonaBackend:
    return DaytonaBackend(init_sandbox())


def set_current_snapshot(snapshot: str | None) -> None:
    """
    设置当前线程使用的沙箱快照名称，会在下一次调用沙箱时生效。需要手动恢复上一快照名称，易造成状态混乱。不推荐直接使用。
    Args:
        snapshot: Daytona服务中已存在的快照名称
    """
    ThreadStateContext().set("sandbox_snapshot", snapshot)


@contextmanager
def sandbox_snapshot(
    snapshot: str | None,
) -> Generator[Callable[[ToolRuntime[None, dict] | None], DaytonaBackend], None, None]:
    """
    上下文管理器，在其作用域内设置当前线程使用的沙箱快照名称。
    Args:
        snapshot: Daytona服务中已存在的快照名称
    Yields:
        init_sandbox_backend: 函数，调用后在作用域内返回快照的SandboxBackend工厂函数，
    Usage:
        with sandbox_snapshot("snapshot_name") as init_sandbox:
            sandbox_backend = init_sandbox()
    """
    previous_snapshot = ThreadStateContext().get("sandbox_snapshot")
    set_current_snapshot(snapshot)
    try:
        yield init_sandbox_backend
    finally:
        set_current_snapshot(previous_snapshot)
