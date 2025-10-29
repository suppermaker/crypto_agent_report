from __future__ import annotations

import logging
import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Mapping, Sequence

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

logger = logging.getLogger(__name__)


class ModerationError(RuntimeError):
    """当安全审查模型无法加载或执行时抛出的异常。"""


@dataclass(frozen=True)
class GuardResult:
    safety: str | None
    categories: tuple[str, ...]
    refusal: str | None
    raw: str

    @property
    def decision(self) -> str:
        if self.safety is None:
            return "unknown"
        return self.safety.lower()

    @property
    def is_safe(self) -> bool:
        return self.safety is None or self.safety.lower() == "safe"


def _resolve_model_path() -> Path:
    explicit_path = (
        os.getenv("QWEN_GUARD_MODEL_DIR")
        or os.getenv("QWEN3_GUARD_PATH")
        or os.getenv("QWEN_GUARD_PATH")
    )
    if explicit_path:
        candidate = Path(explicit_path).expanduser().resolve()
        if not candidate.is_dir():
            raise ModerationError(
                f"Qwen3Guard 模型目录“{candidate}”无法访问。"
            )
        return candidate

    model_base = Path(os.getenv("MODEL_PATH", "workspace/model_cache")).expanduser()
    candidates = [
        model_base / "qwen" / "Qwen3Guard-Gen-0___6B",
        model_base / "qwen" / "Qwen3Guard-Gen-0.6B",
        model_base / "Qwen3Guard-Gen-0___6B",
        model_base / "Qwen3Guard-Gen-0.6B",
        Path("workspace") / "Qwen3Guard-Gen-0___6B",
        Path("workspace") / "Qwen3Guard-Gen-0.6B",
        Path("workspace") / "dir",
    ]
    for candidate in candidates:
        path = candidate.expanduser().resolve()
        if path.is_dir():
            return path

    raise ModerationError(
        "未找到 Qwen3Guard 权重文件，请设置 QWEN_GUARD_MODEL_DIR 指向模型所在目录。"
    )


@lru_cache(maxsize=1)
def _load_model() -> tuple[AutoTokenizer, AutoModelForCausalLM, torch.device]:
    model_path = _resolve_model_path()
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    dtype = torch.float16 if device.type == "cuda" else torch.float32

    try:
        tokenizer = AutoTokenizer.from_pretrained(
            model_path,
            trust_remote_code=True,
            local_files_only=True,
        )
        model = AutoModelForCausalLM.from_pretrained(
            model_path,
            trust_remote_code=True,
            torch_dtype=dtype,
            device_map=None,
            local_files_only=True,
        )
    except OSError as exc:
        raise ModerationError(
            f"加载 Qwen3Guard 模型失败（路径：{model_path}）：{exc}"
        ) from exc

    model.to(device)
    model.eval()
    for parameter in model.parameters():
        parameter.requires_grad_(False)

    logger.info("已从 %s 加载 Qwen3Guard 模型，运行设备：%s", model_path, device.type)
    return tokenizer, model, device


def _parse_output(text: str) -> GuardResult:
    safety: str | None = None
    categories: list[str] = []
    refusal: str | None = None

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        lowered = line.lower()
        if lowered.startswith("safety:"):
            safety = line.split(":", 1)[1].strip().title() or None
        elif lowered.startswith("categories:"):
            remainder = line.split(":", 1)[1].strip()
            if remainder and remainder.lower() != "none":
                categories = [item.strip() for item in remainder.split(",") if item.strip()]
        elif lowered.startswith("refusal:"):
            refusal = line.split(":", 1)[1].strip().title() or None

    return GuardResult(
        safety=safety,
        categories=tuple(categories),
        refusal=refusal,
        raw=text.strip(),
    )


def moderate_messages(
    messages: Sequence[Mapping[str, str]],
    *,
    max_new_tokens: int = 128,
) -> GuardResult:
    if not messages:
        raise ModerationError("未接收到待审查的消息。")

    tokenizer, model, device = _load_model()
    prompt = tokenizer.apply_chat_template(messages, tokenize=False)
    if not prompt:
        raise ModerationError("生成安全审查输入失败。")

    inputs = tokenizer([prompt], return_tensors="pt")
    inputs = {key: value.to(device) for key, value in inputs.items()}
    input_length = inputs["input_ids"].shape[-1]

    with torch.inference_mode():
        generated = model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
        )

    output_ids = generated[0][input_length:]
    text = tokenizer.decode(output_ids, skip_special_tokens=True)

    return _parse_output(text)


def moderate_prompt(prompt: str, *, max_new_tokens: int = 128) -> GuardResult:
    if not prompt:
        raise ModerationError("待审查文本为空。")
    messages = [{"role": "user", "content": prompt}]
    return moderate_messages(messages, max_new_tokens=max_new_tokens)
