from typing import Optional

from crypto_agent.toolkits.code_search.repo_index.codeblocks.parser.parser import CodeParser
from crypto_agent.toolkits.code_search.repo_index.codeblocks.parser.python import PythonParser


def is_supported(language: str) -> bool:
    return language in ['python', 'java', 'typescript', 'javascript']


def create_parser(language: str, **kwargs) -> Optional[CodeParser]:
    if language == 'python':
        return PythonParser(**kwargs)

    raise NotImplementedError(f'Language {language} is not supported.')
