#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 1 ]]; then
  echo "usage: scripts/qwen_review.sh /tmp/qwen-review-*.diff" >&2
  exit 2
fi

DIFF_FILE="$1"
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
QWEN_BIN="${REPO_ROOT}/scripts/qwen"

case "${DIFF_FILE}" in
  /tmp/qwen-review-*.diff) ;;
  *)
    echo "diff file must match /tmp/qwen-review-*.diff" >&2
    exit 2
    ;;
esac

if [[ ! -f "${DIFF_FILE}" || -L "${DIFF_FILE}" ]]; then
  echo "diff file must be a regular non-symlink file" >&2
  exit 2
fi

if [[ ! -x "${QWEN_BIN}" ]]; then
  echo "missing executable local reviewer: scripts/qwen" >&2
  echo "create scripts/qwen as a fixed local/approved Qwen-Code command wrapper" >&2
  exit 127
fi

# 只把 diff 文件路径交给本地 reviewer；reviewer 不应自行扫描仓库或改文件。
exec "${QWEN_BIN}" \
  "只读审查 diff 文件：${DIFF_FILE}

安全边界：
- 只允许审查该 diff 文件内容。
- 禁止读取 .env、密钥、凭据、token、无关私有目录。
- 禁止修改文件。
- 禁止运行破坏性命令。

审查输出：
- 按 P0/P1/P2/P3 分级列出问题。
- 每条问题必须给出证据、风险和建议。
- 如果没有阻塞问题，请明确说明。"
