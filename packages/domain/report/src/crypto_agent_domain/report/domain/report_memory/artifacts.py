from __future__ import annotations

import hashlib
import json
import re
from contextlib import AbstractContextManager
from dataclasses import dataclass
from typing import Any, BinaryIO, Protocol
from urllib.parse import urlsplit

from .models import MemoryNamespace


class ObjectStore(Protocol):
    default_bucket: str

    def put_object(self, object_name: str, data: bytes, content_type: str = "application/octet-stream") -> str: ...
    def get_object_stream(self, object_name: str) -> AbstractContextManager[BinaryIO]: ...


@dataclass(frozen=True)
class MemoryArtifactRef:
    uri: str
    sha256: str
    size: int
    content_type: str

    def __post_init__(self) -> None:
        if not re.fullmatch(r"[0-9a-f]{64}", self.sha256):
            raise ValueError("artifact sha256 must be lowercase hex")
        if isinstance(self.size, bool) or self.size < 0:
            raise ValueError("artifact size is invalid")
        if self.content_type != "application/json":
            raise ValueError("unsupported artifact content type")


@dataclass(frozen=True)
class MemoryArtifactManifest:
    artifact_id: str
    namespace_id: str
    category: str
    object_key: str
    reference: MemoryArtifactRef
    report_id: str | None = None
    version_id: str | None = None
    schema_version: str = "report-memory-artifact-v1"

    def __post_init__(self) -> None:
        if self.schema_version != "report-memory-artifact-v1":
            raise ValueError("unsupported artifact manifest schema")
        if not re.fullmatch(r"art_[0-9a-f]{64}", self.artifact_id):
            raise ValueError("artifact_id is invalid")
        if not re.fullmatch(r"[0-9a-f]{64}", self.namespace_id):
            raise ValueError("artifact namespace_id is invalid")
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}", self.category):
            raise ValueError("artifact category must be a safe path segment")

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "artifact_id": self.artifact_id,
            "namespace_id": self.namespace_id,
            "report_id": self.report_id,
            "version_id": self.version_id,
            "category": self.category,
            "object_key": self.object_key,
            "uri": self.reference.uri,
            "sha256": self.reference.sha256,
            "size": self.reference.size,
            "content_type": self.reference.content_type,
        }

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "MemoryArtifactManifest":
        expected = {
            "schema_version", "artifact_id", "namespace_id", "report_id", "version_id",
            "category", "object_key", "uri", "sha256", "size", "content_type",
        }
        if set(payload) != expected:
            raise ValueError("artifact manifest fields do not match schema")
        return cls(
            schema_version=str(payload["schema_version"]),
            artifact_id=str(payload["artifact_id"]),
            namespace_id=str(payload["namespace_id"]),
            report_id=payload["report_id"],
            version_id=payload["version_id"],
            category=str(payload["category"]),
            object_key=str(payload["object_key"]),
            reference=MemoryArtifactRef(
                uri=str(payload["uri"]), sha256=str(payload["sha256"]),
                size=payload["size"], content_type=str(payload["content_type"]),
            ),
        )


