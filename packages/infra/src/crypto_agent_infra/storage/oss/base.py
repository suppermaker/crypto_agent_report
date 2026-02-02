from abc import ABC, abstractmethod
from typing import List, Optional, Dict, ContextManager, BinaryIO, Union


class OSSBase(ABC):
    """
    对象存储标准接口
    """

    @abstractmethod
    def put_object(self, object_name: str,
                   data: Union[bytes, BinaryIO],
                   content_type: str = "application/octet-stream") -> str:
        """上传内存数据或流"""
        pass

    @abstractmethod
    def put_file(self, object_name: str, file_path: str) -> str:
        """上传本地文件"""
        pass

    @abstractmethod
    def get_object_stream(self, object_name: str) -> ContextManager[Optional[BinaryIO]]:
        """获取对象流 (上下文管理器)"""
        pass

    @abstractmethod
    def get_object_data(self, object_name: str) -> Optional[bytes]:
        """获取对象完整数据 (Bytes)"""
        pass

    @abstractmethod
    def download_file(self, object_name: str, file_path: str) -> str:
        """下载对象到本地文件"""
        pass

    @abstractmethod
    def get_presigned_url(self, object_name: str,
                          download_filename: Optional[str] = None,
                          expiry: int = 3600) -> str:
        """生成预签名下载链接"""
        pass

    @abstractmethod
    def exists(self, object_name: str) -> bool:
        """检查对象是否存在"""
        pass

    @abstractmethod
    def delete_object(self, object_name: str) -> bool:
        """删除对象"""
        pass

    @abstractmethod
    def list_objects(self, prefix: str = "") -> List[str]:
        """列出对象列表"""
        pass

    @abstractmethod
    def get_object_info(self, object_name: str) -> Optional[Dict]:
        """获取对象元数据"""
        pass

    @abstractmethod
    def create_bucket(self, bucket: str):
        """minio的Head请求会被nginx换成GET，导致minio的签名对不上，只能用盲写"""
        pass
