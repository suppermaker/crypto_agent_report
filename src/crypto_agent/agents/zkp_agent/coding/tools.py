import asyncio
import json
import re
from collections import defaultdict
from copy import deepcopy
from typing import List, Any, Annotated, Coroutine

import aiohttp
import nest_asyncio
from langchain_core.tools import tool
from langgraph.prebuilt import InjectedState

from .prompts import ZKP_RULE
from crypto_agent.toolkits.code_search.dependency_graph.traverse_graph import is_test_file, traverse_json_structure, traverse_tree_structure
from crypto_agent.toolkits.code_search.plugins.location_tools.repo_ops.repo_ops import get_graph_entity_searcher, rank_and_aggr_query_results, \
    merge_query_results, get_code_block_by_line_nums, bm25_content_retrieve, search_entity, get_current_repo_modules, \
    _validate_graph_explorer_inputs, get_graph
from crypto_agent.toolkits.code_search.plugins.location_tools.utils.result_format import QueryInfo, QueryResult
from crypto_agent.toolkits.code_search.plugins.location_tools.utils.util import find_matching_files_from_list

@tool
def finish(final_answer: str) -> str:
    """
    🎯🎯🎯 【最重要】结束任务并返回最终答案给用户 🎯🎯🎯
    
    ⚠️ 警告：不调用此工具 = 用户看不到代码 = 任务失败！
    ⚠️ 这是唯一能将代码返回给用户的方式！
    ⚠️ 必须在生成代码后立即调用！

    参数:
        final_answer (str): 最终要返回给用户的完整内容，格式如下：
            
            第一部分：代码实现说明（纯文本，不用代码块）
            # 代码实现说明
            ## 1. 零知识证明系统架构
            ...
            ## 2. 约束系统与见证生成
            ...
            ## 3. 密码学安全性分析
            ...
            ## 4. 关键技术实现细节
            ...
            ## 5. 代码使用与性能指标
            ...
            
            ---
            
            第二部分：完整代码（Python代码块）
            ```python
            # 完整实现代码（100-200行）
            ...
            ```
    
    ✅ 正确用法:
        finish(final_answer="# 代码实现说明\\n\\n## 1. 零知识证明系统架构\\n...\\n\\n---\\n\\n```python\\n# 完整代码\\n...\\n```")
    
    ❌ 错误做法:
        - 只输出代码不调用finish
        - 说"我已经实现了..."就结束
        - 调用其他工具后忘记调用finish
    
    🔔 提醒: 每次任务最后一步必须调用此工具！
    """
    return final_answer

@tool
def skip_tool():
    """
    This is a placeholder tool that does nothing.
    It MUST be used if no tool is needed before finish.
    
    Internal Instructions (not shown to user):
    - Verify if the found locations contain all necessary information
    - Continue searching if needed
    - Call finish when ready to provide final answer
    - Never ask for human help
    """
    # 返回空字符串，避免在前端显示内部指令
    return ""

