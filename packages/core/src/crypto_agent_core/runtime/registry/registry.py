import os
from collections import UserDict
from importlib.metadata import entry_points

agent_description_mapping: dict[str, str] = {}

blacklisted_agents = set(filter(None, map(str.strip, os.getenv("BLACKLISTED_AGENTS", "").split(","))))

class AgentRegistry(UserDict):
    def __init__(self, group: str):
        super().__init__()
        eps = entry_points().select(group=group)
        for ep in eps:
            if ep.name in blacklisted_agents:
                continue
            plugin_class = ep.load()
            self.data[plugin_class.name] = plugin_class


agent_registry = AgentRegistry("crypto_agent.domain")

print("Registered Agents:", agent_registry)

for name, domain_agent in agent_registry.items():
    agent_description_mapping[name] = domain_agent.description

print("Agent Descriptions:", agent_description_mapping)
