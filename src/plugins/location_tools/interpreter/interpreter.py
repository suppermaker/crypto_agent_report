import aiohttp
import asyncio
from typing import Any, List


async def run_python_interpreter(code_snippets: list, ports: List[int] = [5010, 5011, 5012]) -> tuple:
    response = await _sync_post_requests(code_snippets, ports)
    print("[解释器] 代码执行结果:", response)
    return code_snippets, response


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


async def _sync_post_requests(code_snippets: List[str], ports: List[int]) -> List[Any]:
    async with aiohttp.ClientSession() as session:
        tasks = []
        for i, code in enumerate(code_snippets):
            # url = f'http://localhost:{ports[i]}/exec'
            url = f'http://10.147.20.102:{ports[i]}/exec'
            tasks.append(session.post(url, data=code))

        responses = await asyncio.gather(*tasks)
        return [await r.json() for r in responses]
