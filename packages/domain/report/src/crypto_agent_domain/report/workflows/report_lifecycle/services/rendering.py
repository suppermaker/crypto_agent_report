from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from docxtpl import DocxTemplate
from jinja2 import Environment, StrictUndefined
from jinja2.exceptions import UndefinedError
from pydantic import BaseModel, Field

from crypto_agent_domain.report.domain.report_rendering import (
    complete_render_context,
    merge_up_one_layer,
    missing_required_variables,
    pre_process_data,
)

from ..lifecycle import ErrorCode, QualityGateResult, ServiceResult
from ..lifecycle.errors import sanitize_error_details


DEFAULT_TEMPLATE_PATH = (
    Path(__file__).resolve().parents[3]
    / "assets"
    / "templates"
    / "report_template_v3.docx"
)
DEFAULT_RENDER_OUTPUT_DIR = (Path(__file__).resolve().parents[1] / "output" / "render").resolve()
BEIJING_TZ = ZoneInfo("Asia/Shanghai")


class ReportRenderingInput(BaseModel):
    generated_data_path: str | None = None
    generated_data: dict[str, Any] | None = None
    generated_data_roots: list[str] = Field(default_factory=list)
    template_path: str | None = None
    template_roots: list[str] = Field(default_factory=list)
    output_dir: str | None = None
    output_root: str | None = None
    render_context: dict[str, Any] = Field(default_factory=dict)


class ReportRenderingResult(BaseModel):
    template_path: str
    generated_data_path: str | None = None
    report_draft_path: str
    render_key_count: int


class ReportRenderingService:
    def render(self, payload: ReportRenderingInput) -> ServiceResult:
        try:
            template_path = self._resolve_template_path(payload)
            generated_data = payload.generated_data
            generated_data_path = None
            if generated_data is None:
                if payload.generated_data_path is None:
                    raise ValueError("Report rendering requires generated data")
                generated_data_path = _resolve_existing_file(
                    payload.generated_data_path, payload.generated_data_roots, "generated_data_roots", "generated_data_path",
                )
                generated_data = self._load_generated_data(generated_data_path)
            elif payload.generated_data_path is not None:
                raise ValueError("Report rendering accepts one generated data source")

            output_dir = self._resolve_output_dir(payload)
            output_dir.mkdir(parents=True, exist_ok=True)
            output_path = output_dir / self._build_output_filename()

            render_context = dict(payload.render_context)
            render_context.update(merge_up_one_layer(generated_data))
            render_context = complete_render_context(render_context)
            render_context = pre_process_data(render_context)

            doc = DocxTemplate(template_path)
            missing_variables = missing_required_variables(
                set(doc.get_undeclared_template_variables()),
                render_context,
            )
            if missing_variables:
                raise UndefinedError(f"'{missing_variables[0]}' is undefined")
            doc.render(render_context, jinja_env=Environment(undefined=StrictUndefined))
            doc.save(output_path)

            result = ReportRenderingResult(
                template_path=str(template_path),
                generated_data_path=str(generated_data_path) if generated_data_path else None,
                report_draft_path=str(output_path),
                render_key_count=len(render_context),
            )
            return ServiceResult(
                status="succeeded",
                gate_results=[QualityGateResult(gate="render", passed=True, message="report rendered")],
                data=result.model_dump(mode="json"),
            )
        except Exception as exc:
            data = _render_error_data(exc)
            details_payload: dict[str, Any] = {"error_class": type(exc).__name__, "gate": "render"}
            if data.get("missing_variable"):
                details_payload["resource_ref"] = data["missing_variable"]
            details = sanitize_error_details(details_payload)
            return ServiceResult(
                status="failed",
                gate_results=[
                    QualityGateResult(
                        gate="render",
                        passed=False,
                        message="report rendering failed",
                        error_code=ErrorCode.TOOL_EXECUTION_FAILED,
                        error_details=details,
                    )
                ],
                error_code=ErrorCode.TOOL_EXECUTION_FAILED,
                error_details=details,
                message="report rendering failed",
                data=data,
            )

    def _resolve_template_path(self, payload: ReportRenderingInput) -> Path:
        template_path = Path(payload.template_path).expanduser().resolve() if payload.template_path else DEFAULT_TEMPLATE_PATH
        if not template_path.is_file():
            raise FileNotFoundError(f"template_path does not exist: {template_path}")

        roots = [Path(root).expanduser().resolve() for root in payload.template_roots]
        if not roots:
            raise ValueError("template_roots is required.")
        if not any(_is_relative_to(template_path, root) for root in roots):
            raise ValueError("template_path is outside allowed template roots.")
        return template_path

    def _resolve_output_dir(self, payload: ReportRenderingInput) -> Path:
        output_dir = Path(payload.output_dir).expanduser().resolve() if payload.output_dir else DEFAULT_RENDER_OUTPUT_DIR
        if payload.output_dir and not payload.output_root:
            raise ValueError("output_root is required when output_dir is customized.")
        output_root = Path(payload.output_root).expanduser().resolve() if payload.output_root else DEFAULT_RENDER_OUTPUT_DIR
        if not _is_relative_to(output_dir, output_root):
            raise ValueError("output_dir is outside output_root.")
        return output_dir

    @staticmethod
    def _load_generated_data(path: Path) -> dict[str, Any]:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("generated_data_path must contain a JSON object.")
        return data

    @staticmethod
    def _build_output_filename() -> str:
        timestamp = datetime.now(BEIJING_TZ).strftime("%Y%m%d_%H%M%S_%f")
        return f"crypto_report_{timestamp}.docx"


def _is_relative_to(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def _resolve_existing_file(path: str, roots: list[str], roots_field: str, path_field: str) -> Path:
    if not roots:
        raise ValueError(f"{roots_field} is required.")
    target = Path(path).expanduser().resolve()
    resolved_roots = [Path(root).expanduser().resolve() for root in roots]
    if not any(_is_relative_to(target, root) for root in resolved_roots):
        raise ValueError(f"{path_field} is outside allowed roots.")
    if not target.is_file():
        raise FileNotFoundError(f"{path_field} does not exist.")
    return target


def _render_error_data(exc: Exception) -> dict[str, Any]:
    data = {"error_class": type(exc).__name__, "message": str(exc)}
    if isinstance(exc, UndefinedError):
        match = re.search(r"'([^']+)'\s+is undefined", str(exc))
        if match:
            data["missing_variable"] = match.group(1)
    return data
