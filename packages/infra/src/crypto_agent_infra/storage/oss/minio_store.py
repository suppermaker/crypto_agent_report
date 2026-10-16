import io
import logging
import mimetypes
import os
from contextlib import contextmanager
from datetime import timedelta
from functools import wraps
from time import sleep
from typing import BinaryIO, Generator, Optional, Union
from urllib.parse import quote

from minio import Minio
from minio.error import S3Error

from .base import OSSBase

# 获取当前模块的 logger
logger = logging.getLogger(__name__)


def retry_on_network_error(max_retries: int = 3, delay: int = 1):
    """
    网络错误重试装饰器。
    遇到 S3Error, ConnectionError, TimeoutError 会自动重试。
    """

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except (S3Error, ConnectionError, TimeoutError) as e:
                    # 如果是最后一次尝试，则抛出异常
                    if attempt == max_retries - 1:
                        logger.error(f"{func.__name__} 最终失败: {e}")
                        raise

                    logger.warning(
                        f"{func.__name__} 失败，正在重试 {attempt + 1}/{max_retries}: {e}"
                    )
                    sleep(delay * (2**attempt))  # 指数退避: 1s, 2s, 4s...
            return func(*args, **kwargs)

        return wrapper

    return decorator


class MinioStore(OSSBase):
    """
    MinIO 对象存储实现类。

    负责与 MinIO 或兼容 S3 的存储服务进行交互。
    """

    # ==========================================
    #               初始化操作
    # ==========================================

    def __init__(
        self,
        endpoint: str,
        access_key: str,
        secret_key: str,
        bucket_name: str,
        secure: bool = True,
    ):
        """
        初始化 MinIO 客户端。
        """
        self.default_bucket = bucket_name

        masked_sk = (
            secret_key[:2] + "****" + secret_key[-2:]
            if secret_key and len(secret_key) > 4
            else "****"
        )
        logger.info(
            f"正在初始化 MinIO 连接: Endpoint={endpoint}, Bucket={bucket_name}, Secure={secure}"
        )

        try:
            self.client = Minio(
                endpoint=endpoint,
                access_key=access_key,
                secret_key=secret_key,
                secure=secure,
            )
            res = self.bucket_exists(bucket_name)
            if not res:
                self.create_bucket(bucket_name)

            logger.info(" MinIO 客户端初始化成功")

        except Exception as e:
            logger.error(f" MinIO 初始化失败: {str(e)}")
            raise

    def bucket_exists(self, bucket_name: str) -> bool:
        """
        检查桶是否存在
        """
        try:
            buckets = self.client.list_buckets()
            for bucket_info in buckets:
                if bucket_info.name == bucket_name:
                    return True
            return False
        except Exception as exc:
            logger.exception("列出存储桶失败: %s", exc)
            raise

    def create_bucket(self, bucket: str):
        """
        尝试创建存储桶（幂等操作）。
        """
        try:
            self.client.make_bucket(bucket)
            logger.info(f" 成功创建新桶: {bucket}")
        except S3Error as e:
            if e.code in ["BucketAlreadyOwnedByYou", "BucketAlreadyExists"]:
                logger.debug(f" 桶 {bucket} 已存在，跳过创建。")
            else:
                logger.error(f" 创建桶 {bucket} 失败: {e}")
                raise e

    # ==========================================
    #               上传文件(用户/本地)
    # ==========================================

    @retry_on_network_error(max_retries=3)
    def put_object(
        self,
        object_name: str,
        data: Union[bytes, BinaryIO],
        content_type: str = "application/octet-stream",
    ) -> str:
        """
        上传数据到 MinIO。支持 内存字节(bytes) 或 文件流对象(BinaryIO)。

        Args:
            object_name (str): 存储路径 (Key)。
            data (Union[bytes, BinaryIO]): 二进制数据 或 已打开的文件流对象(如 open()返回的对象, BytesIO, UploadFile.file)。
            content_type (str): MIME 类型。

        Returns:
            str: 文件的 s3 协议路径 (s3://bucket/key)。
        """
        target_bucket = self.default_bucket
        self.create_bucket(target_bucket)

        stream = None
        size = 0

        try:
            # --- 1. Bytes 处理 ---
            if isinstance(data, bytes):
                stream = io.BytesIO(data)
                size = len(data)

            # --- 2. 文件流 / BytesIO 处理 ---
            # 只要有 read 方法，当它是流
            elif hasattr(data, "read"):
                stream = data

                # 尝试获取流的长度
                try:
                    # 检查流是否支持 seek (可定位)
                    if hasattr(stream, "seekable") and stream.seekable():
                        # 强制重置到文件开头，上传完整文件
                        # 这样可以避免 "指针在中间导致读取长度不足" 的报错
                        stream.seek(0, os.SEEK_END)
                        size = stream.tell()
                        stream.seek(0)

                    else:
                        # 虽然有 read 但不能 seek (比如 request.body 这种 socket 流)
                        raise io.UnsupportedOperation("Not seekable")

                except (AttributeError, io.UnsupportedOperation, ValueError):
                    # --- 3. 不可定位流 (Fallback) ---
                    # 比如：Pipe, Socket, 或者某些被封装的流
                    # 必须读入内存才能知道长度 (注意：大文件风险)，转成byte
                    logger.warning(
                        f"流不支持 seek，正在读取到内存以获取长度: {type(data)}"
                    )
                    content = stream.read()
                    stream = io.BytesIO(content)
                    size = len(content)

            else:
                raise TypeError(f"不支持的 data 类型: {type(data)}")

            # --- 执行上传 ---
            logger.info(
                f"开始上传: bucket={target_bucket}, key={object_name}, size={size}"
            )

            self.client.put_object(
                target_bucket,
                object_name,
                stream,
                length=size,
                content_type=content_type,
            )

            return f"s3://{target_bucket}/{object_name}"

        except Exception as e:
            logger.error(f"上传失败 [{object_name}]: {e}")
            raise

    def put_file(self, object_name: str, file_path: str) -> str:
        """
        上传本地文件到 MinIO。(用于本地文件上传，比如服务器的日志，传给minio)
        """
        if not os.path.exists(file_path):
            error_msg = f"本地文件不存在: {file_path}"
            logger.error(error_msg)
            raise FileNotFoundError(error_msg)

        target_bucket = self.default_bucket

        # 自动猜测 Content-Type
        content_type, _ = mimetypes.guess_type(file_path)
        if content_type is None:
            content_type = "application/octet-stream"

        logger.info(
            f"开始上传文件: {file_path} -> {target_bucket}/{object_name} ({content_type})"
        )

        try:
            self.client.fput_object(
                target_bucket, object_name, file_path, content_type=content_type
            )

            s3_path = f"s3://{target_bucket}/{object_name}"
            logger.info(f" 文件上传成功: {s3_path}")
            return s3_path

        except S3Error as e:
            logger.error(f" 上传文件失败: {file_path} -> {e}")
            raise

    # ==========================================
    #               下载文件(流式/)
    # ==========================================
    @contextmanager
    def get_object_stream(
        self, object_name: str
    ) -> Generator[BinaryIO, None, None]:
        """
        【推荐下载方式】获取对象流的上下文管理器。
        使用 with 语句自动处理连接关闭，防止泄漏。
        适合大对象流式传输
        警告：这个不带重试逻辑！
        """
        target_bucket = self.default_bucket
        response = None
        try:
            # 获取流
            response = self.client.get_object(target_bucket, object_name)
            yield response
        except Exception as exc:
            logger.exception("流式读取出错 [%s/%s]: %s", target_bucket, object_name, exc)
            raise
        finally:
            # 自动关闭连接
            if response:
                response.close()
                response.release_conn()
                logger.debug(f"连接已关闭: {object_name}")

    @retry_on_network_error()
    def get_object_data(self, object_name: str) -> bytes:
        """
        【小文件下载】直接将对象内容读取到内存 (bytes)。

        适用场景: 配置文件、图片、小 JSON 等 (建议 < 10MB)。
        警告: 不要用于下载大文件，否则会导致内存溢出 (OOM)！
        """
        target_bucket = self.default_bucket
        response = None
        try:
            response = self.client.get_object(target_bucket, object_name)
            data = response.read()
            return data
        except Exception as exc:
            logger.exception("读取对象数据失败 [%s/%s]: %s", target_bucket, object_name, exc)
            raise
        finally:
            if response:
                response.close()
                response.release_conn()

    def download_file(
        self,
        object_name: str,
        file_path: str,
    ) -> str:
        """
        [修改版] 下载文件到本地。
        不使用 client.fget_object，而是手动流式写入。
        原因：fget_object 强制依赖 HEAD 请求，在某些环境下会被拦截导致 AccessDenied。
        """
        target_bucket = self.default_bucket

        # 创建临时文件名，防止写入一半失败损坏原文件
        temp_file_path = f"{file_path}.tmp"

        try:
            # 使用 get_object (仅发送 GET 请求)
            with self.client.get_object(target_bucket, object_name) as response:
                with open(temp_file_path, "wb") as file_data:
                    # 分块写入，比如每次 32KB
                    for d in response.stream(32 * 1024):
                        file_data.write(d)

            # 下载完成后重命名 (原子操作)
            if os.path.exists(file_path):
                os.remove(file_path)
            os.rename(temp_file_path, file_path)

            logger.info(f"下载成功: {file_path}")
            return file_path

        except Exception as e:
            # 清理临时文件
            if os.path.exists(temp_file_path):
                os.remove(temp_file_path)
            logger.error(f"下载文件失败: {e}")
            raise

    def get_presigned_url(
        self,
        object_name: str,
        download_filename: Optional[str] = None,
        expiry: int = 3600,
    ) -> str:
        """
        生成临时的下载链接。

        Args:
            object_name: 对象名称
            download_filename: (可选) 下载时的文件名。
                               如果提供，浏览器将强制弹出"保存为"对话框，并使用此文件名。
                               如果不提供，浏览器会尝试直接打开文件 (预览)。
            expiry: 有效期(秒)
        """
        target_bucket = self.default_bucket
        logger.debug(
            f"正在生成预签名链接: {target_bucket}/{object_name}, 有效期: {expiry}秒"
        )

        response_headers = {}
        if download_filename:
            encoded_name = quote(download_filename)
            response_headers["response-content-disposition"] = (
                f"attachment; filename*=UTF-8''{encoded_name}"
            )
        try:
            url = self.client.get_presigned_url(
                "GET",
                target_bucket,
                object_name,
                expires=timedelta(seconds=expiry),
                response_headers=response_headers,  # 关键参数
            )
            return url
        except Exception as exc:
            logger.exception("生成预签名链接失败 [%s/%s]: %s", target_bucket, object_name, exc)
            raise

    # ==========================================
    #               其他辅助方法
    # ==========================================

    def exists(self, object_name: str) -> bool:
        """
        sdk给的exist是head请求，我还是绕一下吧
        """
        target_bucket = self.default_bucket
        try:
            # 加上 prefix 精确匹配
            objects = self.client.list_objects(
                target_bucket, prefix=object_name, recursive=False
            )
            for obj in objects:
                if obj.object_name == object_name:
                    return True
            return False
        except Exception as exc:
            logger.exception("检查对象存在性失败 [%s/%s]: %s", target_bucket, object_name, exc)
            raise

    def delete_object(self, object_name: str) -> bool:
        """
        删除对象
        """
        target_bucket = self.default_bucket
        try:
            self.client.remove_object(target_bucket, object_name)
            logger.info(f"删除成功: {target_bucket}/{object_name}")
            return True
        except Exception as exc:
            logger.exception("删除对象失败 [%s/%s]: %s", target_bucket, object_name, exc)
            raise

    def list_objects(self, prefix: str = "") -> list:
        """
        列出对象
        """
        target_bucket = self.default_bucket
        try:
            objects = self.client.list_objects(
                target_bucket, prefix=prefix, recursive=True
            )
            return [obj.object_name for obj in objects]
        except Exception as exc:
            logger.exception("列出对象失败 [%s prefix=%s]: %s", target_bucket, prefix, exc)
            raise

    def get_object_info(self, object_name: str) -> Optional[dict]:
        """
        获取对象元数据
        """
        target_bucket = self.default_bucket
        try:
            objects = self.client.list_objects(
                target_bucket, prefix=object_name, recursive=False
            )
            for obj in objects:
                if obj.object_name == object_name:
                    return {
                        "size": obj.size,
                        "content_type": obj.content_type,
                        "etag": obj.etag,
                        "last_modified": obj.last_modified,
                    }
            return None
        except Exception as exc:
            logger.exception("获取对象元数据失败 [%s/%s]: %s", target_bucket, object_name, exc)
            raise

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        pass
