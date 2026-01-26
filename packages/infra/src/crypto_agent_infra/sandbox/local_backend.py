# 警告：此后端允许智能体在本地执行命令，相当于授予了对系统的完全访问权限。
import subprocess
from pathlib import Path
from typing import List, Tuple

from deepagents.backends.protocol import (
    ExecuteResponse,
    FileDownloadResponse,
    FileUploadResponse,
)
from deepagents.backends.sandbox import BaseSandbox


class LocalSandbox(BaseSandbox):
    def __init__(self, root_path: str):
        self.root_path = Path(root_path).resolve()
        if not self.root_path.exists():
            self.root_path.mkdir(parents=True, exist_ok=True)
        super().__init__()

    @property
    def id(self) -> str:
        return "local"

    def execute(self, command: str) -> ExecuteResponse:
        try:
            # shell=True to allow command string like "python -c ..." which BaseSandbox uses heavily.
            # We capture both stdout and stderr. BaseSandbox commands often redirect stderr to stdout (2>&1),
            # but capturing both ensures we don't miss anything if they don't.
            result = subprocess.run(
                command, shell=True, cwd=self.root_path, capture_output=True, text=True
            )
            return ExecuteResponse(
                output=result.stdout + result.stderr, exit_code=result.returncode
            )
        except Exception as e:
            return ExecuteResponse(output=str(e), exit_code=-1)

    def upload_files(self, files: List[Tuple[str, bytes]]) -> List[FileUploadResponse]:
        responses = []
        for rel_path, content in files:
            try:
                full_path = (self.root_path / rel_path).resolve()
                # Security check to prevent path traversal
                if not str(full_path).startswith(str(self.root_path)):
                    responses.append(
                        FileUploadResponse(path=rel_path, error="permission_denied")
                    )
                    continue

                full_path.parent.mkdir(parents=True, exist_ok=True)
                with open(full_path, "wb") as f:
                    f.write(content)
                responses.append(FileUploadResponse(path=rel_path))
            except PermissionError:
                responses.append(
                    FileUploadResponse(path=rel_path, error="permission_denied")
                )
            except IsADirectoryError:
                responses.append(
                    FileUploadResponse(path=rel_path, error="is_directory")
                )
            except Exception:
                # Fallback for other errors
                responses.append(
                    FileUploadResponse(path=rel_path, error="invalid_path")
                )
        return responses

    def download_files(self, paths: List[str]) -> List[FileDownloadResponse]:
        responses = []
        for rel_path in paths:
            try:
                full_path = (self.root_path / rel_path).resolve()
                if not str(full_path).startswith(str(self.root_path)):
                    responses.append(
                        FileDownloadResponse(path=rel_path, error="permission_denied")
                    )
                    continue

                if not full_path.exists():
                    responses.append(
                        FileDownloadResponse(path=rel_path, error="file_not_found")
                    )
                    continue

                with open(full_path, "rb") as f:
                    content = f.read()
                responses.append(FileDownloadResponse(path=rel_path, content=content))
            except FileNotFoundError:
                responses.append(
                    FileDownloadResponse(path=rel_path, error="file_not_found")
                )
            except PermissionError:
                responses.append(
                    FileDownloadResponse(path=rel_path, error="permission_denied")
                )
            except IsADirectoryError:
                responses.append(
                    FileDownloadResponse(path=rel_path, error="is_directory")
                )
            except Exception:
                responses.append(
                    FileDownloadResponse(path=rel_path, error="invalid_path")
                )
        return responses
