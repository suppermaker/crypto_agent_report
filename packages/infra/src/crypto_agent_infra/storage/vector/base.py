from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Union
from dataclasses import dataclass
from enum import Enum


class VectorMetric(str, Enum):
    #向量相似度度量方法
    L2 = "L2"  # 欧氏距离
    IP = "IP"  # 内积
    COSINE = "COSINE"  # 余弦相似度


class VectorIndexType(str, Enum):
    #向量索引类型
    FLAT = "FLAT"  # 精确搜索
    IVF_FLAT = "IVF_FLAT"
    IVF_SQ8 = "IVF_SQ8"
    IVF_PQ = "IVF_PQ"
    HNSW = "HNSW"
    SCANN = "SCANN"


@dataclass
class VectorSearchResult:
    #向量搜索结果
    id: Union[int, str]
    score: float
    metadata: Dict[str, Any]
    vector: Optional[List[float]] = None


@dataclass
class CollectionConfig:
    #集合配置
    name: str
    dimension: int

    metric_type: str = VectorMetric.COSINE.value #默认用余弦相似度
    index_type: str = VectorIndexType.HNSW.value # 默认用HNSW索引

    description: str = ""
    auto_id: bool = True
    enable_dynamic_field: bool = True #动态字段是否开启
    # shards_num: int = 2 感觉用不上分片吧


class VectorStore(ABC):
    # 向量存储抽象接口

    @abstractmethod
    def create_collection(self, config: CollectionConfig) -> bool:
        # 创建集合
        pass

    @abstractmethod
    def drop_collection(self, name: str) -> bool:
        # 删除集合
        pass

    @abstractmethod
    def insert(self, collection: str, data: List[Dict]) -> List[Union[int, str]]:
        #插入数据
        pass

    @abstractmethod
    def search(
            self,
            collection: str,
            vectors: List[List[float]],
            limit: int = 10,
            filter_expr: Optional[str] = None,
            output_fields: Optional[List[str]] = None,
            **kwargs
    ) -> List[List[VectorSearchResult]]:
        # 向量搜索
        pass

    @abstractmethod
    def query(
            self,
            collection: str,
            filter_expr: str,
            output_fields: Optional[List[str]] = None,
            limit: int = 100,
            **kwargs
    ) -> List[Dict]:
        #标量查询
        pass

    @abstractmethod
    def delete(self, collection: str, filter_expr: str) -> bool:
        #删除数据
        pass

    @abstractmethod
    def get_by_ids(self, collection: str, ids: List[Union[int, str]]) -> List[Dict]:
        #根据ID获取数据
        pass

    @abstractmethod
    def get_collection_stats(self, collection: str) -> Dict[str, Any]:
        #获取集合统计信息
        pass

    @abstractmethod
    def list_collections(self) -> List[str]:
        #列出所有集合
        pass

    @abstractmethod
    def collection_exists(self, name: str) -> bool:
        #检查集合是否存在
        pass
