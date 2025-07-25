from plugins.location_tools.repo_ops.repo_ops import (
    search_code_snippets,
    get_entity_contents,
    explore_graph_structure,
    explore_tree_structure,
)
from plugins.location_tools.interpreter.interpreter import run_python_interpreter
import asyncio
import nest_asyncio

from IPython.utils.capture import capture_output
from IPython.terminal.interactiveshell import TerminalInteractiveShell


def execute_ipython(code_to_execute):
    # Manually initialize an IPython shell
    ipython_shell = TerminalInteractiveShell.instance()

    # Inject the function into the IPython environment
    ipython_shell.user_ns['search_code_snippets'] = search_code_snippets
    ipython_shell.user_ns['get_entity_contents'] = get_entity_contents
    ipython_shell.user_ns['explore_graph_structure'] = explore_graph_structure
    ipython_shell.user_ns['explore_tree_structure'] = explore_tree_structure
    # ipython_shell.user_ns['explore_repo_structure'] = explore_repo_structure
    # ipython_shell.user_ns['search_interactions_among_modules'] = search_interactions_among_modules


    # 为异步函数创建同步包装器
    def sync_run_python_interpreter(*args, **kwargs):
        """同步包装器，用于在 IPython 中调用异步的 run_python_interpreter"""
        # 使用 nest_asyncio 允许在已有事件循环中运行异步代码
        nest_asyncio.apply()
        
        # 获取或创建事件循环
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        return loop.run_until_complete(run_python_interpreter(*args, **kwargs))
    
    
    ipython_shell.user_ns['run_python_interpreter'] = sync_run_python_interpreter    


    # Execute the code in the IPython shell
    with capture_output() as captured:
        ipython_shell.run_cell(code_to_execute)

    output = ''
    if captured.stdout:
        output += captured.stdout
    if captured.stderr:
        output += captured.stderr

    return output if output else None