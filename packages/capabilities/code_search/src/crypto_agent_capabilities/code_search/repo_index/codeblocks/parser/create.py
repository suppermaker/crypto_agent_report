from typing import Optional

from crypto_agent_capabilities.code_search.repo_index.codeblocks.parser.parser import (
    CodeParser,
)
from crypto_agent_capabilities.code_search.repo_index.codeblocks.parser.python import (
    PythonParser,
)
from crypto_agent_capabilities.code_search.repo_index.codeblocks.parser.solidity import (
    SolidityParser,
)


def is_supported(language: str) -> bool:
    # return language in ['python', 'java', 'typescript', 'javascript']
    return language in ["python", "java", "solidity"]


def create_parser(language: str, **kwargs) -> Optional[CodeParser]:
    if language == "python":
        return PythonParser(**kwargs)

    if language == "solidity":
        return SolidityParser(**kwargs)

    raise NotImplementedError(f"Language {language} is not supported.")
