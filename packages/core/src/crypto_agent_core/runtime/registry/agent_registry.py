from crypto_agent_core.core.agents import DomainAgent

agents_registry: dict[str, type[DomainAgent]] = {}
agent_description_mapping: dict[str, str] = {}


def init_registry():
    for domain_agent in DomainAgent.__subclasses__():
        agents_registry[domain_agent.name] = domain_agent
        agent_description_mapping[domain_agent.name] = domain_agent.description
    print("Registered Agents:", agents_registry)
