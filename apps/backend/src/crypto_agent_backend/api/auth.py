from __future__ import annotations

import hashlib
import hmac
import json
import logging
import os
import time
import fcntl
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from fastapi import HTTPException, Request

LOGGER = logging.getLogger("crypto_agent_backend.auth")
SECRET_ENV: Final = "CRYPTO_AGENT_AUTH_SECRET"
REPLAY_ROOT_ENV: Final = "CRYPTO_AGENT_AUTH_REPLAY_ROOT"
TIMESTAMP_SKEW_ENV: Final = "CRYPTO_AGENT_AUTH_TIMESTAMP_SKEW_SECONDS"
REQUIRED_HEADERS: Final = (
    "x-ca-signature",
    "x-ca-timestamp",
    "x-ca-request-id",
    "x-ca-tenant-id",
    "x-ca-user-id",
)


@dataclass(frozen=True)
class AuthenticatedPrincipal:
    tenant_id: str
    user_id: str
    request_id: str
    timestamp: int


def _secret() -> bytes | None:
    value = os.environ.get(SECRET_ENV, "").strip()
    if not value:
        return None
    encoded = value.encode("utf-8")
    if len(encoded) < 32:
        raise RuntimeError(f"{SECRET_ENV} must contain at least 32 UTF-8 bytes")
    return encoded


def _skew() -> int:
    try:
        value = int(os.environ.get(TIMESTAMP_SKEW_ENV, "300"))
    except ValueError as exc:
        raise RuntimeError(f"{TIMESTAMP_SKEW_ENV} must be an integer") from exc
    if value <= 0:
        raise RuntimeError(f"{TIMESTAMP_SKEW_ENV} must be positive")
    return value


def canonical_request(*, method: str, path: str, timestamp: str, request_id: str, tenant_id: str, user_id: str, body: bytes) -> bytes:
    body_hash = hashlib.sha256(body).hexdigest()
    return "\\n".join((method.upper(), path, timestamp, request_id, tenant_id, user_id, body_hash)).encode("utf-8")


def sign_request(*, secret: str | bytes, method: str, path: str, timestamp: str, request_id: str, tenant_id: str, user_id: str, body: bytes = b"") -> str:
    key = secret.encode("utf-8") if isinstance(secret, str) else secret
    return hmac.new(key, canonical_request(method=method, path=path, timestamp=timestamp, request_id=request_id, tenant_id=tenant_id, user_id=user_id, body=body), hashlib.sha256).hexdigest()


def _replay_path(request_id: str) -> Path:
    root = Path(os.environ.get(REPLAY_ROOT_ENV, "./output/auth-replay")).expanduser().resolve()
    if not request_id or any(ch not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_" for ch in request_id):
        raise HTTPException(status_code=401, detail="invalid request id")
    root.mkdir(parents=True, exist_ok=True)
    return root / f"{request_id}.json"


def _claim_replay(request_id: str, timestamp: int) -> None:
    path = _replay_path(request_id)
    lock_path = path.parent / ".replay.lock"
    with lock_path.open("a+") as lock_handle:
        fcntl.flock(lock_handle.fileno(), fcntl.LOCK_EX)
        try:
            cutoff = int(time.time()) - _skew()
            for candidate in path.parent.glob("*.json"):
                stored = json.loads(candidate.read_text(encoding="utf-8"))
                if int(stored["timestamp"]) < cutoff:
                    candidate.unlink()
            try:
                fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            except FileExistsError as exc:
                LOGGER.warning("replayed authenticated request id=%s", request_id)
                raise HTTPException(status_code=401, detail="request has already been used") from exc
            try:
                payload = json.dumps({"request_id": request_id, "timestamp": timestamp}, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
                os.write(fd, payload)
                os.fsync(fd)
            finally:
                os.close(fd)
            directory_fd = os.open(path.parent, os.O_RDONLY)
            try:
                os.fsync(directory_fd)
            finally:
                os.close(directory_fd)
        finally:
            fcntl.flock(lock_handle.fileno(), fcntl.LOCK_UN)


async def authenticated_principal(request: Request) -> AuthenticatedPrincipal:
    secret = _secret()
    if secret is None:
        raise HTTPException(status_code=503, detail="authenticated gateway is not configured")
    values = {name: request.headers.get(name) for name in REQUIRED_HEADERS}
    if any(not value or not value.strip() for value in values.values()):
        raise HTTPException(status_code=401, detail="authentication headers are required")
    try:
        timestamp = int(values["x-ca-timestamp"] or "")
    except ValueError as exc:
        raise HTTPException(status_code=401, detail="invalid authentication timestamp") from exc
    if abs(int(time.time()) - timestamp) > _skew():
        raise HTTPException(status_code=401, detail="authentication timestamp is outside allowed skew")
    body = await request.body()
    target = request.url.path
    if request.url.query:
        target = f"{target}?{request.url.query}"
    expected = sign_request(secret=secret, method=request.method, path=target, timestamp=values["x-ca-timestamp"], request_id=values["x-ca-request-id"], tenant_id=values["x-ca-tenant-id"], user_id=values["x-ca-user-id"], body=body)
    if not hmac.compare_digest(expected, values["x-ca-signature"].strip()):
        LOGGER.warning("invalid request signature path=%s request_id=%s", request.url.path, values["x-ca-request-id"])
        raise HTTPException(status_code=401, detail="invalid request signature")
    _claim_replay(values["x-ca-request-id"], timestamp)
    return AuthenticatedPrincipal(values["x-ca-tenant-id"].strip(), values["x-ca-user-id"].strip(), values["x-ca-request-id"].strip(), timestamp)
