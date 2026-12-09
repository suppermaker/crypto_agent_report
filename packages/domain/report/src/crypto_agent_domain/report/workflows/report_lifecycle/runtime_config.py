from __future__ import annotations

import logging
import os
import time
import hashlib
import json
from pathlib import Path
from typing import Any
from urllib.parse import quote

from langchain_core.runnables import RunnableConfig

from crypto_agent_domain.report.domain.report_manifest import WRITER_DEFAULT_MAX_CONCURRENCY

from .context import ReportState
from .downloads import ReportDownloadRegistry
from .lifecycle import FileReportLifecycleStore, ReportSession
from crypto_agent_domain.report.integrations.postgres_writer_store import (
    DATABASE_ENV, WriterSnapshot, delete_writer_namespace, load_writer_snapshot,
)
from crypto_agent_domain.report.integrations.postgres_session_store import PostgresReportSessionStore
from crypto_agent_domain.report.tools.sessions import physical_session_key

DEFAULT_CHAPTER_ID = "orchestrator"
DEFAULT_RUNTIME_ROOT = Path(__file__).resolve().parent / "output"
DEFAULT_REPORT_DOWNLOAD_BASE_URL = "/v1/report/download"
REPORT_DOWNLOAD_BASE_URL_ENV = "REPORT_DOWNLOAD_BASE_URL"
REPORT_DOWNLOAD_URL_BASE_URL_ENV = "REPORT_DOWNLOAD_URL_BASE_URL"
REPORT_BACKEND_BASE_API_ENV = "REPORT_BACKEND_BASE_API"
REPORT_S3_DOWNLOAD_ENV = "REPORT_USE_S3_DOWNLOAD"
REPORT_MEMORY_ARTIFACTS_ENV = "REPORT_MEMORY_ARTIFACTS_ENABLED"
REPORT_S3_BUCKET_ENV = "REPORT_S3_BUCKET"
DEFAULT_REPORT_S3_BUCKET = "generated-files"
DEFAULT_TEMPLATE_ROOT = Path(__file__).resolve().parents[2] / "assets" / "templates"
LOGGER = logging.getLogger("crypto_agent.report.orchestrator")
LOGGER.setLevel(logging.INFO)

def _configurable(config: RunnableConfig | dict[str, Any] | None) -> dict[str, Any]:
    """统一读取 RunnableConfig.configurable，便于测试和运行时共用。"""
    if not isinstance(config, dict):
        return {}
    value = config.get("configurable", {})
    return value if isinstance(value, dict) else {}


def _lifecycle_runtime_config(
    state: ReportState | dict[str, Any],
    config: RunnableConfig | dict[str, Any] | None,
) -> dict[str, Any]:
    cfg = dict(_configurable(config))
    runtime_root = Path(
        cfg.get("report_runtime_root")
        or state.get("report_runtime_root")
        or os.getenv("CRYPTO_AGENT_REPORT_RUNTIME_ROOT")
        or DEFAULT_RUNTIME_ROOT
    ).expanduser().resolve()
    writer_output_dir = Path(cfg.get("writer_output_dir") or state.get("writer_output_dir") or runtime_root / "writer").expanduser().resolve()
    render_output_dir = Path(cfg.get("render_output_dir") or state.get("render_output_dir") or runtime_root / "render").expanduser().resolve()
    lifecycle_root = Path(cfg.get("lifecycle_root") or state.get("lifecycle_root") or runtime_root / "lifecycle").expanduser().resolve()
    data_dir = Path(cfg.get("data_dir") or state.get("data_dir") or runtime_root / "vectors").expanduser().resolve()

    cfg.setdefault("tenant_id", state.get("tenant_id") or "crypto_agent")
    cfg.setdefault("thread_id", state.get("thread_id"))
    cfg.setdefault("user_id", state.get("owner_user_id"))
    cfg.setdefault("lifecycle_root", str(lifecycle_root))
    cfg.setdefault("report_runtime_root", str(runtime_root))
    cfg.setdefault("data_dir", str(data_dir))
    cfg.setdefault("lifecycle_root_roots", [str(runtime_root), str(lifecycle_root.parent), str(lifecycle_root)])
    cfg.setdefault("writer_output_dir", str(writer_output_dir))
    cfg.setdefault("generated_data_roots", [str(writer_output_dir)])
    cfg.setdefault("template_roots", [str(DEFAULT_TEMPLATE_ROOT)])
    cfg.setdefault("render_output_dir", str(render_output_dir))
    cfg.setdefault("render_output_root", str(runtime_root))
    cfg.setdefault("report_draft_roots", [str(render_output_dir)])
    cfg.setdefault("final_report_roots", [str(render_output_dir)])
    return {"configurable": cfg}


