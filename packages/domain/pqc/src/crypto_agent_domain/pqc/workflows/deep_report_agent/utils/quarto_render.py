from __future__ import annotations

import json
import os
import shlex
import shutil
import subprocess
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Sequence

from ..core.config import DEFAULT_CONFIG, PROJECT_ROOT
from ..core.states import ReportState, SourceItem
from .citations import normalize_citations
from .markdown_normalize import normalize_markdown_for_pandoc
from .quarto_assets import resolve_crossref_ids

from crypto_agent_infra.storage.oss.minio_store import MinioStore
from langgraph.config import get_config


def _resolve_csl_path(*, cfg: Dict[str, Any], issues_log: list[dict[str, Any]]) -> str:
    explicit = str(cfg.get("quarto_csl_path") or "").strip()
    if explicit:
        return explicit

    style = str(cfg.get("citation_style") or "").strip().lower()
    style_map = {
        "ieee": "templates/ieee.csl",
        "apa": "templates/apa.csl",
        "gbt7714": "templates/gbt7714-2015-numeric.csl",
    }
    rel = style_map.get(style, "templates/ieee.csl")
    resolved = (PROJECT_ROOT / rel).resolve()
    if resolved.exists() and resolved.is_file():
        return str(resolved)

    fallback = (PROJECT_ROOT / "templates/ieee.csl").resolve()
    if fallback.exists() and fallback.is_file():
        issues_log.append(
            {
                "type": "quarto_csl_missing",
                "message": f"CSL not found for citation_style={style!r}; fallback to ieee.csl",
                "expected": str(resolved),
                "fallback": str(fallback),
            }
        )
        return str(fallback)

    issues_log.append(
        {
            "type": "quarto_csl_missing",
            "message": "No CSL available; proceeding without CSL",
            "expected": str(resolved),
            "fallback": "",
        }
    )
    return ""


@dataclass(frozen=True)
class QuartoPaths:
    report_qmd: Path
    sources_json: Path