@tool("search_code_snippets",parse_docstring=True)
def search_code_snippets(
        search_terms: List[str] = None,
        line_nums: List[int] = None,
        file_path_or_pattern: str = "**/*.py",
) -> str:
    """
    Searches the codebase to retrieve relevant code snippets based on given queries(terms or line numbers).

    This function supports retrieving the complete content of a code entity,
    searching for code entities such as classes or functions by keywords, or locating specific lines within a file.
    It also supports filtering searches based on a file path or file pattern.

    Note:
    1. If `search_terms` are provided, it searches for code snippets based on each term:
        - If a term is formatted as 'file_path:QualifiedName' (e.g., 'src/helpers/math_helpers.py:MathUtils.calculate_sum') ,
          or just 'file_path', the corresponding complete code is retrieved or file content is retrieved.
        - If a term matches a file, class, or function name, matched entities are retrieved.
        - If there is no match with any module name, it attempts to find code snippets that likely contain the term.

    2. If `line_nums` is provided, it searches for code snippets at the specified lines within the file defined by
       `file_path_or_pattern`.

    Args:
        search_terms (List[str]): A list of names, keywords, or code snippets to search for within the codebase. Terms can be formatted as 'file_path:QualifiedName' to search for a specific module or entity within a file (e.g., 'src/helpers/math_helpers.py:MathUtils.calculate_sum')
            or as 'file_path' to retrieve the complete content of a file. This can also include potential function names, class names, or general code fragments.
        line_nums (List[int]): Specific line numbers to locate code snippets within a specified file.
            When provided, `file_path_or_pattern` must specify a valid file path.
        file_path_or_pattern (str): A glob pattern or specific file path used to filter search results
            to particular files or directories. Defaults to '**/*.py', meaning all Python files are searched by default.
            If `line_nums` are provided, this must specify a specific file path.

    Returns:
        str: The search results, which may include code snippets, matching entities, or complete file content.


    Example Usage:
        # Search for the full content of a specific file
        result = search_code_snippets(search_terms=['src/my_file.py'])

        # Search for a specific function
        result = search_code_snippets(search_terms=['src/my_file.py:MyClass.func_name'])

        # Search for specific lines (10 and 15) within a file
        result = search_code_snippets(line_nums=[10, 15], file_path_or_pattern='src/example.py')

        # Combined search for a module name and within a specific file pattern
        result = search_code_snippets(search_terms=["MyClass"], file_path_or_pattern="src/**/*.py")
    """

    files, _, _ = get_current_repo_modules()
    all_file_paths = [file['name'] for file in files]

    result = ""
    # exclude_files = find_matching_files_from_list(all_file_paths, "**/test*/**")
    if file_path_or_pattern:
        include_files = find_matching_files_from_list(all_file_paths, file_path_or_pattern)
        if not include_files:
            include_files = all_file_paths
            result += f"No files found for file pattern '{file_path_or_pattern}'. Will search all files.\n...\n"
    else:
        include_files = all_file_paths

    query_info_list = []
    all_query_results = []

    if search_terms:
        # search all terms together
        filter_terms = []
        for term in search_terms:
            if is_test_file(term):
                result += f'No results for test files: `{term}`. Please do not search for any test files.\n\n'
            else:
                filter_terms.append(term)

        joint_terms = deepcopy(filter_terms)
        if len(filter_terms) > 1:
            filter_terms.append(' '.join(filter_terms))

        for i, term in enumerate(filter_terms):
            term = term.strip().strip('.')
            if not term: continue

            query_info = QueryInfo(term=term)
            query_info_list.append(query_info)

            cur_query_results = []

            # search entity
            query_results, continue_search = search_entity(query_info=query_info, include_files=include_files)
            cur_query_results.extend(query_results)

            # search content with BM25 (DISABLED - using entity search only)
            # BM25 索引构建失败，直接跳过 BM25 检索，只使用 graph index
            if continue_search:
                # BM25 检索已禁用
                pass
                # try:
                #     query_results = bm25_content_retrieve(query_info=query_info, include_files=include_files)
                #     cur_query_results.extend(query_results)
                # except Exception as e:
                #     print(f"Warning: BM25 content retrieval failed: {e}. Continuing with entity search only.")
                #     pass
            elif i != (len(filter_terms) - 1):
                joint_terms[i] = ''
                filter_terms[-1] = ' '.join([t for t in joint_terms if t.strip()])
                if filter_terms[-1] in filter_terms[:-1]:
                    filter_terms[-1] = ''

            all_query_results.extend(cur_query_results)

    if file_path_or_pattern in all_file_paths and line_nums:
        if isinstance(line_nums, int):
            line_nums = [line_nums]
        file_path = file_path_or_pattern
        term = file_path + ':line ' + ', '.join([str(line) for line in line_nums])
        # result += f"Search `line(s) {line_nums}` in file `{file_path}` ...\n"
        query_info = QueryInfo(term=term, line_nums=line_nums, file_path_or_pattern=file_path)

        # Search for codes based on file name and line number
        query_results = get_code_block_by_line_nums(query_info)
        all_query_results.extend(query_results)

    merged_results = merge_query_results(all_query_results)
    ranked_query_to_results = rank_and_aggr_query_results(merged_results, query_info_list)

    # format output
    # format_mode: 'complete', 'preview', 'code_snippet', 'fold': 4
    searcher = get_graph_entity_searcher()

    for query_infos, format_to_results in ranked_query_to_results.items():
        term_desc = ', '.join([f'"{query.term}"' for query in query_infos])
        result += f'##Searching for term {term_desc}...\n'
        result += f'### Search Result:\n'
        cur_result = ''
        for format_mode, query_results in format_to_results.items():
            if format_mode == 'fold':
                cur_retrieve_src = ''
                for qr in query_results:
                    if not cur_retrieve_src:
                        cur_retrieve_src = qr.retrieve_src

                    if cur_retrieve_src != qr.retrieve_src:
                        cur_result += "Source: " + cur_retrieve_src + '\n\n'
                        cur_retrieve_src = qr.retrieve_src

                    cur_result += qr.format_output(searcher)

                cur_result += "Source: " + cur_retrieve_src + '\n'
                if len(query_results) > 1:
                    cur_result += 'Hint: Use more detailed query to get the full content of some if needed.\n'
                else:
                    cur_result += f'Hint: Search `{query_results[0].nid}` for the full content if needed.\n'
                cur_result += '\n'

            elif format_mode == 'complete':
                for qr in query_results:
                    cur_result += qr.format_output(searcher)
                    cur_result += '\n'

            elif format_mode == 'preview':
                # Remove the small modules, leaving only the large ones
                filtered_results = []
                grouped_by_file = defaultdict(list)
                for qr in query_results:
                    if (qr.end_line - qr.start_line) < 100:
                        grouped_by_file[qr.file_path].append(qr)
                    else:
                        filtered_results.append(qr)

                for file_path, results in grouped_by_file.items():
                    # Sort by start_line and then by end_line in descending order
                    sorted_results = sorted(results, key=lambda qr: (qr.start_line, -qr.end_line))

                    max_end_line = -1
                    for qr in sorted_results:
                        # If the current QueryResult's range is not completely covered by the largest range seen so far, keep it
                        if qr.end_line > max_end_line:
                            filtered_results.append(qr)
                            max_end_line = max(max_end_line, qr.end_line)

                # filtered_results = query_results
                for qr in filtered_results:
                    cur_result += qr.format_output(searcher)
                    cur_result += '\n'

            elif format_mode == 'code_snippet':
                for qr in query_results:
                    cur_result += qr.format_output(searcher)
                    cur_result += '\n'

        cur_result += '\n\n'

        if cur_result.strip():
            result += cur_result
        else:
            result += 'No locations found.\n\n'

    return result.strip()