class ReportMemoryArtifactStore:
    """Content-addressed immutable artifact writer over the existing MinIO adapter."""

    def __init__(self, store: ObjectStore) -> None:
        self.store = store

    def put_json(self, namespace: MemoryNamespace, category: str, payload: dict[str, Any]) -> MemoryArtifactRef:
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}", category):
            raise ValueError("artifact category must be a safe path segment")
        if not isinstance(payload, dict):
            raise TypeError("artifact JSON payload must be an object")
        content = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
        digest = hashlib.sha256(content).hexdigest()
        key = (
            f"reports/{namespace.namespace_id}/"
            f"{category}/{digest}.json"
        )
        uri = self.store.put_object(key, content, content_type="application/json")
        reference = MemoryArtifactRef(uri=uri, sha256=digest, size=len(content), content_type="application/json")
        # Do not trust an object-store adapter to return the key it was given.
        # Validate the returned URI before exposing it as an authoritative ref.
        if self._validated_object_key(namespace, reference) != key:
            raise ValueError("object store returned an unexpected artifact URI")
        return reference

    def build_manifest(
        self,
        namespace: MemoryNamespace,
        category: str,
        reference: MemoryArtifactRef,
    ) -> MemoryArtifactManifest:
        object_key = self._validated_object_key(namespace, reference)
        return MemoryArtifactManifest(
            artifact_id=self._artifact_id(namespace, category, object_key, reference.sha256),
            namespace_id=namespace.namespace_id,
            report_id=namespace.report_id,
            version_id=namespace.version_id,
            category=category,
            object_key=object_key,
            reference=reference,
        )

    def get_json(
        self,
        namespace: MemoryNamespace,
        reference: MemoryArtifactRef,
        *,
        max_size: int = 10 * 1024 * 1024,
    ) -> dict[str, Any]:
        object_name = self._validated_object_key(namespace, reference)
        if reference.content_type != "application/json":
            raise ValueError("artifact content type is not JSON")
        if reference.size < 0 or reference.size > max_size:
            raise ValueError("artifact size exceeds limit")
        with self.store.get_object_stream(object_name) as stream:
            content = self._read_bounded(stream, reference.size)
        if len(content) > reference.size:
            raise ValueError("artifact stream exceeds declared size")
        if len(content) != reference.size:
            raise ValueError("artifact size does not match manifest")
        digest = hashlib.sha256(content).hexdigest()
        if digest != reference.sha256:
            raise ValueError("artifact hash does not match manifest")
        payload = json.loads(content.decode("utf-8"))
        if not isinstance(payload, dict):
            raise ValueError("artifact JSON must be an object")
        return payload

    def get_json_from_manifest(
        self,
        namespace: MemoryNamespace,
        manifest: MemoryArtifactManifest,
        *,
        max_size: int = 10 * 1024 * 1024,
    ) -> dict[str, Any]:
        if manifest.namespace_id != namespace.namespace_id:
            raise PermissionError("artifact manifest belongs to a different namespace")
        if manifest.report_id != namespace.report_id or manifest.version_id != namespace.version_id:
            raise PermissionError("artifact manifest report scope does not match")
        object_key = self._validated_object_key(namespace, manifest.reference)
        if object_key != manifest.object_key:
            raise ValueError("artifact manifest object key does not match URI")
        segments = object_key.split("/")
        if len(segments) != 4 or segments[2] != manifest.category:
            raise ValueError("artifact manifest category does not match object key")
        expected_id = self._artifact_id(namespace, manifest.category, object_key, manifest.reference.sha256)
        if expected_id != manifest.artifact_id:
            raise ValueError("artifact manifest id does not match its contents")
        return self.get_json(namespace, manifest.reference, max_size=max_size)

    @staticmethod
    def _read_bounded(stream: BinaryIO, declared_size: int) -> bytes:
        chunks: list[bytes] = []
        remaining = declared_size + 1
        while remaining:
            chunk = stream.read(min(64 * 1024, remaining))
            if not chunk:
                break
            if not isinstance(chunk, bytes):
                raise TypeError("artifact stream must yield bytes")
            if len(chunk) > remaining:
                raise ValueError("artifact stream returned more bytes than requested")
            chunks.append(chunk)
            remaining -= len(chunk)
        return b"".join(chunks)

    @staticmethod
    def _artifact_id(
        namespace: MemoryNamespace,
        category: str,
        object_key: str,
        sha256: str,
    ) -> str:
        identity = json.dumps(
            [namespace.namespace_id, category, object_key, sha256],
            ensure_ascii=False,
            separators=(",", ":"),
        ).encode("utf-8")
        return f"art_{hashlib.sha256(identity).hexdigest()}"

    def _validated_object_key(self, namespace: MemoryNamespace, reference: MemoryArtifactRef) -> str:
        parsed = urlsplit(reference.uri)
        if parsed.scheme != "s3" or not parsed.netloc or parsed.query or parsed.fragment:
            raise ValueError("artifact URI must be a canonical s3 URI")
        expected_bucket = getattr(self.store, "default_bucket", None)
        if not expected_bucket:
            raise ValueError("object store default bucket is required")
        if parsed.netloc != expected_bucket:
            raise PermissionError("artifact bucket does not match configured object store")
        object_name = parsed.path.removeprefix("/")
        if not object_name or "//" in object_name:
            raise ValueError("artifact object path is invalid")
        segments = object_name.split("/")
        if any(segment in {"", ".", ".."} for segment in segments):
            raise ValueError("artifact object path is invalid")
        if segments[:2] != ["reports", namespace.namespace_id]:
            raise PermissionError("artifact belongs to a different namespace")
        if segments[-1] != f"{reference.sha256}.json":
            raise ValueError("artifact object name does not match manifest hash")
        return object_name
