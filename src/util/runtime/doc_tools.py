from litellm import (
    ChatCompletionToolParam,
    ChatCompletionToolParamFunctionChunk,
)


_READDOCS_DESCRIPTION = """
Searches the codebase to retrieve the complete implementations of specified entities based on the provided entity names. 
The tool can handle specific entity queries such as function names, class names, or file paths.

**Usage Example:**
# Search for a specific function implementation
read_usage_docs(['src/my_file.py:MyClass.func_name'])

# Search for a file's complete content
read_usage_docs(['src/my_file.py'])

**Entity Name Format:**
- To specify a function or class, use the format: `file_path:QualifiedName`
  (e.g., 'src/helpers/math_helpers.py:MathUtils.calculate_sum').
- To search for a file's content, use only the file path (e.g., 'src/my_file.py').
"""

DocsReadingTool = ChatCompletionToolParam(
    type='function',
    function=ChatCompletionToolParamFunctionChunk(
        name='read_usage_docs',
        description=_READDOCS_DESCRIPTION,
        parameters={
            'type': 'object',
            'properties': {
                'entity_names': {
                    'type': 'array',
                    'items': {'type': 'string'},
                    'description': (
                        "A list of keywords to query. Each keywords name can represent a function, class, or file. "
                        "For functions or classes, the format should be 'file_path:QualifiedName' "
                        "(e.g., 'src/helpers/math_helpers.py:MathUtils.calculate_sum'). "
                        "For files, use just the file path (e.g., 'src/my_file.py')."
                    )
                }
            },
            'required': ['entity_names'],
        },
    ),
)
