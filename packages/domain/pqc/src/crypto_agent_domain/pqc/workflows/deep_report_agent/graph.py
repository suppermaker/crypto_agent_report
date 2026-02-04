from __future__ import annotations
from .build_graph import build_pqc_report_graph


pqc_deep_report_workflow = build_pqc_report_graph(
    config_overrides={"max_queries_per_section": 2}
)
