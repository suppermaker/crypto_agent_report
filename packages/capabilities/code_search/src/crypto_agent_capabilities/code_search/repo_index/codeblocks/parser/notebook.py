import json
import logging
from typing import Optional

from crypto_agent_capabilities.code_search.repo_index.codeblocks.codeblocks import CodeBlock
from crypto_agent_capabilities.code_search.repo_index.codeblocks.parser.python import PythonParser

logger = logging.getLogger(__name__)


class NotebookParser(PythonParser):
    """
    Parses Jupyter Notebooks (.ipynb) by extracting code cells
    and treating them as a single Python script.
    """

    def parse(self, content: str, file_path: Optional[str] = None) -> CodeBlock:
        try:
            # Jupyter Notebook is just a JSON file
            nb_data = json.loads(content)

            extracted_code = []

            # Iterate over cells
            cells = nb_data.get("cells", [])
            for cell in cells:
                if cell.get("cell_type") == "code":
                    source = cell.get("source", [])

                    # Source can be a list of strings or a single string
                    if isinstance(source, list):
                        cell_code = "".join(source)
                    else:
                        cell_code = str(source)

                    extracted_code.append(cell_code)
                    # Add newlines between cells to keep separation roughly correct
                    extracted_code.append("\n\n")

            full_code = "".join(extracted_code)

            # Delegate actual parsing to the PythonParser (which uses Tree-sitter)
            # using the extracted pure Python code
            return super().parse(full_code, file_path)

        except json.JSONDecodeError:
            logger.error(f"Failed to parse .ipynb JSON for file: {file_path}")
            # Return an empty block or let super try (which will likely fail on JSON)
            return super().parse("", file_path)
        except Exception as e:
            logger.error(f"Error extracting code from notebook {file_path}: {e}")
            return super().parse("", file_path)

    @property
    def language(self):
        return "notebook"