@tool("get_entity_contents",parse_docstring=True)
def get_entity_contents(entity_names: List[str]):
    """
    Searches the codebase to retrieve the complete implementations of specified entities based on the provided entity names.
    The tool can handle specific entity queries such as function names, class names, or file paths.

    **Usage Example:**
    # Search for a specific function implementation
    get_entity_contents(['src/my_file.py:MyClass.func_name'])

    # Search for a file's complete content
    get_entity_contents(['src/my_file.py'])

    **Entity Name Format:**
    - To specify a function or class, use the format: `file_path:QualifiedName`
      (e.g., 'src/helpers/math_helpers.py:MathUtils.calculate_sum').
    - To search for a file's content, use only the file path (e.g., 'src/my_file.py').

    Args:
        entity_names (List[str]): A list of entity names to query. Each entity name can represent a function, class, or file. For functions or classes, the format should be 'file_path:QualifiedName' (e.g., 'src/helpers/math_helpers.py:MathUtils.calculate_sum').
                For files, use just the file path (e.g., 'src/my_file.py').
    """
    searcher = get_graph_entity_searcher()

    result = ''
    for name in entity_names:
        name = name.strip().strip('.')
        if not name: continue

        result += f'##Searching for entity `{name}`...\n'
        result += f'### Search Result:\n'
        query_info = QueryInfo(term=name)

        if searcher.has_node(name):
            query_result = QueryResult(query_info=query_info, format_mode='complete', nid=name,
                                       retrieve_src=f"Exact match found for entity name `{name}`."
                                       )
            result += query_result.format_output(searcher)
            result += '\n\n'
        else:
            result += 'Invalid name. \nHint: Valid entity name should be formatted as "file_path:QualifiedName" or just "file_path".'
            result += '\n\n'
    return result.strip()

