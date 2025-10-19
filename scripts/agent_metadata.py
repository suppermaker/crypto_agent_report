#!/usr/bin/env python3
"""
Fetch and display metadata for a given agent by reusing the SubAgentRegistry loader.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def _configure_sys_path() -> Path:
    project_root = Path(__file__).resolve().parent.parent
    src_root = project_root / "src"
    if str(src_root) not in sys.path:
        sys.path.insert(0, str(src_root))
    return src_root


def _load_agent_metadata(agent_name: str) -> dict[str, object]:
    src_root = _configure_sys_path()

    # Deferred import so sys.path adjustments are in effect.
    from crypto_agent.router.sub_agent_registry import SubAgentRegistry

    candidate_paths = (
        # src_root / "agents" / agent_name / "graph.py",
        src_root / "crypto_agent" / "agents" / agent_name / "graph.py",
    )

    target_path = next((path for path in candidate_paths if path.exists()), None)
    if target_path is None:
        raise FileNotFoundError(f"No graph.py found for agent '{agent_name}'.")

    agent = SubAgentRegistry.load_agent(
        module_base_path=src_root,
        file_path=target_path,
        instance_name="agent",
        description_export_name="description",
        capabilities_export_name="capabilities",
        default_capabilities={"coding"},
    )

    if agent is None:
        raise RuntimeError(f"Failed to load agent metadata for '{agent_name}'.")

    if agent.name != agent_name:
        raise RuntimeError(
            f"Loaded agent name '{agent.name}' did not match requested '{agent_name}'."
        )

    return {
        "name": agent.name,
        "description": agent.description,
        "capabilities": sorted(agent.capabilities),
        "agent_type": f"{agent.agent.__class__.__module__}.{agent.agent.__class__.__qualname__}",  # noqa: E501
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Display metadata for a specific agent."
    )
    parser.add_argument("agent_name", help="Agent name (directory name under src/crypto_agent/agents)")
    args = parser.parse_args()

    try:
        metadata = _load_agent_metadata(args.agent_name)
    except Exception as exc:  # noqa: BLE001
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    print(json.dumps(metadata, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
