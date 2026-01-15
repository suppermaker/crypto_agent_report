from crypto_agent_core.core.agents import DomainAgent

agents_registry = {}
agent_description_mapping = {}
agent_runnable_mapping = {}

def init_registry():
    for domain_agent in DomainAgent.__subclasses__():
        agents_registry[domain_agent.name] = domain_agent
        agent_description_mapping[domain_agent.name] = domain_agent.description
        agent_runnable_mapping[domain_agent.name] = domain_agent.runnable
    print("Registered Agents:", agents_registry)

