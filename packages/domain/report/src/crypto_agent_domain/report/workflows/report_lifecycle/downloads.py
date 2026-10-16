from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit

from pydantic import BaseModel

from crypto_agent_domain.report.tools.sessions import FileSessionStore


class ReportDownloadArtifact(BaseModel):
    artifact_id: str
    tenant_id: str
    owner_user_id: str
    thread_id: str
    report_id: str
    version_id: str
    kind: Literal["file", "url"]
    target: str
    filename: str
    sha256: str | None = None


class ReportDownloadRegistry:
    def __init__(self, root: str | Path) -> None:
        self._store = FileSessionStore(Path(root).expanduser().resolve() / "download_registry")

    @staticmethod
    def artifact_id(
        *, tenant_id: str, owner_user_id: str, thread_id: str, report_id: str, version_id: str
    ) -> str:
        values = [tenant_id, owner_user_id, thread_id, report_id, version_id]
        if any(not str(value).strip() for value in values):
            raise ValueError("complete report ownership scope is required")
        canonical = json.dumps(values, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        return "rpt_" + hashlib.sha256(canonical).hexdigest()

    async def register_file(
        self,
        *,
        tenant_id: str,
        owner_user_id: str,
        thread_id: str,
        report_id: str,
        version_id: str,
        path: str,
    ) -> ReportDownloadArtifact:
        target = Path(path).expanduser().resolve()
        if target.suffix.lower() != ".docx" or not target.is_file():
            raise ValueError("download artifact must be an existing .docx file")
        artifact = ReportDownloadArtifact(
            artifact_id=self.artifact_id(
                tenant_id=tenant_id,
                owner_user_id=owner_user_id,
                thread_id=thread_id,
                report_id=report_id,
                version_id=version_id,
            ),
            tenant_id=tenant_id,
            owner_user_id=owner_user_id,
            thread_id=thread_id,
            report_id=report_id,
            version_id=version_id,
            kind="file",
            target=str(target),
            filename=target.name,
            sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
        )
        await self._save_immutable(artifact)
        return artifact

    async def register_url(
        self,
        *,
        tenant_id: str,
        owner_user_id: str,
        thread_id: str,
        report_id: str,
        version_id: str,
        url: str,
        filename: str,
    ) -> ReportDownloadArtifact:
        parsed = urlsplit(url)
        if parsed.scheme != "https" or not parsed.hostname or not parsed.query:
            raise ValueError("download artifact URL must be signed HTTPS")
        artifact = ReportDownloadArtifact(
            artifact_id=self.artifact_id(
                tenant_id=tenant_id,
                owner_user_id=owner_user_id,
                thread_id=thread_id,
                report_id=report_id,
                version_id=version_id,
            ),
            tenant_id=tenant_id,
            owner_user_id=owner_user_id,
            thread_id=thread_id,
            report_id=report_id,
            version_id=version_id,
            kind="url",
            target=url,
            filename=filename,
        )
        await self._save_immutable(artifact)
        return artifact

    async def load_for_owner(
        self, artifact_id: str, *, tenant_id: str, owner_user_id: str
    ) -> ReportDownloadArtifact:
        if not artifact_id.startswith("rpt_") or len(artifact_id) != 68:
            raise ValueError("invalid report artifact id")
        payload = await self._store.load(f"artifacts/{artifact_id}")
        if not payload:
            raise FileNotFoundError("report artifact was not found")
        artifact = ReportDownloadArtifact.model_validate(payload)
        if artifact.tenant_id != tenant_id or artifact.owner_user_id != owner_user_id:
            raise PermissionError("report artifact is not owned by authenticated principal")
        return artifact

    async def _save_immutable(self, artifact: ReportDownloadArtifact) -> None:
        def update(existing: dict) -> dict:
            payload = artifact.model_dump(mode="json")
            if existing and existing != payload:
                raise ValueError(f"report artifact id collision: {artifact.artifact_id}")
            return payload

        await self._store.update(f"artifacts/{artifact.artifact_id}", update)
