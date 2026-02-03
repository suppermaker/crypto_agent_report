# from typing import Optional

# # from repo_index.codeblocks.parser.java import JavaParser
# from crypto_agent_capabilities.code_search.repo_index.codeblocks.parser.parser import CodeParser
# from crypto_agent_capabilities.code_search.repo_index.codeblocks.parser.python import PythonParser


# def supports_codeblocks(path: str):
#     return path.endswith('.py')


# def get_parser_by_path(file_path: str) -> Optional[CodeParser]:
#     if file_path.endswith('.py'):
#         return PythonParser()
#     # elif file_path.endswith('.java'):
#     #     return JavaParser()
#     else:
#         return None
from typing import Optional

from crypto_agent_capabilities.code_search.repo_index.codeblocks.parser.create import (
    create_parser,
    is_supported,
)
from crypto_agent_capabilities.code_search.repo_index.codeblocks.parser.parser import (
    CodeParser,
)

from crypto_agent_capabilities.code_search.repo_index.codeblocks.parser.notebook import (
    NotebookParser,
)
def supports_codeblocks(path: str):
    fileExtension = path.lower().rsplit(".", 1)[-1] if "." in path else ""

    fileExtension_to_language = {
        "py": "python",
        "java": "java",
        "sol": "solidity",
        "cpp": "cpp",
        "cc": "cpp",
        "cxx": "cpp",
        "hpp": "cpp",
        "h": "cpp",  # 通常视为 C++ 或 C
        "c": "c",
        "rs": "rust",
        "ipynb": "notebook",
    }

    language = fileExtension_to_language.get(fileExtension)
    if language == "c":
        language = "cpp"
    return bool(language and is_supported(language))


def get_parser_by_path(file_path: str) -> Optional[CodeParser]:
    ext = file_path.lower().rsplit(".", 1)[-1] if "." in file_path else ""
    ext_to_language = {
        "py": "python",
        "java": "java",
        "sol": "solidity",
        "cpp": "cpp",
        "cc": "cpp",
        "cxx": "cpp",
        "hpp": "cpp",
        "h": "cpp",
        "c": "c",
        "rs": "rust",
        "ipynb": "notebook",
    }
    language = ext_to_language.get(ext)
    if language == "c":
        language = "cpp"

    if language and is_supported(language):
        return create_parser(language)
    return None
