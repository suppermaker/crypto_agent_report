import logging
import os
from collections import UserDict
from functools import cache
from importlib.metadata import entry_points

logger = logging.getLogger(__name__)
DOMAIN_AGENT_ENTRY_POINT_GROUP = "crypto_agent.domain"


class AgentRegistry(UserDict):
    def __init__(self, group: str):
        super().__init__()
        blacklisted_agents = set(
            filter(None, map(str.strip, os.getenv("BLACKLISTED_AGENTS", "").split(",")))
        )
        logger.info(f"Blacklisted Agents: {blacklisted_agents}")
        eps = entry_points().select(group=group)
        for ep in eps:
            if ep.name in blacklisted_agents:
                continue
            plugin_class = ep.load()
            self.data[plugin_class.name] = plugin_class

    def capability_manifests(self) -> dict[str, dict]:
        return {
            name: agent_class.capability_metadata()
            for name, agent_class in self.data.items()
        }


@cache
def get_agent_registry() -> AgentRegistry:
    registry = AgentRegistry(DOMAIN_AGENT_ENTRY_POINT_GROUP)
    logger.info(f"Registered Agents: {list(registry.keys())}")
    return registry
