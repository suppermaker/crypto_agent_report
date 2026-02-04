from __future__ import annotations

"""Domain-specific implementations.

Keep domain policy and search orchestration here so the rest of the pipeline can
depend on a stable, domain-agnostic interface.
"""

__all__ = [
    "default_domain",
    "pqc",
]
