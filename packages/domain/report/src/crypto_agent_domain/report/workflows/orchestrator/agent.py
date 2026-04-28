"""兼容导出 orchestrator 子图。

真实实现已迁入 graph.py：那里负责 snapshot、ctx_buffer、消息窗口和工具结果瘦身。
保留本文件是为了不破坏上层 `workflows.orchestrator.agent` 导入路径。
"""

from .graph import agent, orchestrator

__all__ = ["agent", "orchestrator"]