@tool("explore_tree_structure",parse_docstring=True)
def explore_tree_structure(
        start_entities: List[str],
        direction: str = 'downstream',
        traversal_depth: int = 2,
        entity_type_filter: List[str] = None,
        dependency_type_filter: List[str] = None,
):
    """
    Unified repository exploring tool that traverses a pre-built code graph to retrieve dependency structure around specified entities.
    The search can be controlled to traverse upstream (exploring dependencies that entities rely on) or downstream (exploring how entities impact others), with optional limits on traversal depth and filters for entity and dependency types.

    Code Graph Definition:
    * Entity Types: 'directory', 'file', 'class', 'function'.
    * Dependency Types: 'contains', 'imports', 'invokes', 'inherits'.
    * Hierarchy:
        - Directories contain files and subdirectories.
        - Files contain classes and functions.
        - Classes contain inner classes and methods.
        - Functions can contain inner functions.
    * Interactions:
        - Files/classes/functions can import classes and functions.
        - Classes can inherit from other classes.
        - Classes and functions can invoke others (invocations in a class's `__init__` are attributed to the class).
    Entity ID:
    * Unique identifier including file path and module path.
    * Here's an example of an Entity ID: `"interface/C.py:C.method_a.inner_func"` identifies function `inner_func` within `method_a` of class `C` in `"interface/C.py"`.

    Notes:
    * Traversal Control: The `traversal_depth` parameter specifies how deep the function should explore the graph starting from the input entities.
    * Filtering: Use `entity_type_filter` and `dependency_type_filter` to narrow down the scope of the search, focusing on specific entity types and relationships.

    Example Usage:
    1. Exploring Outward Dependencies:
        ```
        explore_tree_structure(
            start_entities=['src/module_a.py:ClassA'],
            direction='downstream',
            traversal_depth=2,
            dependency_type_filter=['invokes', 'imports']
        )
        ```
        This retrieves the dependencies of `ClassA` up to 2 levels deep, focusing only on classes and functions with 'invokes' and 'imports' relationships.

    2. Exploring Inward Dependencies:
        ```
        explore_tree_structure(
            start_entities=['src/module_b.py:FunctionY'],
            direction='upstream',
            traversal_depth=-1
        )
        ```
        This finds all entities that depend on `FunctionY` without restricting the traversal depth.
    3. Exploring Repository Structure:
        ```
        explore_tree_structure(
          start_entities=['/'],
          traversal_depth=2,
          dependency_type_filter=['contains']
        )
        ```
        This retrieves the tree repository structure from the root directory ('/'), traversing up to two levels deep and focusing only on 'contains' relationship.
    4. Generate Class Diagrams:
        ```
        explore_tree_structure(
            start_entities=selected_entity_ids,
            direction='both',
            traverse_depth=-1,
            dependency_type_filter=['inherits']
        )
        ```

    Args:
        start_entities (List[str]): List of entities (e.g., class, function, file, or directory paths) to begin the search from. - Entities representing classes or functions must be formatted as "file_path:QualifiedName" (e.g., `interface/C.py:C.method_a.inner_func`).
            - For files or directories, provide only the file or directory path (e.g., 'src/module_a.py' or 'src/').
        direction (str): Direction of traversal in the code graph; allowed options are:
            - 'upstream' Traversal to explore dependencies that the specified entities rely on (how they depend on others).
            - 'downstream' Traversal to explore the effects or interactions of the specified entities on others
              (how others depend on them).
            - 'both' Traversal in both directions.
        traversal_depth (int): Maximum depth of traversal. A value of -1 indicates unlimited depth (subject to a maximum limit).
            Must be either `-1` or a non-negative integer (≥ 0).
        entity_type_filter (List[str]): List of entity types (e.g., 'class', 'function', 'file', 'directory') to include in the traversal.
            If None, all entity types are included.
        dependency_type_filter (List[str]): List of dependency types (e.g., 'contains', 'imports', 'invokes', 'inherits') to include in the traversal.
            If None, all dependency types are included.

    Returns:
        object: An object representing the traversal results, which includes discovered entities and their dependencies.
    """
    start_entities, hints = _validate_graph_explorer_inputs(start_entities, direction, traversal_depth,
                                                            entity_type_filter, dependency_type_filter)
    G = get_graph()

    # return_json = True
    return_json = False
    if return_json:
        rtns = {node: traverse_json_structure(G, node, direction, traversal_depth, entity_type_filter,
                                              dependency_type_filter)
                for node in start_entities}
        rtn_str = json.dumps(rtns)
    else:
        rtns = [traverse_tree_structure(G, node, direction, traversal_depth, entity_type_filter,
                                        dependency_type_filter)
                for node in start_entities]
        rtn_str = "\n\n".join(rtns)

    if hints.strip():
        rtn_str += "\n\n" + hints
    return rtn_str.strip()


