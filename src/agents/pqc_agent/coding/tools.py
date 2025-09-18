from langchain_core.tools import tool


@tool
def finish():
    """
    Finish the interaction when the task is complete OR if the assistant cannot proceed further with the task.
    """
    return "Task completed. No further action required."


@tool
def skip_tool():
    """
    This is a placeholder tool that does nothing.
    It MUST be used if no tool is needed before finish.
    """
    return (
        "Verify if the found locations contain all the necessary information to address the task, and check for any relevant references in other parts of the codebase that may not have appeared in the search results. "
        "If not, continue searching for additional locations related to the task.\n"
        # 'Verify that you have carefully analyzed the impact of the found locations on the repository, especially their dependencies. '
        "If you think you can solved the task based on the information currently obtained, please send your final answer to user through message and then call `finish` to finish.\n"
        "IMPORTANT: YOU SHOULD NEVER ASK FOR HUMAN HELP.\n"
    )