def _writer_database_url() -> str | None:
    dsn = os.getenv(DATABASE_ENV, "").strip()
    backend = os.getenv("CRYPTO_AGENT_REPORT_WRITER_STORAGE") or ("postgres" if dsn else "file")
    if backend == "file":
        return None
    if backend != "postgres":
        raise ValueError("CRYPTO_AGENT_REPORT_WRITER_STORAGE must be file or postgres")
    if not dsn:
        raise ValueError(f"{DATABASE_ENV} is required for PostgreSQL report writer storage")
    return dsn


async def _delete_writer_namespace(tenant_id: str, user_id: str, thread_id: str) -> None:
    dsn = os.getenv(DATABASE_ENV, "").strip() or _writer_database_url()
    if dsn is not None:
        namespace_id = physical_session_key("report-writer", tenant_id, user_id, thread_id)
        await delete_writer_namespace(dsn, namespace_id)


async def _load_run_snapshot(
    state: ReportState, cfg: dict[str, Any], session: ReportSession,
) -> WriterSnapshot | None:
    run_id = state.get("writer_run_id")
    dsn = _writer_database_url()
    if run_id is None:
        if dsn is not None:
            raise ValueError("A completed writer run is required before rendering or publishing")
        return None
    if dsn is None:
        raise ValueError("A database connection is required for the report writer snapshot")
    namespace_id = physical_session_key("report-writer", cfg.get("tenant_id"), session.owner_user_id, session.thread_id)
    return await load_writer_snapshot(dsn, namespace_id, run_id)


async def _register_download_ref(
    final_report_path: str,
    cfg: dict[str, Any],
    *,
    report_id: str,
    version_id: str,
) -> str:
    tenant_id = str(cfg.get("tenant_id") or "").strip()
    owner_user_id = str(cfg.get("user_id") or "").strip()
    thread_id = str(cfg.get("thread_id") or "").strip()
    registry = ReportDownloadRegistry(cfg["report_runtime_root"])
    s3_download_ref = _build_s3_download_ref(final_report_path, cfg)
    if s3_download_ref:
        artifact = await registry.register_url(
            tenant_id=tenant_id,
            owner_user_id=owner_user_id,
            thread_id=thread_id,
            report_id=report_id,
            version_id=version_id,
            url=s3_download_ref,
            filename=Path(final_report_path).name,
        )
    else:
        artifact = await registry.register_file(
            tenant_id=tenant_id,
            owner_user_id=owner_user_id,
            thread_id=thread_id,
            report_id=report_id,
            version_id=version_id,
            path=final_report_path,
        )
    base_url = str(
        cfg.get("report_download_base_url")
        or os.environ.get(REPORT_DOWNLOAD_BASE_URL_ENV)
        or DEFAULT_REPORT_DOWNLOAD_BASE_URL
    ).strip()
    separator = "&" if "?" in base_url else "?"
    return f"{base_url}{separator}artifact_id={quote(artifact.artifact_id, safe='')}"


def _build_s3_download_ref(final_report_path: str, cfg: dict[str, Any]) -> str | None:
    if not _s3_download_enabled(cfg):
        return None
    try:
        from crypto_agent_infra.storage.oss.minio_store import MinioStore

        path = Path(final_report_path).expanduser().resolve()
        if not path.is_file():
            return None
        endpoint = cfg.get("s3_endpoint") or os.environ.get("S3_ENDPOINT")
        access_key = cfg.get("s3_access_key") or os.environ.get("S3_ACCESS_KEY")
        secret_key = cfg.get("s3_secret_key") or os.environ.get("S3_SECRET_KEY")
        if not endpoint or not access_key or not secret_key:
            LOGGER.warning("[report_orchestrator] S3 download requested but S3 env is incomplete.")
            return None
        bucket = str(cfg.get("s3_bucket") or os.environ.get(REPORT_S3_BUCKET_ENV) or DEFAULT_REPORT_S3_BUCKET)
        store = MinioStore(
            endpoint=str(endpoint),
            access_key=str(access_key),
            secret_key=str(secret_key),
            bucket_name=bucket,
            secure=_env_bool("S3_SECURE", True, cfg.get("s3_secure")),
        )
        object_name = _s3_report_object_name(path, cfg)
        store.put_file(object_name, str(path))
        return store.get_presigned_url(
            object_name,
            download_filename=path.name,
            expiry=int(cfg.get("s3_url_expiry_seconds") or os.environ.get("REPORT_S3_URL_EXPIRY_SECONDS") or 36000),
        )
    except Exception:
        LOGGER.exception("[report_orchestrator] failed to upload report to S3 for download link")
        raise


def _build_memory_artifact_object_store(cfg: dict[str, Any]):
    enabled = _env_bool(
        REPORT_MEMORY_ARTIFACTS_ENV,
        False,
        cfg.get("memory_artifacts_enabled"),
    )
    if not enabled:
        return None
    from crypto_agent_infra.storage.oss.minio_store import MinioStore

    endpoint = os.environ.get("S3_ENDPOINT")
    access_key = os.environ.get("S3_ACCESS_KEY")
    secret_key = os.environ.get("S3_SECRET_KEY")
    if not endpoint or not access_key or not secret_key:
        raise RuntimeError("memory artifacts enabled but S3 credentials are incomplete")
    return MinioStore(
        endpoint=endpoint,
        access_key=access_key,
        secret_key=secret_key,
        bucket_name=str(os.environ.get("REPORT_MEMORY_S3_BUCKET") or "report-memory"),
        secure=_env_bool("S3_SECURE", True),
    )


