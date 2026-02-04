import os
from functools import cache
from io import BytesIO
from typing import Callable, List, Union

from deepagents.backends.sandbox import BaseSandbox
from langchain_core.callbacks import adispatch_custom_event
from langchain_core.tools import tool
from langgraph.config import get_config
from pydantic import BaseModel

from crypto_agent_infra.storage.oss.minio_store import MinioStore


@cache
def get_s3_store() -> MinioStore:
    required_env_vars = ["S3_ENDPOINT", "S3_ACCESS_KEY", "S3_SECRET_KEY"]
    missing_vars = [var for var in required_env_vars if not os.environ.get(var)]
    if missing_vars:
        raise EnvironmentError(f"Missing required S3 environment variables: {', '.join(missing_vars)}")
    
    return MinioStore(
        os.environ["S3_ENDPOINT"],
        os.environ["S3_ACCESS_KEY"],
        os.environ["S3_SECRET_KEY"],
        "generated-files",
    )

class CustomEvent(BaseModel):
    content: str


def return_sandbox_file(sandbox_backend: BaseSandbox | Callable[..., BaseSandbox]):
    """
    创建并返回一个用于向用户发送文件的LangChain工具函数。

    该函数会生成一个异步工具，用于从沙箱环境中下载文件并上传到OSS，
    然后将下载链接通过自定义事件发送给用户前端显示。
    Args:
        sandbox_backend: 沙箱后端实例或工厂函数。如果传入可调用对象，会在每次调用工具时创建新的沙箱实例。
    Returns:
        AsyncCallable: 一个LangChain工具装饰的异步函数，接收文件路径列表，返回操作结果字符串。
    """

    @tool
    async def send_file_to_user(path: List[str]):
        """
        将一个或多个文件传输至oss，提供给用户下载。
        Args:
            path: 文件的绝对路径
        Returns:
            将下载链接直接发送给用户，前端会渲染显示在对话下方。
        """
        s3_store = get_s3_store()
        try:
            backend = (
                sandbox_backend() if callable(sandbox_backend) else sandbox_backend
            )
            thread_id = get_config()["configurable"]["thread_id"]
            urls = []
            response_list = backend.download_files(path)
            for response in response_list:
                s3_path = s3_store.put_object(
                    thread_id + response.path, response.content
                )
                urls.append(s3_store.get_presigned_url(thread_id + response.path))

            format_urls = "\n" + "\n".join(urls) + "\n"

            await adispatch_custom_event(
                "content::custom", {"chunk": CustomEvent(content=format_urls)}
            )
            return "下载链接已成功发送给用户！"
        except Exception as e:
            print(e)
            return str(e)

    return send_file_to_user


def return_file(
    file: Union[bytes, BytesIO, List[Union[bytes, BytesIO]]],
    filename: Union[str, List[str]] = "download.bin",
):
    """
    手动调用：将文件内容发送给用户前端下载。
    Args:
        file: 文件内容，可以是 bytes、BytesIO 或它们的列表（批量发送）
        filename: 文件名（含扩展名），用于生成下载链接的显示名称。如果是批量发送，filename 应为与 file 列表对应的文件名列表
    Returns:
        str: 操作结果信息
    """
    s3_store = get_s3_store()
    try:
        if not isinstance(file, list):
            files = [file]
            filenames = [filename] if isinstance(filename, str) else filename
        else:
            files = file
            filenames = (
                filename if isinstance(filename, list) else [filename] * len(files)
            )

        if len(files) != len(filenames):
            return "错误：文件数量与文件名数量不匹配"

        thread_id = get_config()["configurable"]["thread_id"]
        urls = []

        for idx, (file_content, fname) in enumerate(zip(files, filenames)):
            if isinstance(file_content, BytesIO):
                content = file_content.getvalue()
            elif isinstance(file_content, bytes):
                content = file_content
            else:
                return f"错误：第 {idx + 1} 个文件类型不支持，应为 bytes 或 BytesIO"

            unique_path = f"{thread_id}/{idx}_{fname}"
            s3_store.put_object(unique_path, content)
            url = s3_store.get_presigned_url(unique_path)
            urls.append(f"{fname}: {url}")

        format_urls = "\n" + "\n".join(urls) + "\n"

        adispatch_custom_event(
            "content::custom", {"chunk": CustomEvent(content=format_urls)}
        )

        return "下载链接已成功发送给用户！"

    except Exception as e:
        print(f"return_file 错误: {e}")
        return str(e)