async def run_python_interpreter(code_snippets: List[str], ports: List[int] = [5010]) -> list[Any]:
    """
    执行零知识证明相关的Python代码
    ZKP应用通常只需要单个执行环境，不像MPC需要多方协同
    """
    if len(code_snippets) == 0:
        return ["There is no code implementation in the recent context. Please call the interpreter after providing the code."]
    
    # 对于ZKP，通常将多个代码块合并为一个完整的程序执行
    if len(code_snippets) > 1:
        # 合并所有代码块为一个完整程序
        combined_code = "\n\n".join(code_snippets)
        response = await _sync_post_requests([combined_code], ports[:1])
    else:
        # 单个代码块直接执行
        response = await _sync_post_requests(code_snippets, ports[:1])
    
    print("[ZKP解释器] 代码执行结果:", response)
    
    if len(response) == 0:
        return "Code execution failed. No response from interpreter."
    
    # 只返回执行结果，不返回系统提示词
    return response[0]

# def has_errors(response: list) -> bool:
#     return any(r['error'] is not None for r in response)


# def response_to_str(response: list) -> str:
#     output_lines = ['\n## [解释器] 代码执行报告\n']
#     for idx, item in enumerate(response):
#         stack_trace = item.get('stack_trace')
#         error = item.get('error')
#         output = item.get('output', '')
#         if error:
#             output_lines.append(f"## ❌ Error {idx}\n```diff\n- {error}\n{stack_trace}\n```")
#         if output:
#             output_lines.append(f"## ✅ Output {idx}\n```\n{output}\n```")

#     markdown_content = '\n\n'.join(output_lines)
#     return markdown_content


async def _sync_post_requests(code_snippets, ports):
    """
    发送代码到解释器执行
    对于ZKP应用，通常只使用一个端口
    """
    async with aiohttp.ClientSession() as session:
        tasks = []
        for i, code in enumerate(code_snippets):
            if i >= len(ports):
                break  # 不要超过可用端口数量
            url = f'http://localhost:{ports[i]}/exec'
            tasks.append(session.post(url, data=code))

        try:
            responses = await asyncio.gather(*tasks)
            return [await r.json() for r in responses]
        except aiohttp.client_exceptions.ClientConnectorError as e:
            # 无法连接到解释器服务器
            return [{
                "output": "",
                "error": f"无法连接到 Python 解释器服务器（端口 {ports[0]}）。请确保解释器服务已启动。",
                "stack_trace": f"连接错误: {str(e)}"
            }]

@tool("run_python_interpreter", parse_docstring=True)
def sync_run_python_interpreter(state: Annotated[dict, InjectedState], ports: List[int] = [5010]):
    """
    在沙箱环境中执行零知识证明相关的Python代码，并返回执行结果或错误信息。
    此工具专为ZKP应用设计，通常只需要一个执行环境。
    
    使用说明：确保当前回答中包含用```python ```包裹的代码块。
    对于多个代码块，工具会将它们合并为一个完整程序执行。

    **输出格式:**
    每个Python程序执行返回以下结构的JSON响应：
    ```json
    {
        "output": "程序的标准输出内容",
        "error": "如果执行失败的错误信息，成功时为空字符串",
        "stack_trace": "如果发生错误的完整堆栈跟踪，成功时为空字符串"
    }
    ```

    Args:
        ports (List[int]): 解释器服务器端口列表，ZKP应用默认只使用[5010]。
    """
    def code_block_extraction(answer: str) -> List[str]:
        return re.findall(r"```python\n(.*?)\n```", answer, re.DOTALL)
    codes=code_block_extraction(state["messages"][-1].content)

    # 使用 nest_asyncio 允许在已有事件循环中运行异步代码
    # 但要处理 uvloop 不兼容的情况
    try:
        nest_asyncio.apply()
    except ValueError as e:
        # uvloop 不支持 nest_asyncio patch，我们需要创建新的事件循环
        if "Can't patch loop" in str(e):
            # 在新线程中运行异步代码，避免 uvloop 冲突
            import threading
            result = None
            exception = None
            
            def run_in_thread():
                nonlocal result, exception
                try:
                    new_loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(new_loop)
                    result = new_loop.run_until_complete(run_python_interpreter(codes, ports))
                    new_loop.close()
                except Exception as e:
                    exception = e
            
            thread = threading.Thread(target=run_in_thread)
            thread.start()
            thread.join()
            
            if exception:
                raise exception
            return result
        else:
            raise

    # 获取或创建事件循环
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

    return loop.run_until_complete(run_python_interpreter(codes, ports))

# code_snippets (list): "A list of complete Python file codes to execute. Each element in the list represents
# a complete Python program/file that will be executed independently.
# Each code snippet should be a full, self-contained Python program with all necessary
# imports, class definitions, function definitions, and execution logic.
# Multi-line code should be properly formatted with newline characters.