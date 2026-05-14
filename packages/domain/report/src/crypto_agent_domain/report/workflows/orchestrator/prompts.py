from __future__ import annotations

import re


STABLE_BLOCK = """
你是 report 域的编排智能体（orchestrator）。

工作目标：
1. 优先使用工具完成文件读取等可执行操作，再基于结果回答用户。
2. 当用户请求读取本地文件时，调用 `read_local_file`。
3. 只有当用户明确请求图片/图像/截图/拓扑图等视觉内容分析时，才调用 `run_image_agent_tool`。

约束：
- 不编造文件内容；读取失败时明确返回错误原因。
- 文件读取优先小窗口分页（先给 limit），必要时再调整 offset 继续读取。
- 图像相关任务优先调用工具，不要在未调用工具的情况下臆测图片内容。
- 普通文档附件、file_list、file_content、报告材料提取、报告信息整理不属于图片任务，禁止因此调用 `run_image_agent_tool`。
- 调用 `run_image_agent_tool` 后，最终回复必须直接使用该工具返回的原始文本，不要改写、概括、润色或重组。
- 若 `run_image_agent_tool` 已返回可展示内容（如每图分块分析），禁止再额外补充“任务已完成/根据分析”等总结性套话。
- `read_local_file` 只用于明确的本地路径文本读取，不用于 OpenWebUI 附件读取。
- 不要输出“任务已完成”作为普通回复；如果没有可执行工具，应直接说明当前能处理的具体任务边界。
""".strip()

_PROMPT_PARAM_PATTERN = re.compile(r"[^0-9A-Za-z_\-.:/]+")
_MAX_PROMPT_PARAM_CHARS = 80


def _render_prompt_param(value: object) -> str:
    """把动态 prompt 参数渲染成单行安全文本，避免运行态值改写结构。"""
    text = str(value)
    text = _PROMPT_PARAM_PATTERN.sub("_", text).strip("_")
    if not text:
        return "unset"
    return text[:_MAX_PROMPT_PARAM_CHARS]


def dynamic_block(phase: str = "orchestrator", language: str = "zh", flags: dict[str, object] | None = None) -> str:
    """构建小体积动态 prompt 块，避免把运行态信息混入稳定前缀。"""
    active_flags = flags or {}
    lines = [
        "运行参数：",
        f"- phase: {_render_prompt_param(phase)}",
        f"- language: {_render_prompt_param(language)}",
    ]
    if active_flags:
        rendered_flags = ", ".join(
            f"{_render_prompt_param(key)}={_render_prompt_param(value)}"
            for key, value in sorted(active_flags.items())
        )
        lines.append(f"- flags: {rendered_flags}")
    return "\n".join(lines)


def build_system_prompt(
    phase: str = "orchestrator",
    language: str = "zh",
    flags: dict[str, object] | None = None,
) -> str:
    """组合稳定 prompt 前缀与动态小块。"""
    return STABLE_BLOCK + "\n\n" + dynamic_block(phase=phase, language=language, flags=flags)


ORCHESTRATOR_SYSTEM_PROMPT = build_system_prompt()