def _s3_download_enabled(cfg: dict[str, Any]) -> bool:
    if "use_s3_download" in cfg:
        return bool(cfg.get("use_s3_download"))
    raw = os.environ.get(REPORT_S3_DOWNLOAD_ENV)
    if raw is not None:
        return raw.strip().lower() in {"1", "true", "yes", "on"}
    return False


def _s3_report_object_name(final_report_path: Path, cfg: dict[str, Any]) -> str:
    thread_id = str(cfg.get("thread_id") or "unknown_thread").strip().strip("/")
    user_id = str(cfg.get("user_id") or "unknown_user").strip().strip("/")
    safe_name = final_report_path.name.replace("/", "_")
    return f"reports/{user_id}/{thread_id}/{int(time.time())}_{safe_name}"


def _env_bool(env_name: str, default: bool, explicit: Any = None) -> bool:
    raw = explicit if explicit is not None else os.environ.get(env_name)
    if raw is None:
        return default
    return str(raw).strip().lower() in {"1", "true", "yes", "on"}


def _require_config_value(config: RunnableConfig | dict[str, Any] | None, key: str) -> str:
    value = _configurable(config).get(key)
    if value is None or not str(value).strip():
        raise ValueError(f"configurable.{key} is required.")
    return str(value)


def _resolve_config_path_under_roots(
    config: RunnableConfig | dict[str, Any] | None,
    path_key: str,
    roots_key: str,
) -> Path:
    raw_target = Path(_require_config_value(config, path_key)).expanduser()
    if _has_symlink_component(raw_target):
        raise ValueError(f"configurable.{path_key} must not contain symlink components.")
    target = raw_target.resolve()
    roots = _configurable(config).get(roots_key)
    if not roots:
        raise ValueError(f"configurable.{roots_key} is required.")
    raw_roots = [Path(root).expanduser() for root in roots]
    if any(_has_symlink_component(root) for root in raw_roots):
        raise ValueError(f"configurable.{roots_key} must not contain symlink components.")
    resolved_roots = [root.resolve() for root in raw_roots]
    if not any(_is_relative_to(target, root) for root in resolved_roots):
        raise ValueError(f"configurable.{path_key} is outside allowed roots.")
    return target


def _build_lifecycle_store(config: RunnableConfig | dict[str, Any] | None) -> FileReportLifecycleStore:
    base = _resolve_config_path_under_roots(
        config, "lifecycle_root", "lifecycle_root_roots"
    )
    cfg = _configurable(config)
    storage = os.getenv("CRYPTO_AGENT_REPORT_LIFECYCLE_STORAGE", "file")
    if storage not in {"file", "postgres"}:
        raise ValueError("CRYPTO_AGENT_REPORT_LIFECYCLE_STORAGE must be file or postgres")
    if cfg.get("lifecycle_physical_namespace") is not True:
        if storage == "postgres":
            raise ValueError("PostgreSQL Report lifecycle storage requires a trusted physical namespace")
        return FileReportLifecycleStore.from_root(base)
    tenant_id = str(cfg.get("tenant_id") or "").strip()
    user_id = str(cfg.get("user_id") or "").strip()
    if not tenant_id or not user_id:
        raise ValueError("configurable.tenant_id and configurable.user_id are required")
    scope = hashlib.sha256(
        json.dumps([tenant_id, user_id], ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    root_dir = base / "scopes" / scope
    if storage == "postgres":
        dsn = os.getenv(DATABASE_ENV, "").strip()
        if not dsn:
            raise ValueError(f"{DATABASE_ENV} is required for PostgreSQL Report lifecycle storage")
        return FileReportLifecycleStore(PostgresReportSessionStore(dsn, scope, root_dir))
    return FileReportLifecycleStore.from_root(root_dir)


def _is_relative_to(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def _has_symlink_component(path: Path) -> bool:
    current = path
    candidates = [current, *current.parents]
    for candidate in candidates:
        if candidate.exists() and candidate.is_symlink():
            return True
    return False


def _writer_max_concurrency(state: ReportState | dict[str, Any], cfg: dict[str, Any]) -> int:
    raw_value = cfg.get("writer_max_concurrency") or state.get("writer_max_concurrency")
    if raw_value is None:
        raw_value = os.environ.get("REPORT_WRITER_MAX_CONCURRENCY", str(WRITER_DEFAULT_MAX_CONCURRENCY))
    try:
        value = int(raw_value)
    except (TypeError, ValueError) as exc:
        raise ValueError("writer_max_concurrency must be an integer.") from exc
    if value < 1:
        raise ValueError("writer_max_concurrency must be greater than or equal to 1.")
    return value