def _ensure_quarto_available(quarto_bin: str) -> None:
    try:
        subprocess.run(
            [quarto_bin, "--version"],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except Exception as e:
        msg = (
            "quarto not available (bin={bin!r}). Install Quarto and ensure it's on PATH, "
            "or set config.quarto_bin.\n\n"
            "Install hints:\n"
            "- https://quarto.org/docs/get-started/\n"
        )
        msg = msg.format(bin=quarto_bin)
        raise RuntimeError(msg) from e


def _materialize_local_file(*, path: str, out_dir: Path) -> str:
    """Copy a local file into `out_dir` and return the basename to reference from report.qmd."""

    src = Path(path).expanduser()
    if not src.is_absolute():
        # 1. 优先尝试相对于项目根目录 (支持子项目模式)
        proj_src = (PROJECT_ROOT / src).resolve()
        if proj_src.exists() and proj_src.is_file():
            src = proj_src
        else:
            # 2. 回退到相对于当前工作目录
            src = (Path.cwd() / src).resolve()

    if not src.exists() or not src.is_file():
        raise RuntimeError(f"required file not found: {path!r} (resolved to {src})")

    dst = out_dir / src.name
    if dst.resolve() != src.resolve():
        shutil.copyfile(src, dst)
    return dst.name


def _csljson_item_from_source(src: SourceItem) -> Dict[str, Any]:
    accessed = src.retrieved_at
    if accessed is None:
        accessed = datetime.now(timezone.utc)
    accessed_iso = accessed.strftime("%Y-%m-%d")

    item: Dict[str, Any] = {
        "id": src.source_id,
        "type": "webpage",
        "title": (src.title or "").strip() or (src.url or "").strip(),
    }
    if (src.url or "").strip():
        item["URL"] = (src.url or "").strip()
    item["accessed"] = {"raw": accessed_iso}
    return item


def build_csljson(*, sources: Sequence[SourceItem]) -> List[Dict[str, Any]]:
    return [_csljson_item_from_source(s) for s in sources]


def _yaml_quote(s: str) -> str:
    # Quarto YAML: keep it simple and safe.
    val = (s or "").replace("\\", "\\\\").replace('"', '\\"')
    return f'"{val}"'


def write_quarto_inputs(
    *,
    out_dir: Path,
    report_qmd: str,
    sources: Sequence[SourceItem],
    title: str,
    language: str,
    csl_path: str,
    reference_doc: str,
    docx_toc: bool,
    docx_number_sections: bool,
) -> QuartoPaths:
    out_dir.mkdir(parents=True, exist_ok=True)

    qmd_path = out_dir / "report.qmd"
    sources_json = out_dir / "sources.json"

    sources_json.write_text(
        json.dumps(build_csljson(sources=sources), ensure_ascii=True, indent=2) + "\n",
        encoding="utf-8",
    )

    csl_local = (
        _materialize_local_file(path=csl_path, out_dir=out_dir) if csl_path else ""
    )
    ref_local = (
        _materialize_local_file(path=reference_doc, out_dir=out_dir)
        if reference_doc
        else ""
    )

    # NOTE: `report_qmd` is produced by the pipeline; we still normalize common
    # LLM formatting issues to keep Quarto/Pandoc parsing stable.
    body = normalize_markdown_for_pandoc(report_qmd or "").strip() + "\n"

    # Insert page break after TOC (which appears before body) if TOC is enabled
    if docx_toc:
        body = "{{< pagebreak >}}\n\n" + body

    # NOTE: citation normalization runs in `render_docx_with_quarto` so we can
    # record unknown citekeys into the state issues_log.

    lines: List[str] = ["---"]
    if str(title or "").strip():
        lines.append(f"title: {_yaml_quote(str(title).strip())}")
    if str(language or "").strip():
        lines.append(f"lang: {_yaml_quote(str(language).strip())}")
    lines.append("date: last-modified")
    lines.append(f"bibliography: {sources_json.name}")
    if csl_local:
        lines.append(f"csl: {_yaml_quote(csl_local)}")

    lines.append("format:")
    lines.append("  docx:")
    lines.append(f"    toc: {str(bool(docx_toc)).lower()}")
    lines.append(f"    number-sections: {str(bool(docx_number_sections)).lower()}")
    if ref_local:
        lines.append(f"    reference-doc: {_yaml_quote(ref_local)}")

    # Avoid any engine execution; our pipeline emits static markdown.
    lines.append("execute:")
    lines.append("  enabled: false")

    lines.append("---")
    lines.append("")
    lines.append(body.rstrip())
    lines.append("")

    # Ensure a bibliography rendering block exists. Quarto will only render the
    # references section when this div is present.
    if "{#refs}" not in body:
        is_en = str(language or "").lower().startswith("en")
        lines.extend(
            [
                "{{< pagebreak >}}",
                "",
                (
                    "## References {.unnumbered}"
                    if is_en
                    else "## 参考文献 {.unnumbered}"
                ),
                "",
                "::: {#refs}",
                ":::",
                "",
            ]
        )

    qmd_path.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")
    return QuartoPaths(report_qmd=qmd_path, sources_json=sources_json)


def _render_docx_in_daytona_sandbox(
    *,
    state: ReportState,
    local_project_dir: Path,
    output_path: Path,
    quarto_bin: str,
    extra_args: Sequence[str],
    snapshot: str,
    timeout_sec: int,
    upload_to_oss: bool,
) -> None:
    from daytona import Daytona, DaytonaConfig, CreateSandboxFromSnapshotParams
    from daytona.common.filesystem import FileUpload

    remote_dir = "render"
    config = DaytonaConfig()
    daytona = Daytona(config)
    params = CreateSandboxFromSnapshotParams(snapshot=str(snapshot or "quarto"))

    sandbox = daytona.create(params)
    logged_issue = False
    try:
        sandbox.process.exec(f"mkdir -p {shlex.quote(remote_dir)}")

        local_dir = local_project_dir.resolve()
        files = [p for p in local_dir.rglob("*") if p.is_file()]
        remote_dirs: set[str] = set()
        uploads: List[FileUpload] = []
        for p in files:
            rel = p.relative_to(local_dir).as_posix()
            parent = str(Path(rel).parent).replace("\\", "/")
            if parent and parent != ".":
                remote_dirs.add(f"{remote_dir}/{parent}")
            uploads.append(FileUpload(str(p), f"{remote_dir}/{rel}"))

        if uploads:
            if remote_dirs:
                mkdir_cmd = "mkdir -p " + " ".join(
                    shlex.quote(d) for d in sorted(remote_dirs)
                )
                sandbox.process.exec(mkdir_cmd)
            sandbox.fs.upload_files(uploads, timeout=int(timeout_sec))

        cmd: List[str] = [
            str(Path(str(quarto_bin or "quarto")).name or "quarto"),
            "render",
            "report.qmd",
            "--to",
            "docx",
            "--output-dir",
            ".",
            "--output",
            str(output_path.name),
        ]
        cmd.extend([str(x) for x in (extra_args or ())])
        command = " ".join(shlex.quote(x) for x in cmd)

        response = sandbox.process.exec(
            command,
            cwd=remote_dir,
            timeout=int(timeout_sec),
        )
        if response.exit_code != 0:
            state.issues_log.append(
                {
                    "type": "quarto_sandbox_failed",
                    "message": f"quarto render failed (exit_code={response.exit_code})",
                    "stdout": response.result,
                }
            )
            logged_issue = True
            raise RuntimeError(
                f"quarto failed in sandbox: exit_code={response.exit_code}\n{response.result}"
            )

        remote_docx = f"{remote_dir}/{output_path.name}"
        if not upload_to_oss:
            sandbox.fs.download_file(remote_docx, str(output_path), int(timeout_sec))
            return

        # Upload-to-OSS mode: download docx bytes from sandbox, then upload to OSS.
        from daytona import FileDownloadRequest

        dl_responses = sandbox.fs.download_files(
            [FileDownloadRequest(source=remote_docx)]
        )
        if not dl_responses:
            raise RuntimeError("sandbox download_files returned empty response")

        docx_bytes = dl_responses[0].result
        if not isinstance(docx_bytes, (bytes, bytearray)) or not docx_bytes:
            raise RuntimeError("sandbox returned empty docx content")

        # Store under thread namespace to avoid collisions.
        thread_id = get_config()["configurable"]["thread_id"]
        object_name = f"{thread_id}/{output_path.parent.name}/{output_path.name}"

        store = MinioStore(
            os.environ.get("S3_ENDPOINT"),
            os.environ.get("S3_ACCESS_KEY"),
            os.environ.get("S3_SECRET_KEY"),
            "generated-files",
        )

        store.put_object(
            object_name,
            bytes(docx_bytes),
            content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )
        url = store.get_presigned_url(object_name, download_filename=output_path.name)
        if not url:
            raise RuntimeError("failed to generate presigned url")

        # Reuse existing field name for downstream UI.
        state.final_docx_path = url
    except Exception as e:
        if not logged_issue:
            state.issues_log.append(
                {
                    "type": "quarto_sandbox_error",
                    "message": str(e),
                }
            )
        raise
    finally:
        try:
            sandbox.delete()
        except Exception:
            # Best-effort cleanup; do not mask render errors.
            pass


def render_docx_with_quarto(*, state: ReportState, output_path: Path) -> None:
    output_path = output_path.resolve()
    cfg = {**DEFAULT_CONFIG.__dict__, **(state.config or {})}
    quarto_bin = str(cfg.get("quarto_bin", "quarto") or "quarto")
    csl_path = _resolve_csl_path(cfg=cfg, issues_log=state.issues_log)
    reference_doc = str(cfg.get("quarto_reference_doc") or "")
    docx_toc = bool(cfg.get("quarto_docx_toc", True))
    docx_number_sections = bool(cfg.get("quarto_docx_number_sections", True))
    use_sandbox = bool(cfg.get("quarto_use_sandbox", True))
    upload_to_oss = bool(cfg.get("report_upload_to_oss", True))
    daytona_snapshot = str(cfg.get("quarto_daytona_snapshot") or "quarto")
    sandbox_timeout_sec = int(cfg.get("quarto_daytona_timeout_sec", 30 * 60))
    extra_args = cfg.get("quarto_extra_args", ())
    if isinstance(extra_args, str):
        extra: List[str] = [extra_args]
    else:
        extra = [str(x) for x in (extra_args or ())]

    if not use_sandbox:
        _ensure_quarto_available(quarto_bin)

    # Resolve cross-section references before rendering.
    # This fixes @tbl-xxx references that were namespaced to wrong sections.
    resolved_markdown = resolve_crossref_ids(
        state.report_markdown,
        issues_log=state.issues_log,
    )

    # qmd 和 sources.json 与 docx 同级存放
    tmp_dir = output_path.parent
    paths = write_quarto_inputs(
        out_dir=tmp_dir,
        report_qmd=normalize_citations(
            resolved_markdown,
            known_source_ids=[s.source_id for s in (state.sources or [])],
            issues_log=state.issues_log,
        ),
        sources=state.sources,
        title=getattr(getattr(state, "requirements", None), "title", "") or "",
        language=getattr(getattr(state, "requirements", None), "language", "") or "",
        csl_path=csl_path,
        reference_doc=reference_doc,
        docx_toc=docx_toc,
        docx_number_sections=docx_number_sections,
    )

    cmd: List[str] = [
        quarto_bin,
        "render",
        str(paths.report_qmd),
        "--to",
        "docx",
        "--output-dir",
        str(output_path.parent),
        "--output",
        str(output_path.name),
    ]
    cmd.extend(extra)

    if use_sandbox:
        _render_docx_in_daytona_sandbox(
            state=state,
            local_project_dir=tmp_dir,
            output_path=output_path,
            quarto_bin=quarto_bin,
            extra_args=extra,
            snapshot=daytona_snapshot,
            timeout_sec=sandbox_timeout_sec,
            upload_to_oss=upload_to_oss,
        )
        return

    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"quarto failed: {e}\ncmd: {' '.join(cmd)}") from e
