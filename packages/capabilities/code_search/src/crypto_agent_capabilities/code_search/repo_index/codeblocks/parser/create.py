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

from crypto_agent_capabilities.code_search.repo_index.codeblocks.parser.cpp import (
    CppParser,
)


from crypto_agent_capabilities.code_search.repo_index.codeblocks.parser.rust import (
    RustParser,
)

from crypto_agent_capabilities.code_search.repo_index.codeblocks.parser.notebook import (
    NotebookParser,
)

def is_supported(language: str) -> bool:
    # return language in ['python', 'java', 'typescript', 'javascript']
    return language in ["python", "java", "solidity","cpp", "rust","c","notebook"]


def create_parser(language: str, **kwargs) -> Optional[CodeParser]:
    if language == "python":
        return PythonParser(**kwargs)

    if language == "solidity":
        return SolidityParser(**kwargs)

    if language == "cpp" or language == "c":
        return CppParser(**kwargs)

    if language == "rust":
        return RustParser(**kwargs)

    if language == "notebook":
        return NotebookParser(**kwargs)

    raise NotImplementedError(f"Language {language} is not supported.")
