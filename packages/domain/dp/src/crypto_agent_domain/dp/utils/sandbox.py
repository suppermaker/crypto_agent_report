import os
from typing import Callable, Optional, Union

from deepagents.backends.sandbox import BaseSandbox

from crypto_agent_infra.sandbox.DaytonaBackend import sandbox_snapshot


BackendType = Union[BaseSandbox, Callable[..., BaseSandbox], None]


def apply_dp_sandbox_snapshot(backend: BackendType) -> BackendType:
    """
    如果设置了 DP_SANDBOX_SNAPSHOT ，则包装后端工厂，以便在快照上下文中创建沙箱。
    否则，按原样返回后端。
    """
    snapshot = "dp-sandbox-dev"
    if not snapshot or backend is None:
        return backend

    def _wrapped_backend(*args, **kwargs):
        with sandbox_snapshot(snapshot):
            return backend(*args, **kwargs) if callable(backend) else backend

    return _wrapped_backend
