from deepagents import FilesystemMiddleware
from deepagents.middleware import SkillsMiddleware
from langchain.agents.middleware import TodoListMiddleware

from crypto_agent_domain.dp.utils.paths import get_skills_dir


def _build_skills_middlewares(backend):
    if backend is None:
        return []
    return [SkillsMiddleware(backend=backend, sources=[get_skills_dir()])]


def build_chat_middlewares(backend):
    middlewares = [TodoListMiddleware()]
    middlewares.extend(_build_skills_middlewares(backend))
    if backend is not None:
        middlewares.append(FilesystemMiddleware(backend=backend))
    return middlewares


def build_planner_middlewares(backend):
    return _build_skills_middlewares(backend)


def build_coding_middlewares(backend):
    return build_chat_middlewares(backend)
